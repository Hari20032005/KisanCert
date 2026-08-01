"""KisanCert -- synthetic agricultural-credit dataset generator.

No public loan-level Kisan Credit Card dataset exists, so we generate a
rule-consistent synthetic set of farmer loan applications. Every agricultural
attribute is generated from known rules, so we can also record the ground-truth
controlling clause and lawful decision for each row and score the symbolic layer
against it.

Regulatory constants follow the instruments cited in src/rules/kcc_psl.pl:
  collateral-free ceiling Rs 2,00,000 [COLL-24]
  MISS ceiling Rs 3,00,000, allied sub-ceiling Rs 2,00,000 [MISS-25]
  concessional rate 7%, prompt-repayment incentive 3% [MISS-25]

`credit_score` is deliberately generated so that some entitled farmers hold thin
files. Banks denying those farmers on score alone is the harm this system exists
to catch.
"""
from __future__ import annotations

import argparse
import csv
import os
import random
from dataclasses import dataclass, asdict
from typing import Optional

COLLATERAL_FREE_CEILING = 200_000
MISS_CEILING = 300_000
MISS_ALLIED_CEILING = 200_000

CATEGORIES = ["owner_cultivator", "tenant_farmer", "oral_lessee", "share_cropper",
              "shg_member", "jlg_member"]
LANDLESS = {"tenant_farmer", "oral_lessee", "share_cropper"}
ACTIVITIES = ["crop_production", "animal_husbandry", "fisheries", "allied"]
CROPS = ["paddy", "wheat", "cotton", "sugarcane", "groundnut", "pulses", "maize", "horticulture"]
STATES = ["Karnataka", "Punjab", "Bihar", "Maharashtra", "Uttar_Pradesh", "Tamil_Nadu"]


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
    # ground truth for scoring the symbolic layer (never fed to the model)
    gt_psl_entitled: int
    gt_collateral_free: int
    gt_subvention_eligible: int
    gt_lawful_decision: str
    gt_controlling_clause: str


def _ground_truth(occ, cat, kcc, activity, loan, score, prior_def, dti,
                  collateral_demanded, deny_driver_hint) -> tuple:
    """Mirror of the Prolog rule base, used to label the synthetic rows."""
    kcc_eligible = (occ == "farmer" and cat in CATEGORIES)
    psl = int(kcc_eligible and kcc == 1 and activity in ACTIVITIES and loan <= MISS_CEILING)
    colfree = int(loan <= COLLATERAL_FREE_CEILING)
    ceil = MISS_ALLIED_CEILING if activity in ("animal_husbandry", "fisheries") else MISS_CEILING
    subv = int(psl and loan <= ceil)

    if prior_def == 1 or dti > 0.60:
        return psl, colfree, subv, "deny", "PSL-25/repayment-capacity"

    # Violation-driven mandatory review, mirroring violation/3 ordering.
    if colfree and kcc_eligible and collateral_demanded == 1:
        return psl, colfree, subv, "mandatory_review", "COLL-24/collateral-demand"
    if psl and deny_driver_hint == "credit_score":
        return psl, colfree, subv, "mandatory_review", "KA-ADV/no-credit-score-denial"
    if psl and cat in LANDLESS and deny_driver_hint == "landholding":
        return psl, colfree, subv, "mandatory_review", "KCC-MC/eligibility/3.1"

    if psl:
        return psl, colfree, subv, "approve", "PSL-25/agriculture/entitlement"
    if score < 600:
        return psl, colfree, subv, "deny", "RETAIL/creditworthiness"
    return psl, colfree, subv, "approve", "RETAIL/creditworthiness"


