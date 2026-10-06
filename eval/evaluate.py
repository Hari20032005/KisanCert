"""KisanCert -- evaluation harness.

Four kinds of evidence, and they are not equally strong.

  Part A, independent golden cases. Hand-written from the RBI instruments and
  independent of the generator, so the engine can genuinely fail them. This is
  the meaningful measure of whether the rules were read correctly.

  Part B, synthetic corpus, run twice over the same rows.

      B1 deployment path -- the lender's decision and its own recorded reason
         code are supplied, which is what an integration provides. This is the
         configuration the system is meant to run in.

      B2 fallback path -- neither is supplied, so the decision comes from the
         bundled risk model and the ground is read off its largest positive
         contribution. This is the configuration Review 1 reported, and the
         gap between B1 and B2 is the price of not having a reason code.

  Both are scored against generator labels. Both come from the same reading of
  the regulation, so agreement is a consistency check rather than external
  validation, and it is reported as such.

  Part C measures the certificate: tamper detection under field mutation.

  Part D measures the instrument registry: whether the same facts are judged
  against the instrument that was in force on the decision date.
"""
from __future__ import annotations

import os
import random

import pandas as pd

from src.pipeline import KisanCert, compute_dti, REASON_CODE_MAP
from src.rules.engine import EntitlementEngine
from src.gate.gating import apply_gate
from src.cert.certificate import CertificateAuthority
from src.cert.verify import verify_certificate
from eval.golden_cases import GOLDEN_CASES, GOLDEN_DATE

FEATURES = ["occupation", "farmer_category", "kcc_registered", "activity", "crop",
            "landholding_acres", "state", "annual_income", "existing_emi",
            "loan_amount", "credit_score", "prior_default", "collateral_demanded",
            "rate_charged", "repaid_on_time"]

#: Each row now carries the date its own decision was taken, drawn across the
#: span the instrument registry covers, so Part B exercises supersession rather
#: than judging every application under one day's law. CORPUS_DATE survives only
#: as the fallback for a corpus generated before that change.
CORPUS_DATE = "2026-09-01"


def _row_date(row) -> str:
    d = row.get("decision_date") if hasattr(row, "get") else None
    return str(d) if d else CORPUS_DATE


# =========================================================================
# PART A -- independent golden cases
# =========================================================================
def part_a_golden() -> tuple[int, int, list[str]]:
    """Run the hand-written cases through the symbolic engine and the gate."""
    eng = EntitlementEngine()
    passed, failures = 0, []

    for c in GOLDEN_CASES:
        app = dict(c["app"], dti=compute_dti(c["app"]))
        on_date = c.get("on_date", GOLDEN_DATE)
        r = eng.evaluate(app, bank_decision=c["bank_decision"],
                         deny_driver=c.get("deny_driver"), decision_date=on_date)
        g = apply_gate(c["bank_decision"], r.lawful_decision,
                       r.unlawful_denial, r.controlling_clause)

        problems = []
        if r.lawful_decision != c["expect"]:
            problems.append(f"decision {r.lawful_decision} != {c['expect']}")
        if r.controlling_clause != c["expect_clause"]:
            problems.append(f"clause {r.controlling_clause} != {c['expect_clause']}")

        got = {v.clause for v in r.violations}
        for want in c.get("expect_violations", []):
            if want not in got:
                problems.append(f"missing violation {want}")
        for forbid in c.get("expect_no_violations", []):
            if forbid in got:
                problems.append(f"unexpected violation {forbid}")
        # An empty expect_violations list means exactly none.
        if c.get("expect_violations") == [] and got:
            problems.append(f"unexpected violations {sorted(got)}")

        checks = [("expect_subvention", r.subvention_eligible, "subvention"),
                  ("expect_psl", r.psl_entitled, "psl_entitled"),
                  ("expect_smf", r.small_or_marginal, "small_or_marginal"),
                  ("expect_collateral_free", r.collateral_free, "collateral_free"),
                  ("expect_weight", r.authority_weight, "weight"),
                  ("expect_final", g.final_decision, "final_decision"),
                  ("expect_gated", g.gated, "gated")]
        for key, actual, label in checks:
            if key in c and actual != c[key]:
                problems.append(f"{label} {actual} != {c[key]}")

        if problems:
            failures.append(f"{c['id']}: " + "; ".join(problems))
        else:
            passed += 1

    return passed, len(GOLDEN_CASES), failures


