"""KisanCert -- agricultural-credit corpus, calibrated to published survey data.

No public dataset records, at loan level, an Indian lender's decision on an
agricultural credit application together with the adverse-action reason code it
recorded for a refusal. That record is what this system audits, so the corpus
has to be generated. What it does not have to be is invented.

Every applicant attribute here is drawn from a distribution published by the
Government of India:

  state                NSS 77th round, Statement 1.1.1 -- agricultural
                       households by State (93.09 million, 28 States)
  landholding          NSS 77th round, Statement 1.3.1 -- size class of land
                       possessed, conditioned on the State
  farmer category      NSS 77th round, Statements 2.5 and 2.6 -- incidence of
                       leased-in land and the terms of lease, mapped onto the
                       KCC Master Circular para 4 categories
  loan amount          NSS 77th round, Statement 5.7 -- average outstanding
                       loan per agricultural household by size class
  annual income        NSS 77th round, Statement 5.1A -- average monthly income
                       by size class
  activity             NSS 77th round, Statement 5.1A -- the split between net
                       receipts from crop production and from farming of animals

and the landholding distribution is cross-checked against the Agriculture
Census 2015-16, which counts 146.45 million operational holdings independently
of the survey.

Three fields cannot be drawn from a source because no source reports them, and
they are marked as modelled wherever they appear:

  credit_score         Latent. Its mean is *fitted*, per size class, so that the
                       share of applicants who obtain credit in this corpus
                       reproduces the institutional share NSS Statement 5.8
                       reports for that size class. The score itself is
                       invented; the access rate it produces is measured.
  bank_decision        Follows from the score and the prudential test, under
                       the same calibration.
  deny_reason_code     Category mix set by hand. No published distribution of
                       adverse-action reason codes for Indian agricultural
                       credit exists.

Statement 5.8 is also the reason the system exists. Holders of under 0.01
hectares -- the landless cultivators KCC Master Circular para 4 covers by name
-- take 28.0% of their credit from institutions and 50.3% from professional
moneylenders. Holders of 4 to 10 hectares take 80.5% from institutions and 8.5%
from moneylenders. The gradient is monotone across the whole range.

See data/real/SOURCES.md for the statement number behind every table.

Run:  python3 -m src.data.augment -n 5000
"""
from __future__ import annotations

import argparse
import csv
import math
import os
import random
from dataclasses import dataclass, asdict
from datetime import date, timedelta
from typing import Optional

from src.data import real_sources as rs

# ---------------------------------------------------------------------------
# Regulatory constants. These mirror src/rules/kcc_psl.pl and are the *current*
# values; the dated registry below is what the ground-truth labeller uses.
# ---------------------------------------------------------------------------
COLLATERAL_FREE_CEILING = 200_000        # [COLL-24] from 01-01-2025
MISS_CEILING = 300_000
MISS_ALLIED_CEILING = 200_000
MISS_RATE = 7
PSL_SMF_CEILING_HA = 2.0                 # [PSL-25] para 9.4
PSL_ALLIED_SMF_LIMIT = 250_000
ACRES_PER_HECTARE = rs.ACRES_PER_HECTARE
DTI_CEILING = 0.60
SCORE_CUTOFF = 600                       # the lender's own bureau cutoff
SCORE_SD = 90.0

#: Share of the queue that turns out not to be an agricultural household at all.
#: Modelled, not drawn from a source: the NSS frame is agricultural households,
#: so it cannot report who else applies for agricultural credit. These rows are
#: the control group. No entitlement arises on them, and the auditor must leave
#: the lender's decision alone -- they are how over-protection would show up.
NON_AGRICULTURAL_SHARE = 0.06

CATEGORIES = ["owner_cultivator", "tenant_farmer", "oral_lessee", "share_cropper",
              "shg_member", "jlg_member"]
LANDLESS = {"tenant_farmer", "oral_lessee", "share_cropper"}
ACTIVITIES = ["crop_production", "animal_husbandry", "fisheries", "allied"]
ALLIED = {"animal_husbandry", "fisheries", "allied"}
CROPS = ["paddy", "wheat", "cotton", "sugarcane", "groundnut", "pulses", "maize",
         "horticulture"]