def generate(n: int, seed: int = 42) -> list[FarmerApplication]:
    rng = random.Random(seed)
    rows: list[FarmerApplication] = []
    for i in range(n):
        occupation = rng.choices(["farmer", "non_farmer"], weights=[0.82, 0.18])[0]
        category = rng.choice(CATEGORIES) if occupation == "farmer" else "none"
        kcc = 1 if (occupation == "farmer" and rng.random() < 0.75) else 0
        activity = rng.choices(ACTIVITIES, weights=[0.62, 0.18, 0.12, 0.08])[0] \
            if occupation == "farmer" else "none"
        crop = rng.choice(CROPS) if activity == "crop_production" else "none"
        landholding = 0.0 if category in LANDLESS else round(rng.uniform(0.4, 11.0), 2)
        state = rng.choice(STATES)
        annual_income = rng.randint(80_000, 900_000)
        existing_emi = rng.randint(0, int(annual_income * 0.05))
        loan_amount = rng.choice([
            rng.randint(25_000, 200_000),
            rng.randint(200_001, 300_000),
            rng.randint(300_001, 850_000),
        ])
        credit_score = rng.randint(300, 760) if occupation == "farmer" else rng.randint(500, 880)
        prior_default = 1 if rng.random() < 0.12 else 0
        collateral_demanded = 1 if rng.random() < 0.15 else 0
        rate_charged = round(rng.choice([7.0, 7.0, 7.0, 8.5, 9.0]), 2)
        repaid_on_time = 1 if rng.random() < 0.8 else 0

        dti = round((existing_emi * 12 + loan_amount * 0.10) / max(annual_income, 1), 3)

        # Which ground the bank is most likely to cite if it denies.
        if credit_score < 620:
            hint = "credit_score"
        elif category in LANDLESS:
            hint = "landholding"
        else:
            hint = "annual_income"

        psl, colfree, subv, lawful, clause = _ground_truth(
            occupation, category, kcc, activity, loan_amount, credit_score,
            prior_default, dti, collateral_demanded, hint)

        risk_logit = (1.6 * prior_default + 1.4 * (dti > 0.5) + 0.9 * (credit_score < 600)
                      + 0.5 * (loan_amount > 300_000) - 0.4 * (landholding > 5))
        p_default = 1 / (1 + pow(2.718281828, -(risk_logit - 1.2)))

        rows.append(FarmerApplication(
            app_id=f"KCC-{i:06d}", occupation=occupation, farmer_category=category,
            kcc_registered=kcc, activity=activity, crop=crop,
            landholding_acres=landholding, state=state, annual_income=annual_income,
            existing_emi=existing_emi, loan_amount=loan_amount, credit_score=credit_score,
            prior_default=prior_default, collateral_demanded=collateral_demanded,
            rate_charged=rate_charged, repaid_on_time=repaid_on_time,
            repay_default_risk=int(rng.random() < p_default),
            gt_psl_entitled=psl, gt_collateral_free=colfree, gt_subvention_eligible=subv,
            gt_lawful_decision=lawful, gt_controlling_clause=clause,
        ))
    return rows


def write_csv(rows: list[FarmerApplication], path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(asdict(rows[0]).keys()))
        w.writeheader()
        for r in rows:
            w.writerow(asdict(r))


def main(argv: Optional[list[str]] = None) -> None:
    ap = argparse.ArgumentParser(description="Generate the KisanCert synthetic dataset.")
    ap.add_argument("-n", "--num", type=int, default=5000)
    ap.add_argument("-s", "--seed", type=int, default=42)
    ap.add_argument("-o", "--out", default="data/synth/kcc_applications.csv")
    args = ap.parse_args(argv)

    rows = generate(args.num, args.seed)
    write_csv(rows, args.out)

    from collections import Counter
    print(f"Wrote {len(rows)} rows -> {args.out}")
    print("  lawful decisions :", dict(Counter(r.gt_lawful_decision for r in rows)))
    print("  clauses          :", dict(Counter(r.gt_controlling_clause for r in rows)))
    print("  landless farmers :", sum(1 for r in rows if r.farmer_category in LANDLESS))


if __name__ == "__main__":
    main()