# =========================================================================
# PART B -- synthetic corpus, two tracks
# =========================================================================
def _new_metrics() -> dict:
    return {k: 0 for k in
            ("n", "fid_psl", "fid_col", "fid_subv", "fid_smf",
             "bind", "bind_den", "prot", "prot_den", "pres", "pres_den",
             "gate", "gate_den", "never_worse", "never_worse_den",
             "ground_match", "ground_den")}


def _score_row(m: dict, res, row) -> None:
    m["n"] += 1
    m["fid_psl"] += int(res.psl_entitled == bool(row["gt_psl_entitled"]))
    m["fid_col"] += int(res.collateral_free == bool(row["gt_collateral_free"]))
    m["fid_subv"] += int(res.subvention_eligible == bool(row["gt_subvention_eligible"]))
    m["fid_smf"] += int(res.small_or_marginal == bool(row["gt_small_or_marginal"]))

    m["bind_den"] += 1
    m["bind"] += int(res.controlling_clause == row["gt_controlling_clause"])

    # A farmer the rules protect must not be left refused.
    entitled_thin = (row["gt_psl_entitled"] == 1
                     and row["gt_lawful_decision"] == "mandatory_review")
    if entitled_thin:
        m["prot_den"] += 1
        m["prot"] += int(res.final_decision != "deny")

    # A refusal the rules permit must be preserved.
    if row["gt_lawful_decision"] == "deny" and row["bank_decision"] == "deny":
        m["pres_den"] += 1
        m["pres"] += int(res.final_decision == "deny")

    if res.unlawful_denial:
        m["gate_den"] += 1
        m["gate"] += int(res.gated)

    # The auditor must never make an applicant worse off than the lender did.
    if row["bank_decision"] == "approve":
        m["never_worse_den"] += 1
        m["never_worse"] += int(res.final_decision == "approve")


def part_b_corpus(csv_path: str, n: int, seed: int) -> tuple[dict, dict]:
    df = pd.read_csv(csv_path).sample(n=n, random_state=seed).reset_index(drop=True)
    df = df.where(pd.notna(df), None)
    kc = KisanCert()
    deployment, fallback = _new_metrics(), _new_metrics()

    for _, row in df.iterrows():
        app = {k: row[k] for k in FEATURES}
        recorded = row["deny_reason_code"] or None

        # B1 -- the lender's decision and its own recorded reason.
        r1 = kc.audit(app, app_id=str(row["app_id"]),
                      bank_decision=str(row["bank_decision"]),
                      deny_reason_code=recorded, decision_date=_row_date(row))
        _score_row(deployment, r1, row)

        # B2 -- nothing supplied: the model decides and the ground is inferred.
        r2 = kc.audit(app, app_id=str(row["app_id"]), decision_date=_row_date(row))
        _score_row(fallback, r2, row)

        # How often does the inferred ground match the lender's recorded one?
        if row["bank_decision"] == "deny" and recorded:
            truth = REASON_CODE_MAP.get(str(recorded).lower(), str(recorded).lower())
            fallback["ground_den"] += 1
            fallback["ground_match"] += int(r2.model_top_driver == truth)

    return deployment, fallback