#: States whose governments have directed banks not to use credit scores for
#: farm loans. Only these carry the state overlay.
ADVISORY_STATES = {"Karnataka": "KA-ADV/no-credit-score-denial",
                   "Maharashtra": "MH-ADV/no-credit-score-denial"}

#: The reason code the lender records maps onto the ground the rules test.
REASON_TO_GROUND = {
    "low_credit_score": "credit_score",
    "no_land_title": "landholding",
    "insufficient_income": "annual_income",
    "high_debt_burden": "existing_emi",
    "prior_default": "prior_default",
}

# ---------------------------------------------------------------------------
# Dated instrument registry -- an independent transcription of the registry in
# src/rules/kcc_psl.pl, used to label each row against the law in force on the
# date of its own decision. Keeping it separate is the point: the corpus labels
# and the Prolog derivation are two implementations of one reading, and Part B
# of the evaluation measures whether they agree.
# ---------------------------------------------------------------------------
_OPEN = "9999-12-31"
INSTRUMENT_WINDOWS = {
    "KCC-MC":    ("2018-07-04", "2027-01-01"),
    "KCC-D26":   ("2027-01-01", _OPEN),
    "COLL-10":   ("2010-06-18", "2019-02-07"),
    "COLL-19":   ("2019-02-07", "2025-01-01"),
    "COLL-24":   ("2025-01-01", _OPEN),
    "PSL-16":    ("2016-07-07", "2020-09-04"),
    "PSL-20":    ("2020-09-04", "2025-04-01"),
    "PSL-25":    ("2025-04-01", _OPEN),
    "MISS-2425": ("2024-04-01", "2025-04-01"),
    "MISS-2526": ("2025-04-01", _OPEN),
    # State advisories. Both carry a validity window for the same reason the RBI
    # instruments do: a direction cannot govern a decision taken before it was
    # issued. Omitting this check here was defect 12 -- the labeller applied the
    # Maharashtra direction of June 2024 to refusals dated 2020 and 2021, and
    # the Prolog engine, which does test in_force/2, disagreed with it.
    "KA-ADV":    ("2020-01-01", _OPEN),
    "MH-ADV":    ("2024-06-25", _OPEN),
}

CLAUSE_FAMILIES = {
    "kcc_eligibility":   [("KCC-MC", "KCC-MC/4"), ("KCC-D26", "KCC-D26/eligibility")],
    "psl_farm_credit":   [("PSL-16", "PSL-16/farm-credit"),
                          ("PSL-20", "PSL-20/farm-credit"),
                          ("PSL-25", "PSL-25/9.1(A)(v)")],
    "psl_smf":           [("PSL-16", "PSL-16/smf"), ("PSL-20", "PSL-20/smf"),
                          ("PSL-25", "PSL-25/9.4")],
    "collateral_free":   [("COLL-10", "COLL-10/collateral-free-limit"),
                          ("COLL-19", "COLL-19/collateral-free-limit"),
                          ("COLL-24", "COLL-24/collateral-free-limit")],
    "collateral_breach": [("COLL-10", "COLL-10/collateral-demand"),
                          ("COLL-19", "COLL-19/collateral-demand"),
                          ("COLL-24", "COLL-24/collateral-demand")],
    "subvention":        [("MISS-2425", "MISS-2425/subvention-rate"),
                          ("MISS-2526", "MISS-2526/subvention-rate")],
    "rate_breach":       [("MISS-2425", "MISS-2425/rate-overcharge"),
                          ("MISS-2526", "MISS-2526/rate-overcharge")],
}

COLLATERAL_CEILINGS = [("COLL-24", 200_000), ("COLL-19", 160_000), ("COLL-10", 100_000)]

BLOCKING = {"KCC-MC/4", "KCC-D26/eligibility",
            "KA-ADV/no-credit-score-denial", "MH-ADV/no-credit-score-denial"}

#: Decisions are drawn across the whole span the registry covers, so the corpus
#: exercises supersession rather than sitting on one date.
CORPUS_DATE_FROM = date(2019, 2, 7)      # COLL-19 takes effect
CORPUS_DATE_TO = date(2027, 6, 30)       # past the KCC Directions 2026 handover


