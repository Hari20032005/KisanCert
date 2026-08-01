"""KisanCert — synthetic agricultural-credit dataset generator.

No public loan-level Kisan Credit Card (KCC) dataset exists, so we generate a
rule-consistent synthetic dataset of farmer loan applications. Because every agri
attribute is generated from known rules, we also record the *ground-truth* controlling
regulatory clause and lawful decision for each row — which later lets us measure the
binding/gating accuracy of the symbolic layer objectively.

Regulatory constants (verified current values):
  - KCC collateral-free limit .......... Rs 2,00,000  (eff. 1 Jan 2025)
  - MISS crop-loan (subvented) limit ... Rs 5,00,000  (Budget 2025-26)
  - Concessional rate 7% ; 3% prompt-repayment incentive -> effective 4%
  - Priority Sector Lending: farmers with a valid KCC are PSL-entitled.

Design note: `credit_score` (CIBIL-like) is intentionally generated so that some
PSL-entitled farmers have low scores. Banks unlawfully denying such farmers *solely*
on credit-score grounds is the exact harm KisanCert is built to catch.
"""
from __future__ import annotations

import argparse
import csv
import os
import random
from dataclasses import dataclass, asdict
from typing import Optional

# ---- Regulatory constants (single source of truth; mirrored in the Prolog rule base) ----
KCC_COLLATERAL_FREE_LIMIT = 200_000
MISS_SUBVENTION_LIMIT = 500_000
PSL_CROPS = {"paddy", "wheat", "cotton", "sugarcane", "groundnut", "pulses", "maize"}

CROPS = sorted(PSL_CROPS) + ["horticulture", "allied_dairy"]
STATES = ["Karnataka", "Punjab", "Bihar", "Maharashtra", "Uttar_Pradesh", "Tamil_Nadu"]


@dataclass
class FarmerApplication:
    app_id: str
    # --- applicant / farm attributes ---
    occupation: str            # "farmer" or "non_farmer"
    kcc_registered: int        # 1/0 — holds a valid Kisan Credit Card
    landholding_acres: float
    crop: str
    state: str
    annual_income: int
    existing_emi: int
    loan_amount: int
    credit_score: int          # CIBIL-like 300-900 (thin files common for farmers)
    prior_default: int         # 1/0
    # --- label used to train the neural risk model ---
    repay_default_risk: int    # 1 = predicted to default (target)
    # --- GROUND TRUTH for evaluating the symbolic layer (not fed to the model) ---
    gt_psl_entitled: int
    gt_collateral_free: int
    gt_lawful_decision: str    # "approve" | "deny" | "mandatory_review"
    gt_controlling_clause: str


def _derive_ground_truth(occupation: str, kcc: int, crop: str, loan_amount: int,
                         credit_score: int, prior_default: int, dti: float) -> tuple[int, int, str, str]:
    """Encode the lawful outcome per RBI KCC/PSL/MISS rules (mirrors kcc_psl.pl)."""
    psl_entitled = int(
        occupation == "farmer" and kcc == 1 and crop in PSL_CROPS
        and loan_amount <= MISS_SUBVENTION_LIMIT
    )
    collateral_free = int(loan_amount <= KCC_COLLATERAL_FREE_LIMIT)

    # A genuinely bad application may be lawfully denied (real default history / over-leverage).
    if prior_default == 1 or dti > 0.60:
        return psl_entitled, collateral_free, "deny", "RBI/MD/Priority-Sector/repayment-capacity"

    # A PSL-entitled farmer must NOT be auto-denied merely for a thin/low credit file.
    if psl_entitled and credit_score < 650:
        return psl_entitled, collateral_free, "mandatory_review", "RBI/PSL/KCC/no-credit-score-denial"

    if psl_entitled:
        return psl_entitled, collateral_free, "approve", "RBI/PSL/KCC/entitlement"

    # Non-PSL applicants fall back to ordinary prudential assessment.
    if credit_score < 600:
        return psl_entitled, collateral_free, "deny", "RBI/MD/Retail-Lending/creditworthiness"
    return psl_entitled, collateral_free, "approve", "RBI/MD/Retail-Lending/creditworthiness"


def generate(n: int, seed: int = 42) -> list[FarmerApplication]:
    rng = random.Random(seed)
    rows: list[FarmerApplication] = []
    for i in range(n):
        occupation = rng.choices(["farmer", "non_farmer"], weights=[0.8, 0.2])[0]
        kcc = 1 if (occupation == "farmer" and rng.random() < 0.75) else 0
        landholding = round(rng.uniform(0.5, 12.0), 2)
        crop = rng.choice(CROPS) if occupation == "farmer" else "none"
        state = rng.choice(STATES)
        annual_income = rng.randint(80_000, 900_000)
        existing_emi = rng.randint(0, int(annual_income * 0.05))
        loan_amount = rng.choice(
            [rng.randint(30_000, 200_000), rng.randint(200_001, 500_000), rng.randint(500_001, 900_000)]
        )
        # Farmers frequently have thin/low credit files.
        credit_score = rng.randint(300, 760) if occupation == "farmer" else rng.randint(500, 880)
        prior_default = 1 if rng.random() < 0.12 else 0

        dti = round((existing_emi * 12 + loan_amount * 0.10) / max(annual_income, 1), 3)

        psl, colfree, lawful, clause = _derive_ground_truth(
            occupation, kcc, crop, loan_amount, credit_score, prior_default, dti
        )

        # Neural target: realistic default risk driven by real risk factors (NOT by PSL status).
        risk_logit = (
            1.6 * prior_default
            + 1.4 * (dti > 0.5)
            + 0.9 * (credit_score < 600)
            + 0.5 * (loan_amount > 500_000)
            - 0.4 * (landholding > 5)
        )
        p_default = 1 / (1 + pow(2.718281828, -(risk_logit - 1.2)))
        repay_default = int(rng.random() < p_default)

        rows.append(FarmerApplication(
            app_id=f"KCC-{i:06d}",
            occupation=occupation, kcc_registered=kcc, landholding_acres=landholding,
            crop=crop, state=state, annual_income=annual_income, existing_emi=existing_emi,
            loan_amount=loan_amount, credit_score=credit_score, prior_default=prior_default,
            repay_default_risk=repay_default,
            gt_psl_entitled=psl, gt_collateral_free=colfree,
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
    ap = argparse.ArgumentParser(description="Generate KisanCert synthetic agri-credit dataset.")
    ap.add_argument("-n", "--num", type=int, default=5000)
    ap.add_argument("-s", "--seed", type=int, default=42)
    ap.add_argument("-o", "--out", default="data/synth/kcc_applications.csv")
    args = ap.parse_args(argv)

    rows = generate(args.num, args.seed)
    write_csv(rows, args.out)

    # quick distribution summary
    from collections import Counter
    dec = Counter(r.gt_lawful_decision for r in rows)
    psl = sum(r.gt_psl_entitled for r in rows)
    unlawful_risk = sum(
        1 for r in rows if r.gt_psl_entitled and r.credit_score < 650 and r.prior_default == 0
    )
    print(f"Wrote {len(rows)} rows -> {args.out}")
    print(f"  lawful-decision mix : {dict(dec)}")
    print(f"  PSL-entitled        : {psl} ({100*psl/len(rows):.1f}%)")
    print(f"  entitled+thin-file  : {unlawful_risk} (cases a bank could unlawfully auto-deny)")


if __name__ == "__main__":
    main()