# =========================================================================
# PART C -- certificate integrity
# =========================================================================
def part_c_tamper(csv_path: str, seed: int, k: int = 100) -> tuple[int, int]:
    df = pd.read_csv(csv_path).head(k)
    df = df.where(pd.notna(df), None)
    kc = KisanCert()
    ca = CertificateAuthority(db_path="data/eval_ledger.db")
    rng = random.Random(seed)
    caught = total = 0
    for _, row in df.iterrows():
        app = {c: row[c] for c in FEATURES}
        audit = kc.audit(app, app_id=str(row["app_id"]),
                         bank_decision=str(row["bank_decision"]),
                         deny_reason_code=row["deny_reason_code"] or None,
                         decision_date=_row_date(row))
        cert = ca.issue(audit.to_dict())
        field = rng.choice(["final_decision", "controlling_clause", "citation",
                            "observed", "ground_source", "law_as_at"])
        cert["payload"][field] = "TAMPERED" if field != "observed" else -99999
        total += 1
        caught += int(not verify_certificate(cert, cert["issuer_pubkey"])["ok"])
    if os.path.exists("data/eval_ledger.db"):
        os.remove("data/eval_ledger.db")
    return caught, total


# =========================================================================
# PART D -- the instrument in force on the decision date
# =========================================================================
#: (decision date, family, expected clause or None). Written by hand from the
#: effective dates printed on the instruments, not derived from the registry,
#: so the registry can genuinely fail them. Every supersession boundary in the
#: registry is tested on both sides, including the exact day it turns over.
TEMPORAL_CASES = [
    # --- before any of the encoded instruments existed --------------------
    ("2011-01-01", "kcc_eligibility",   None),
    ("2011-01-01", "psl_farm_credit",   None),
    ("2011-01-01", "collateral_free",   "COLL-10/collateral-free-limit"),
    ("2011-01-01", "collateral_breach", "COLL-10/collateral-demand"),
    ("2011-01-01", "subvention",        None),
    ("2009-01-01", "collateral_free",   None),          # before COLL-10 itself

    # --- PSL Master Direction 2016 takes effect 07-07-2016 ----------------
    ("2016-07-06", "psl_farm_credit",   None),
    ("2016-07-07", "psl_farm_credit",   "PSL-16/farm-credit"),
    ("2016-07-07", "psl_smf",           "PSL-16/smf"),
    ("2017-01-01", "psl_farm_credit",   "PSL-16/farm-credit"),

    # --- KCC Master Circular takes effect 04-07-2018 ----------------------
    ("2018-07-03", "kcc_eligibility",   None),
    ("2018-07-04", "kcc_eligibility",   "KCC-MC/4"),

    # --- collateral ceiling 1,00,000 -> 1,60,000 on 07-02-2019 -----------
    ("2019-02-06", "collateral_free",   "COLL-10/collateral-free-limit"),
    ("2019-02-07", "collateral_free",   "COLL-19/collateral-free-limit"),
    ("2019-02-06", "collateral_breach", "COLL-10/collateral-demand"),
    ("2019-02-07", "collateral_breach", "COLL-19/collateral-demand"),
    ("2019-06-01", "psl_farm_credit",   "PSL-16/farm-credit"),

    # --- PSL Directions 2020 take effect 04-09-2020 ----------------------
    ("2020-09-03", "psl_farm_credit",   "PSL-16/farm-credit"),
    ("2020-09-04", "psl_farm_credit",   "PSL-20/farm-credit"),
    ("2020-09-03", "psl_smf",           "PSL-16/smf"),
    ("2020-09-04", "psl_smf",           "PSL-20/smf"),
    ("2021-06-01", "psl_farm_credit",   "PSL-20/farm-credit"),
    ("2024-06-01", "psl_farm_credit",   "PSL-20/farm-credit"),
    ("2024-06-01", "collateral_free",   "COLL-19/collateral-free-limit"),
    ("2024-06-01", "collateral_breach", "COLL-19/collateral-demand"),
    ("2024-06-01", "subvention",        "MISS-2425/subvention-rate"),
    ("2024-06-01", "rate_breach",       "MISS-2425/rate-overcharge"),
    ("2024-03-31", "subvention",        None),          # before FY 2024-25
    ("2024-04-01", "subvention",        "MISS-2425/subvention-rate"),

    # --- collateral ceiling 1,60,000 -> 2,00,000 on 01-01-2025 -----------
    ("2024-12-31", "collateral_free",   "COLL-19/collateral-free-limit"),
    ("2025-01-01", "collateral_free",   "COLL-24/collateral-free-limit"),
    ("2024-12-31", "collateral_breach", "COLL-19/collateral-demand"),
    ("2025-01-01", "collateral_breach", "COLL-24/collateral-demand"),

    # --- PSL Directions 2025 and MISS FY 2025-26 take effect 01-04-2025 --
    ("2025-03-31", "psl_farm_credit",   "PSL-20/farm-credit"),
    ("2025-04-01", "psl_farm_credit",   "PSL-25/9.1(A)(v)"),
    ("2025-03-31", "psl_smf",           "PSL-20/smf"),
    ("2025-04-01", "psl_smf",           "PSL-25/9.4"),
    ("2025-03-31", "subvention",        "MISS-2425/subvention-rate"),
    ("2025-04-01", "subvention",        "MISS-2526/subvention-rate"),
    ("2025-03-31", "rate_breach",       "MISS-2425/rate-overcharge"),
    ("2025-04-01", "rate_breach",       "MISS-2526/rate-overcharge"),

    # --- steady state under the current law ------------------------------
    ("2026-09-01", "kcc_eligibility",   "KCC-MC/4"),
    ("2026-09-01", "psl_farm_credit",   "PSL-25/9.1(A)(v)"),
    ("2026-09-01", "psl_smf",           "PSL-25/9.4"),
    ("2026-09-01", "collateral_free",   "COLL-24/collateral-free-limit"),
    ("2026-09-01", "collateral_breach", "COLL-24/collateral-demand"),
    ("2026-09-01", "subvention",        "MISS-2526/subvention-rate"),
    ("2026-09-01", "rate_breach",       "MISS-2526/rate-overcharge"),

    # --- KCC Directions 2026 take over 01-01-2027 ------------------------
    ("2026-12-31", "kcc_eligibility",   "KCC-MC/4"),
    ("2027-01-01", "kcc_eligibility",   "KCC-D26/eligibility"),
    ("2027-06-01", "kcc_eligibility",   "KCC-D26/eligibility"),
    ("2027-06-01", "psl_farm_credit",   "PSL-25/9.1(A)(v)"),
    ("2027-06-01", "collateral_free",   "COLL-24/collateral-free-limit"),
]