def in_force(tag: str, on_date: str) -> bool:
    lo, hi = INSTRUMENT_WINDOWS[tag]
    return lo <= on_date < hi


def active_clause(family: str, on_date: str) -> Optional[str]:
    """The version of a rule family in force on a date, latest effective first."""
    live = [(INSTRUMENT_WINDOWS[tag][0], clause)
            for tag, clause in CLAUSE_FAMILIES[family] if in_force(tag, on_date)]
    return max(live)[1] if live else None


def collateral_ceiling(on_date: str) -> Optional[int]:
    for tag, ceiling in COLLATERAL_CEILINGS:
        if in_force(tag, on_date):
            return ceiling
    return None


def hectares(acres: float) -> float:
    return float(acres) / ACRES_PER_HECTARE


def acres(ha: float) -> float:
    return float(ha) * ACRES_PER_HECTARE


@dataclass
class FarmerApplication:
    app_id: str
    occupation: str
    farmer_category: str
    kcc_registered: int
    activity: str
    crop: str
    landholding_acres: float
    state: str
    annual_income: int
    existing_emi: int
    loan_amount: int
    credit_score: int
    prior_default: int
    collateral_demanded: int
    rate_charged: float
    repaid_on_time: int
    repay_default_risk: int          # training target for the neural model
    # provenance of the row's landholding, carried for the calibration report
    size_class: str
    # the date the decision was taken; the rules are applied as at this date
    decision_date: str
    # what the lender did, and why -- supplied to the auditor in deployment
    bank_decision: str
    deny_reason_code: str
    # ground truth for scoring the symbolic layer (never fed to the model)
    gt_psl_entitled: int
    gt_collateral_free: int
    gt_subvention_eligible: int
    gt_small_or_marginal: int
    gt_lawful_decision: str
    gt_controlling_clause: str
    gt_final_decision: str


# ---------------------------------------------------------------------------
# Ground truth -- an independent reading of the same instruments
# ---------------------------------------------------------------------------
def _violations(cat, loan, collateral_demanded, rate, state, psl, colfree, subv,
                decision, ground, prudential, on_date) -> list[str]:
    """Mirror of violation/3 in the rule base, in the same source order."""
    v = []
    if colfree and collateral_demanded == 1:
        clause = active_clause("collateral_breach", on_date)
        if clause:
            v.append(clause)
    if psl and cat in LANDLESS and decision == "deny" \
            and ground == "landholding" and not prudential:
        clause = active_clause("kcc_eligibility", on_date)
        if clause:
            v.append(clause)
    if psl and decision == "deny" and ground == "credit_score" \
            and not prudential and state in ADVISORY_STATES:
        tag = "KA-ADV" if state == "Karnataka" else "MH-ADV"
        if in_force(tag, on_date):
            v.append(ADVISORY_STATES[state])
    if subv and rate > MISS_RATE:
        clause = active_clause("rate_breach", on_date)
        if clause:
            v.append(clause)
    return v


def _ground_truth(occ, cat, kcc, activity, loan, score, prior_def, dti,
                  collateral_demanded, rate, state, decision, ground,
                  landholding_ha, on_date) -> dict:
    """Mirror of the Prolog rule base, applied as at the decision date."""
    kcc_eligible = (occ == "farmer" and cat in CATEGORIES)
    # [PSL] farm credit to an individual farmer. No amount ceiling, and no KCC
    # registration requirement.
    psl = int(kcc_eligible and activity in ACTIVITIES)

    # [COLL] the protection attaches to agricultural loans, at the ceiling in
    # force on the decision date.
    ceiling = collateral_ceiling(on_date)
    colfree = int(kcc_eligible and ceiling is not None and loan <= ceiling)

    # [MISS] KCC-linked, capped, and only once the scheme is in force.
    # [MISS] the sub-limit covers every allied activity, not only the two named
    miss_ceiling = MISS_ALLIED_CEILING if activity in ALLIED else MISS_CEILING
    subv = int(psl and kcc == 1 and loan <= miss_ceiling
               and active_clause("subvention", on_date) is not None)

    # [PSL] para 9.4 small and marginal farmer, in hectares.
    # [PSL-25] para 9.4. (iii) covers landless categories only "whose share of
    # landholding is within the limits prescribed for SMFs", so the ceiling
    # applies to them too -- the mirror dropped that qualifier exactly as the
    # rule base did.
    smf = int(landholding_ha <= PSL_SMF_CEILING_HA
              or (cat in LANDLESS and landholding_ha <= PSL_SMF_CEILING_HA)
              or (activity in ALLIED and loan <= PSL_ALLIED_SMF_LIMIT))

    prudential = (prior_def == 1 or dti > DTI_CEILING)
    viols = _violations(cat, loan, collateral_demanded, rate, state, psl, colfree,
                        subv, decision, ground, prudential, on_date)

    psl_clause = active_clause("psl_farm_credit", on_date)

    if prudential:
        lawful, clause = "deny", "PRUDENTIAL/repayment-capacity"
    elif decision == "deny" and any(c in BLOCKING for c in viols):
        lawful = "mandatory_review"
        clause = next(c for c in viols if c in BLOCKING)
    elif decision == "deny" and viols:
        lawful, clause = "mandatory_review", viols[0]
    elif psl and psl_clause:
        # Priority sector classification is not an unconditional right to be
        # lent to. A refusal on a ground the rules permit stands, with the
        # entitlement recorded as the controlling provision.
        lawful, clause = ("deny" if decision == "deny" else "approve"), psl_clause
    elif psl:
        # Entitled on the facts, but no priority-sector instrument was in force
        # on the decision date. The record says so rather than borrowing one.
        lawful, clause = decision, "REGISTRY/no-instrument-in-force"
    elif score < SCORE_CUTOFF:
        lawful, clause = "deny", "RETAIL/creditworthiness"
    else:
        lawful, clause = "approve", "RETAIL/creditworthiness"

    # The gate is one-directional: it can stop a refusal, never create one.
    final = lawful if (decision == "deny" and lawful != "deny") else decision

    return {"gt_psl_entitled": psl, "gt_collateral_free": colfree,
            "gt_subvention_eligible": subv, "gt_small_or_marginal": smf,
            "gt_lawful_decision": lawful, "gt_controlling_clause": clause,
            "gt_final_decision": final}


# ---------------------------------------------------------------------------
# Sampling from the published marginals
# ---------------------------------------------------------------------------
def _choose(rng: random.Random, items: list, weights: list[float]):
    return rng.choices(items, weights=weights, k=1)[0]


def _hectares_in_class(rng: random.Random, name: str) -> float:
    """Draw a holding inside a published size class.

    Log-uniform within the class, which puts more mass at the lower end, as the
    Agriculture Census average sizes show within every group (Marginal averages
    0.38 ha in a 0-1 ha band, Small 1.40 ha in a 1-2 ha band).
    """
    lo, hi = next((lo, hi) for n, lo, hi in rs.SIZE_CLASSES if n == name)
    if hi <= 0.01:
        return 0.0                       # effectively landless
    lo = max(lo, 0.005)
    return math.exp(rng.uniform(math.log(lo), math.log(hi)))


def _activity_weights() -> list[float]:
    """Crop vs allied mix, from the income composition in Statement 5.1A."""
    inc = rs._read("nss77_income_by_size_class.csv")
    allrow = next(r for r in inc if r["size_class_ha"] == "allsizes")
    crop = float(allrow["crop_production"])
    animals = float(allrow["farming_of_animals"])
    crop_share = crop / (crop + animals)
    allied_share = 1.0 - crop_share
    # The survey reports 'farming of animals' as one head. The split into animal
    # husbandry, fisheries and other allied activity is an assumption, recorded
    # as such in data/real/SOURCES.md.
    return [crop_share, allied_share * 0.70, allied_share * 0.12, allied_share * 0.18]


def _sample_date(rng: random.Random) -> str:
    span = (CORPUS_DATE_TO - CORPUS_DATE_FROM).days
    return (CORPUS_DATE_FROM + timedelta(days=rng.randrange(span))).isoformat()