#: The same facts, judged on different dates, with the outcome written by hand
#: from the ceiling in force on each of them. This is the temporal test at the
#: level a farmer would recognise: was this demand lawful on the day it was made?
_COLLATERAL_APP = {
    "occupation": "farmer", "farmer_category": "owner_cultivator",
    "kcc_registered": 1, "activity": "crop_production", "crop": "wheat",
    "landholding_acres": 2.0, "credit_score": 700, "prior_default": 0,
    "dti": 0.2, "collateral_demanded": 1, "state": "Punjab",
    "rate_charged": 7.0, "repaid_on_time": 1,
}

#: (loan amount, decision date, is the collateral demand a breach?, why)
TEMPORAL_OUTCOME_CASES = [
    # Rs 90,000 -- under every ceiling the registry knows
    (90_000,  "2012-06-01", True,  "under the Rs 1,00,000 ceiling [COLL-10]"),
    (90_000,  "2021-06-01", True,  "under the Rs 1,60,000 ceiling [COLL-19]"),
    (90_000,  "2026-09-01", True,  "under the Rs 2,00,000 ceiling [COLL-24]"),
    # Rs 1,20,000 -- above the 2010 ceiling, under the later ones
    (120_000, "2012-06-01", False, "above the Rs 1,00,000 ceiling [COLL-10]"),
    (120_000, "2021-06-01", True,  "under the Rs 1,60,000 ceiling [COLL-19]"),
    (120_000, "2026-09-01", True,  "under the Rs 2,00,000 ceiling [COLL-24]"),
    # Rs 1,80,000 -- the worked example: lawful in 2024, a breach in 2026
    (180_000, "2012-06-01", False, "above the Rs 1,00,000 ceiling [COLL-10]"),
    (180_000, "2024-06-01", False, "above the Rs 1,60,000 ceiling [COLL-19]"),
    (180_000, "2024-12-31", False, "last day of the Rs 1,60,000 ceiling"),
    (180_000, "2025-01-01", True,  "first day of the Rs 2,00,000 ceiling [COLL-24]"),
    (180_000, "2026-09-01", True,  "under the Rs 2,00,000 ceiling [COLL-24]"),
    # Rs 2,50,000 -- above every ceiling
    (250_000, "2021-06-01", False, "above every ceiling in the registry"),
    (250_000, "2026-09-01", False, "above every ceiling in the registry"),
]


def part_d_temporal() -> tuple[int, int, list[str]]:
    """Which version of each rule governed on a date."""
    eng = EntitlementEngine()
    ok, failures = 0, []
    for on_date, family, expected in TEMPORAL_CASES:
        got = eng.governing_clauses(on_date).get(family)
        if got == expected:
            ok += 1
        else:
            failures.append(f"{on_date} {family}: {got!r} != {expected!r}")
    return ok, len(TEMPORAL_CASES), failures


def part_d_outcomes() -> tuple[int, int, list[str]]:
    """The same facts judged on different dates, at the level of the outcome."""
    eng = EntitlementEngine()
    ok, failures = 0, []
    for loan, on_date, expect_breach, why in TEMPORAL_OUTCOME_CASES:
        app = dict(_COLLATERAL_APP, loan_amount=loan)
        res = eng.evaluate(app, bank_decision="approve", decision_date=on_date)
        breach = any(v.clause.endswith("/collateral-demand") for v in res.violations)
        if breach == expect_breach:
            ok += 1
        else:
            failures.append(
                f"Rs {loan:,} on {on_date}: breach={breach}, expected "
                f"{expect_breach} ({why})")
    return ok, len(TEMPORAL_OUTCOME_CASES), failures


# =========================================================================
# PART E -- does the corpus reproduce the published marginals?
# =========================================================================
def part_e_calibration(csv_path: str) -> tuple[list[dict], float, float]:
    """Compare the generated corpus against the survey tables it was drawn from.

    This is the only part of the harness that measures the corpus rather than
    the system. It answers the question a reviewer should ask first: are these
    applicants shaped like the population the Government of India actually
    measured, or like something convenient?
    """
    from src.data.augment import FarmerApplication, calibration_report, smf_share
    from src.data import real_sources as rs

    df = pd.read_csv(csv_path)
    fields = list(FarmerApplication.__dataclass_fields__)
    missing = [f for f in fields if f not in df.columns]
    if missing:
        raise SystemExit(
            f"{csv_path} predates the calibrated generator (missing {missing}). "
            f"Regenerate it: python3 -m src.data.augment -n 5000")
    rows = [FarmerApplication(**{f: r[f] for f in fields}) for _, r in df.iterrows()]

    return (calibration_report(rows), smf_share(rows),
            rs.agcensus_small_marginal_share())