def _lognormal_with_mean(rng: random.Random, mean: float, sigma: float) -> float:
    """Lognormal draw whose expectation is `mean`."""
    mu = math.log(max(mean, 1.0)) - 0.5 * sigma ** 2
    return math.exp(rng.gauss(mu, sigma))


def _reason_code(rng: random.Random, prior_def, dti, cat, score, loan, income,
                 state) -> str:
    """What the lender recorded. Modelled -- no published distribution exists."""
    if prior_def == 1:
        return "prior_default"
    if dti > DTI_CEILING:
        return "high_debt_burden"
    if cat in LANDLESS and rng.random() < 0.62:
        # The refusal the KCC Master Circular para 4 forbids: an applicant with
        # no title, turned down on the absence of title.
        return "no_land_title"
    if score < SCORE_CUTOFF:
        return "low_credit_score"
    if loan > 0.8 * income:
        return "insufficient_income"
    return "low_credit_score"


def generate(n: int, seed: int = 42) -> list[FarmerApplication]:
    """Generate a corpus calibrated to NSS 77 and the Agriculture Census."""
    rng = random.Random(seed)

    states = list(rs.state_weights().items())
    state_names = [s for s, _ in states]
    state_wts = [w for _, w in states]
    cat_shares = rs.farmer_category_shares()
    cat_names = list(cat_shares)
    cat_wts = [cat_shares[c] for c in cat_names]
    act_wts = _activity_weights()
    income_tbl = rs.monthly_income_by_size_class()
    loan_tbl = rs.indebtedness_by_size_class()
    target_access = rs.institutional_share_by_size_class()

    # -- pass 1: everything except the score, the decision and the reason -----
    draft: list[dict] = []
    for i in range(n):
        state = _choose(rng, state_names, state_wts)
        cls = _choose(rng, rs.SIZE_CLASS_NAMES, rs.size_class_distribution(state))
        ha = _hectares_in_class(rng, cls)
        agricultural = rng.random() >= NON_AGRICULTURAL_SHARE

        if cls == "<0.01":
            # A household possessing under a hundredth of a hectare and farming
            # is cultivating someone else's land, which is a para 4 category.
            cat = _choose(rng, ["tenant_farmer", "oral_lessee", "share_cropper"],
                          [cat_shares["tenant_farmer"], cat_shares["oral_lessee"],
                           cat_shares["share_cropper"]])
        else:
            cat = _choose(rng, cat_names, cat_wts)

        activity = _choose(rng, ACTIVITIES, act_wts)
        occupation = "farmer"
        if not agricultural:
            occupation, cat, activity = "non_farmer", "none", "none"
        income = int(_lognormal_with_mean(rng, income_tbl[cls] * 12, 0.45))
        loan = int(_lognormal_with_mean(
            rng, loan_tbl[cls]["avg_outstanding_loan_rs"], 0.55))
        loan = max(5_000, min(loan, 4_000_000))
        existing_emi = int(max(0, rng.gauss(0.06, 0.04)) * income / 12)

        # A KCC is far more likely where the household already borrows from an
        # institution, so registration follows the institutional share for the
        # size class [S1 Statement 5.8] rather than a flat rate.
        kcc = int(rng.random() < target_access[cls])
        prior_default = int(rng.random() < 0.08)
        dti = round((existing_emi * 12 + loan * 0.10) / max(income, 1), 3)
        prudential = (prior_default == 1 or dti > DTI_CEILING)

        draft.append({
            "state": state, "size_class": cls, "ha": ha, "cat": cat,
            "occupation": occupation, "agricultural": agricultural,
            "activity": activity, "income": income, "loan": loan,
            "existing_emi": existing_emi, "kcc": kcc,
            "prior_default": prior_default, "dti": dti, "prudential": prudential,
            "z": rng.gauss(0.0, 1.0),
            "crop": _choose(rng, CROPS, [1] * len(CROPS))
            if activity == "crop_production" else "none",
            "collateral_demanded": 0, "rate": float(MISS_RATE),
            "repaid_on_time": int(rng.random() < 0.72),
            "on_date": _sample_date(rng),
        })

    # -- fit the score distribution to the observed access gradient ----------
    # For each published size class, choose the mean of the credit-score
    # distribution so that the share of applicants this lender approves equals
    # the institutional share NSS Statement 5.8 reports for that class. The
    # per-row standard normal deviate is fixed before the search, so the
    # approval rate is monotone in the mean and bisection is exact.
    score_means = _fit_score_means(draft, target_access)

    rows: list[FarmerApplication] = []
    for i, d in enumerate(draft):
        score = int(max(300, min(900, score_means[d["size_class"]]
                                 + SCORE_SD * d["z"])))
        approved = (not d["prudential"]) and score >= SCORE_CUTOFF
        decision = "approve" if approved else "deny"

        reason = "" if approved else _reason_code(
            rng, d["prior_default"], d["dti"], d["cat"], score, d["loan"],
            d["income"], d["state"])
        ground = REASON_TO_GROUND.get(reason, "") if reason else ""

        # A collateral demand is recorded whether or not the application was
        # ultimately granted -- the demand is made at appraisal, and a refusal
        # does not undo it. Keeping it independent of the decision is also what
        # lets a collateral breach be the controlling clause on a refusal.
        collateral_demanded = int(rng.random() < (0.22 if approved else 0.12))
        rate = round(MISS_RATE + rng.choice([0.0, 0.0, 0.0, 1.5, 2.5]), 2) \
            if approved else float(MISS_RATE)

        gt = _ground_truth(
            d["occupation"], d["cat"], d["kcc"], d["activity"], d["loan"], score,
            d["prior_default"], d["dti"], collateral_demanded, rate, d["state"],
            decision, ground, hectares(acres(d["ha"])), d["on_date"])

        rows.append(FarmerApplication(
            app_id=f"KCC{i:06d}",
            occupation=d["occupation"],
            farmer_category=d["cat"],
            kcc_registered=d["kcc"],
            activity=d["activity"],
            crop=d["crop"],
            landholding_acres=round(acres(d["ha"]), 3),
            state=d["state"],
            annual_income=d["income"],
            existing_emi=d["existing_emi"],
            loan_amount=d["loan"],
            credit_score=score,
            prior_default=d["prior_default"],
            collateral_demanded=collateral_demanded,
            rate_charged=rate,
            repaid_on_time=d["repaid_on_time"],
            repay_default_risk=_default_label(rng, d, score),
            size_class=d["size_class"],
            decision_date=d["on_date"],
            bank_decision=decision,
            deny_reason_code=reason,
            **gt))
    return rows