# =========================================================================
# PART F -- reproducibility of an assessment after the law has moved on
# =========================================================================
def part_f_reproducibility() -> tuple[int, int, list[str]]:
    """Re-running an audit after the registry grows must reproduce it exactly.

    A compliance record is only worth re-checking years later if the re-check
    gives the same answer. Here an assessment is made under one registry, a new
    instrument effective *after* that decision date is added to the registry at
    run time, and the assessment is made again. The certificate payload must be
    byte-identical, because the later instrument did not govern that decision.

    The registry is data, so the new instrument is asserted rather than coded:
    nothing in the program changes and no model is retrained.
    """
    from src.cert.certificate import canonical

    kc = KisanCert()
    on_date = "2026-09-01"
    app = {"occupation": "farmer", "farmer_category": "tenant_farmer",
           "kcc_registered": 1, "activity": "crop_production", "crop": "paddy",
           "landholding_acres": 0.0, "state": "Karnataka", "annual_income": 150000,
           "existing_emi": 1000, "loan_amount": 120000, "credit_score": 340,
           "prior_default": 0, "collateral_demanded": 1, "rate_charged": 9.0,
           "repaid_on_time": 1}

    def payload_hash() -> str:
        import hashlib
        r = kc.audit(app, app_id="REPRO", bank_decision="deny",
                     deny_reason_code="no_land_title", decision_date=on_date)
        d = r.to_dict()
        d.pop("app_id", None)
        return hashlib.sha256(canonical(d)).hexdigest()

    checks, failures = [], []
    before = payload_hash()

    # (1) the derivation is deterministic
    checks.append(("deterministic re-run", before == payload_hash()))

    # (2) add an instrument effective after the decision date, at run time
    prolog = kc.engine.prolog
    prolog.assertz("instrument('PSL-29', "
                   "'RBI (Priority Sector Lending) Directions, 2029 [synthetic, "
                   "used only by the reproducibility check]', "
                   "'2029-01-01', '2029-06-01', open, binding, verified)")
    prolog.assertz("clause_instrument('PSL-29/farm-credit', 'PSL-29')")
    prolog.assertz("clause_family(psl_farm_credit, 'PSL-29/farm-credit')")

    # (3) the new instrument really did take effect, at its own date
    later = kc.engine.governing_clauses("2030-01-01").get("psl_farm_credit")
    checks.append(("new instrument governs from its effective date",
                   later == "PSL-29/farm-credit"))

    # (4) and the earlier decision is untouched by it
    checks.append(("earlier decision still governed by the earlier instrument",
                   kc.engine.governing_clauses(on_date).get("psl_farm_credit")
                   == "PSL-25/9.1(A)(v)"))

    # (5) the certificate payload for that decision is unchanged
    checks.append(("payload hash unchanged after registry extension",
                   payload_hash() == before))

    list(prolog.query("retract(clause_family(psl_farm_credit, 'PSL-29/farm-credit'))"))
    list(prolog.query("retract(clause_instrument('PSL-29/farm-credit', 'PSL-29'))"))
    list(prolog.query("retract(instrument('PSL-29', _, _, _, _, _, _))"))

    # (6) and unchanged again once the registry is back as it was
    checks.append(("payload hash unchanged after the extension is removed",
                   payload_hash() == before))

    for label, ok in checks:
        if not ok:
            failures.append(label)
    return sum(ok for _, ok in checks), len(checks), failures


# =========================================================================
def run(csv_path: str = "data/synth/kcc_applications.csv",
        n: int = 1000, seed: int = 7) -> None:
    def pct(a, b):
        return f"{100*a/b:5.1f}%" if b else "  n/a"

    def line(label, a, b):
        dots = "." * max(1, 34 - len(label))
        print(f"  {label} {dots} {pct(a, b)}  ({a}/{b})")

    print("=" * 70)
    print("PART A  Independent golden cases (hand-written from the instruments)")
    print("=" * 70)
    passed, total, failures = part_a_golden()
    print(f"  passed {passed}/{total}   {pct(passed, total)}")
    for f in failures:
        print("   FAIL", f)

    print()
    print("=" * 70)
    print(f"PART B  Synthetic corpus, {n} applications (consistency check)")
    print("=" * 70)
    dep, fb = part_b_corpus(csv_path, n, seed)

    print("  B1  Deployment path: lender's decision + recorded reason code")
    line("PSL entitlement agreement", dep["fid_psl"], dep["n"])
    line("Collateral-free agreement", dep["fid_col"], dep["n"])
    line("Subvention agreement", dep["fid_subv"], dep["n"])
    line("Small/marginal agreement", dep["fid_smf"], dep["n"])
    line("Clause binding accuracy", dep["bind"], dep["bind_den"])
    line("Farmer-protection rate", dep["prot"], dep["prot_den"])
    line("Lawful-refusal preservation", dep["pres"], dep["pres_den"])
    line("Gate effectiveness", dep["gate"], dep["gate_den"])
    line("Approvals never worsened", dep["never_worse"], dep["never_worse_den"])

    print()
    print("  B2  Fallback path: no decision, no reason code (ground inferred)")
    line("Inferred ground matches record", fb["ground_match"], fb["ground_den"])
    line("Clause binding accuracy", fb["bind"], fb["bind_den"])
    line("Farmer-protection rate", fb["prot"], fb["prot_den"])
    # "Approvals never worsened" is not reported for B2: with no lender decision
    # supplied, the model makes its own, so the figure would measure the model
    # disagreeing with the lender rather than the gate worsening an outcome.
    drop = (100 * dep["bind"] / dep["bind_den"]) - (100 * fb["bind"] / fb["bind_den"])
    print(f"  --> binding accuracy falls {drop:.1f} points when the ground is inferred")
    print("      B2 flatters the fallback. In this corpus the recorded reason code")
    print("      is a function of the same features the risk model sees, so the")
    print("      model can learn it; a real lender's adverse-action code comes from")
    print("      its own policy and would agree less often. Read B2 as an upper")
    print("      bound -- and even there the ground is wrong in one refusal in four.")

    print()
    print("=" * 70)
    print("PART C  Certificate integrity")
    print("=" * 70)
    caught, tot = part_c_tamper(csv_path, seed)
    line("Tamper detection", caught, tot)

    print()
    print("=" * 70)
    print("PART D  Law in force on the decision date")
    print("=" * 70)
    ok, tot_d, fails_d = part_d_temporal()
    line("Governing clause, at every boundary", ok, tot_d)
    for f in fails_d:
        print("   FAIL", f)
    ok_o, tot_o, fails_o = part_d_outcomes()
    line("Same facts, outcome by date", ok_o, tot_o)
    for f in fails_o:
        print("   FAIL", f)

    print()
    print("=" * 70)
    print("PART E  Corpus calibration against the published marginals")
    print("=" * 70)
    print("  NSS 77th round (n=58,035) and Agriculture Census 2015-16")
    print(f"  {'size class':<13}{'share pub':>10}{'corpus':>9}"
          f"{'access pub':>12}{'corpus':>9}{'mean loan pub':>15}{'corpus':>10}")
    rows_e, corpus_smf, census_smf = part_e_calibration(csv_path)

    # A proportion estimated from a handful of rows is noise, so the headline
    # deviation is taken over the classes carrying enough of the corpus to
    # estimate one. The threshold is printed, and thin classes are marked in
    # the table, because a reader who computes the deviation from the rows
    # themselves must be able to see why the headline differs.
    MIN_N = 50
    worst_share = worst_access = 0.0
    worst_any_access = 0.0
    thin = []
    for r in rows_e:
        da = abs(r["access_corpus"] - r["access_published"])
        worst_any_access = max(worst_any_access, da)
        if r["n"] >= MIN_N:
            worst_share = max(worst_share,
                              abs(r["share_corpus"] - r["share_published"]))
            worst_access = max(worst_access, da)
        else:
            thin.append(f"{r['size_class']} (n={r['n']})")
        mark = "" if r["n"] >= MIN_N else "  *"
        print(f"  {r['size_class']:<13}{r['share_published']:>10.3f}"
              f"{r['share_corpus']:>9.3f}{r['access_published']:>12.3f}"
              f"{r['access_corpus']:>9.3f}{r['loan_published']:>15,.0f}"
              f"{r['loan_corpus']:>10,.0f}{mark}")
    if thin:
        print(f"  * below n={MIN_N}, too few rows to estimate a proportion: "
              f"{', '.join(thin)}")
    print(f"  largest size-class deviation ...... {worst_share * 100:.2f} points"
          f"   (classes with n >= {MIN_N})")
    print(f"  largest access deviation .......... {worst_access * 100:.2f} points"
          f"   (classes with n >= {MIN_N})")
    print(f"  ... including thin classes ........ {worst_any_access * 100:.2f} points")
    print(f"  small and marginal, corpus ........ {corpus_smf * 100:.2f}%")
    print(f"  small and marginal, AgCensus ...... {census_smf * 100:.2f}%"
          f"   (independent of the survey)")

    print()
    print("=" * 70)
    print("PART F  Reproducibility after the law has moved on")
    print("=" * 70)
    ok_f, tot_f, fails_f = part_f_reproducibility()
    line("Assessment reproduced exactly", ok_f, tot_f)
    for f in fails_f:
        print("   FAIL", f)
    print("=" * 70)


if __name__ == "__main__":
    run()