def _fit_score_means(draft: list[dict], target: dict[str, float],
                     tol: float = 1e-4) -> dict[str, float]:
    """Per-size-class score mean reproducing the published institutional share."""
    means: dict[str, float] = {}
    for cls in rs.SIZE_CLASS_NAMES:
        group = [d for d in draft if d["size_class"] == cls]
        if not group:
            means[cls] = 650.0
            continue
        want = target[cls]

        def approval_rate(mu: float) -> float:
            ok = sum(1 for d in group
                     if (not d["prudential"]) and mu + SCORE_SD * d["z"] >= SCORE_CUTOFF)
            return ok / len(group)

        lo, hi = 200.0, 1000.0
        if approval_rate(hi) < want:          # prudential failures cap it
            means[cls] = hi
            continue
        if approval_rate(lo) > want:
            means[cls] = lo
            continue
        for _ in range(60):
            mid = (lo + hi) / 2
            if approval_rate(mid) < want:
                lo = mid
            else:
                hi = mid
            if hi - lo < tol:
                break
        means[cls] = (lo + hi) / 2
    return means


def _default_label(rng: random.Random, d: dict, score: int) -> int:
    """Modelled repayment outcome, used only to train the stand-in risk model.

    The risk model's reported discrimination is measured on real repayment
    outcomes instead -- see src/model/train.py, which benchmarks the same
    configuration on the UCI Statlog German Credit data (n=1,000, real
    good/bad outcomes).
    """
    logit = (-1.1
             + 1.6 * d["prior_default"]
             + 2.0 * max(0.0, d["dti"] - DTI_CEILING)
             + 1.4 * (600 - score) / 300.0
             - 0.35 * math.log1p(d["ha"]))
    return int(rng.random() < 1 / (1 + math.exp(-logit)))


# ---------------------------------------------------------------------------
# Calibration report -- does the corpus reproduce the published marginals?
# ---------------------------------------------------------------------------
def calibration_report(rows: list[FarmerApplication]) -> list[dict]:
    """Compare the generated corpus against the tables it was drawn from."""
    published_access = rs.institutional_share_by_size_class()
    published_loan = rs.indebtedness_by_size_class()
    published_income = rs.monthly_income_by_size_class()

    agri = [r for r in rows if r.occupation == "farmer"]
    out = []
    for cls in rs.SIZE_CLASS_NAMES:
        g = [r for r in agri if r.size_class == cls]
        if not g:
            continue
        out.append({
            "size_class": cls,
            "n": len(g),
            "access_published": published_access[cls],
            "access_corpus": sum(r.bank_decision == "approve" for r in g) / len(g),
            "loan_published": published_loan[cls]["avg_outstanding_loan_rs"],
            "loan_corpus": sum(r.loan_amount for r in g) / len(g),
            "income_published": published_income[cls] * 12,
            "income_corpus": sum(r.annual_income for r in g) / len(g),
        })

    # size-class distribution against the survey, and the 2 ha boundary against
    # the Agriculture Census
    nss = rs.size_class_distribution("all_India")
    for i, cls in enumerate(rs.SIZE_CLASS_NAMES):
        for row in out:
            if row["size_class"] == cls:
                row["share_published"] = nss[i]
                row["share_corpus"] = row["n"] / len(agri)
    return out


def smf_share(rows: list[FarmerApplication]) -> float:
    """Share of the corpus at or below the 2-hectare PSL para 9.4 boundary."""
    agri = [r for r in rows if r.occupation == "farmer"]
    return sum(hectares(r.landholding_acres) <= PSL_SMF_CEILING_HA
               for r in agri) / len(agri)


def write_csv(rows: list[FarmerApplication], path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(asdict(rows[0])))
        w.writeheader()
        for r in rows:
            w.writerow(asdict(r))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("-n", "--num", type=int, default=5000)
    ap.add_argument("-s", "--seed", type=int, default=42)
    ap.add_argument("-o", "--out", default="data/synth/kcc_applications.csv")
    args = ap.parse_args()

    rows = generate(args.num, args.seed)
    write_csv(rows, args.out)

    print(f"wrote {len(rows)} applications to {args.out}")
    print("\nCalibration against the published marginals")
    print(f"{'size class':<13}{'n':>6}{'share pub':>11}{'corpus':>9}"
          f"{'access pub':>12}{'corpus':>9}{'loan pub':>11}{'corpus':>10}")
    for r in calibration_report(rows):
        print(f"{r['size_class']:<13}{r['n']:>6}"
              f"{r['share_published']:>10.3f}{r['share_corpus']:>9.3f}"
              f"{r['access_published']:>11.3f}{r['access_corpus']:>9.3f}"
              f"{r['loan_published']:>11,.0f}{r['loan_corpus']:>10,.0f}")

    census = rs.agcensus_small_marginal_share()
    print(f"\nSmall and marginal (<= 2 ha)")
    print(f"  corpus ............................ {smf_share(rows) * 100:.2f}%")
    print(f"  Agriculture Census 2015-16 [S2] ... {census * 100:.2f}%")

    n_non_agri = sum(r.occupation != "farmer" for r in rows)
    print(f"\nApplicants outside the scheme (control group) ... "
          f"{n_non_agri} ({n_non_agri / len(rows) * 100:.1f}%)")

    n_deny = sum(r.bank_decision == "deny" for r in rows)
    n_gated = sum(r.gt_final_decision == "mandatory_review" for r in rows)
    print(f"\nRefusals {n_deny} of {len(rows)}; "
          f"refusals the rules would block {n_gated}")
    dates = sorted(r.decision_date for r in rows)
    print(f"Decision dates {dates[0]} to {dates[-1]} across "
          f"{len({r.gt_controlling_clause for r in rows})} distinct controlling clauses")


if __name__ == "__main__":
    main()
