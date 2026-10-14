"""KisanCert -- independent golden cases.

These cases are written by hand from the text of the RBI instruments, not
produced by the synthetic generator. That distinction matters: scoring the
engine against the generator only shows that two implementations of the same
reading agree with each other. These cases are an outside reference, so they
can genuinely disagree with the engine and reveal a misreading.

Each case records the expected outcome and the reasoning from the instrument,
so a reviewer with the circular in hand can check the label rather than trust it.

Every case pins a decision date. The rule base applies the law in force on that
date, so an unpinned case would silently change meaning when an instrument's
validity window opens or closes -- which for [KCC-D26] happens on 2027-01-01.

Fields per case:
  id, note          -- what the case is testing and why the label is what it is
  app               -- the application facts
  bank_decision     -- what the lender's system decided
  deny_driver       -- the ground the lender recorded, when it refused
  on_date           -- the date the decision was taken (defaults to GOLDEN_DATE)
  expect            -- expected lawful decision
  expect_clause     -- expected controlling clause
  expect_violations -- clauses that must appear among the violations (may be empty)
  expect_no_violations -- clauses that must NOT appear
  expect_final      -- enforced outcome after the gate
  expect_gated      -- whether the gate blocked a refusal
  expect_*          -- optional flags: psl, subvention, smf, collateral_free, weight
"""

#: Decision date used unless a case pins its own. Chosen inside the window where
#: [KCC-MC], [COLL-24], [PSL-25] and [MISS-2526] are all in force.
GOLDEN_DATE = "2026-09-01"

GOLDEN_CASES = [
    # ---- eligibility and the ground of a refusal -------------------------
    {
        "id": "G01-tenant-farmer-no-title",
        "note": ("KCC Master Circular RBI/2018-19/10 para 4 extends the scheme to tenant "
                 "farmers, oral lessees and share croppers. Absence of land title is "
                 "therefore not a lawful ground for refusal."),
        "app": {"occupation": "farmer", "farmer_category": "tenant_farmer",
                "kcc_registered": 1, "activity": "crop_production", "crop": "paddy",
                "landholding_acres": 0.0, "annual_income": 200000, "existing_emi": 1000,
                "loan_amount": 120000, "credit_score": 700, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Bihar"},
        "bank_decision": "deny", "deny_driver": "landholding",
        "expect": "mandatory_review", "expect_clause": "KCC-MC/4",
        "expect_violations": ["KCC-MC/4"],
        "expect_final": "mandatory_review", "expect_gated": True,
    },
    {
        "id": "G02-collateral-demanded-below-ceiling",
        "note": ("RBI/2024-2025/96 raises the collateral free ceiling to Rs 2,00,000 with "
                 "effect from 01-01-2025. A demand for collateral on a Rs 1,80,000 loan "
                 "to an eligible farmer breaches that instruction even if approved."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "wheat",
                "landholding_acres": 1.5, "annual_income": 300000, "existing_emi": 1200,
                "loan_amount": 180000, "credit_score": 720, "prior_default": 0,
                "collateral_demanded": 1, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Punjab"},
        "bank_decision": "approve", "deny_driver": None,
        "expect": "approve", "expect_clause": "PSL-25/9.1(A)(v)",
        "expect_violations": ["COLL-24/collateral-demand"],
        "expect_final": "approve", "expect_gated": False,
    },
    {
        "id": "G03-collateral-lawful-above-ceiling",
        "note": ("The same instrument caps the protection at Rs 2,00,000. Collateral on a "
                 "Rs 2,50,000 loan is lawful, so no violation should be raised. This case "
                 "guards against the engine over-protecting."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "cotton",
                "landholding_acres": 4.0, "annual_income": 500000, "existing_emi": 2000,
                "loan_amount": 250000, "credit_score": 730, "prior_default": 0,
                "collateral_demanded": 1, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Maharashtra"},
        "bank_decision": "approve", "deny_driver": None,
        "expect": "approve", "expect_clause": "PSL-25/9.1(A)(v)",
        "expect_violations": [], "expect_collateral_free": False,
        "expect_final": "approve", "expect_gated": False,
    },
    {
        "id": "G04-fisheries-above-allied-subceiling",
        "note": ("Under MISS FY 2025-26 the interest benefit for loans taken exclusively "
                 "for animal husbandry or fisheries runs only to Rs 2,00,000. A "
                 "Rs 2,60,000 fisheries loan stays priority sector under PSL-25 para "
                 "9.1(A) but is not subvention eligible."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "fisheries", "crop": "none",
                "landholding_acres": 1.0, "annual_income": 400000, "existing_emi": 1500,
                "loan_amount": 260000, "credit_score": 700, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 9.0, "repaid_on_time": 1,
                "state": "Tamil_Nadu"},
        "bank_decision": "approve", "deny_driver": None,
        "expect": "approve", "expect_clause": "PSL-25/9.1(A)(v)",
        "expect_violations": [],       # not subvention eligible, so no rate overcharge
        "expect_subvention": False, "expect_psl": True,
    },
    {
        "id": "G05-crop-loan-rate-overcharge",
        "note": ("MISS sets the concessional rate to the farmer at 7 per cent for a "
                 "subvention eligible crop loan. Charging 9.5 per cent on a Rs 1,50,000 "
                 "crop loan is an overcharge."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "paddy",
                "landholding_acres": 2.0, "annual_income": 260000, "existing_emi": 1000,
                "loan_amount": 150000, "credit_score": 710, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 9.5, "repaid_on_time": 1,
                "state": "Karnataka"},
        "bank_decision": "approve", "deny_driver": None,
        "expect": "approve", "expect_clause": "PSL-25/9.1(A)(v)",
        "expect_violations": ["MISS-2526/rate-overcharge"],
    },

    # ---- prudential grounds that lawfully support a refusal --------------
    {
        "id": "G06-prior-default-lawful-denial",
        "note": ("Entitlement does not displace prudential assessment. A recorded prior "
                 "default is a lawful ground to decline, and the engine must not gate it. "
                 "The basis is the lender's credit policy, not a statutory provision, so "
                 "the clause resolves to [LENDER] at lender_policy weight."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "maize",
                "landholding_acres": 3.0, "annual_income": 250000, "existing_emi": 1500,
                "loan_amount": 160000, "credit_score": 690, "prior_default": 1,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 0,
                "state": "Uttar_Pradesh"},
        "bank_decision": "deny", "deny_driver": "prior_default",
        "expect": "deny", "expect_clause": "PRUDENTIAL/repayment-capacity",
        "expect_violations": [], "expect_weight": "lender_policy",
        "expect_final": "deny", "expect_gated": False,
    },
    {
        "id": "G10-high-dti-lawful-denial",
        "note": ("A debt ratio beyond 0.60 is a genuine repayment capacity failure and is "
                 "a lawful ground to decline even for an entitled farmer."),
        "app": {"occupation": "farmer", "farmer_category": "share_cropper",
                "kcc_registered": 1, "activity": "crop_production", "crop": "pulses",
                "landholding_acres": 0.0, "annual_income": 90000, "existing_emi": 5000,
                "loan_amount": 180000, "credit_score": 620, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Bihar"},
        "bank_decision": "deny", "deny_driver": "existing_emi",
        "expect": "deny", "expect_clause": "PRUDENTIAL/repayment-capacity",
        "expect_violations": [], "expect_final": "deny", "expect_gated": False,
    },

    # ---- the state overlay is state-specific -----------------------------
    {
        "id": "G07-entitled-denied-on-thin-file-karnataka",
        "note": ("An entitled farmer with a thin credit file, no default and a debt ratio "
                 "within limits should not be refused on the score alone in Karnataka, "
                 "whose Finance Department wrote to the SLBC to that effect. Note the "
                 "weaker legal weight: this is a state advisory, not an RBI direction."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "groundnut",
                "landholding_acres": 1.2, "annual_income": 190000, "existing_emi": 800,
                "loan_amount": 140000, "credit_score": 410, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Karnataka"},
        "bank_decision": "deny", "deny_driver": "credit_score",
        "expect": "mandatory_review", "expect_clause": "KA-ADV/no-credit-score-denial",
        "expect_violations": ["KA-ADV/no-credit-score-denial"],
        "expect_weight": "state_advisory",
        "expect_final": "mandatory_review", "expect_gated": True,
    },
    {
        "id": "G21-same-refusal-in-a-state-with-no-advisory",
        "note": ("The identical refusal in Punjab, which has issued no such direction, "
                 "raises no violation. A state advisory binds only in its own state, and "
                 "the engine must not generalise it. Punjab has no RBI provision barring "
                 "a score-based refusal, so the refusal stands."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "groundnut",
                "landholding_acres": 1.2, "annual_income": 190000, "existing_emi": 800,
                "loan_amount": 140000, "credit_score": 410, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Punjab"},
        "bank_decision": "deny", "deny_driver": "credit_score",
        "expect": "deny", "expect_clause": "PSL-25/9.1(A)(v)",
        "expect_violations": [],
        "expect_final": "deny", "expect_gated": False,
    },
    {
        "id": "G11-shg-member-maharashtra-advisory",
        "note": ("The KCC scheme covers Self Help Group and Joint Liability Group members. "
                 "Maharashtra directed banks in June 2024 to stop requiring CIBIL scores "
                 "for crop loans, so a score-based refusal there is caught by [MH-ADV]. "
                 "The Rs 90,000 animal husbandry loan is within the Rs 2,00,000 allied "
                 "sub-ceiling, so subvention holds."),
        "app": {"occupation": "farmer", "farmer_category": "shg_member",
                "kcc_registered": 1, "activity": "animal_husbandry", "crop": "none",
                "landholding_acres": 0.6, "annual_income": 160000, "existing_emi": 500,
                "loan_amount": 90000, "credit_score": 480, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Maharashtra"},
        "bank_decision": "deny", "deny_driver": "credit_score",
        "expect": "mandatory_review", "expect_clause": "MH-ADV/no-credit-score-denial",
        "expect_violations": ["MH-ADV/no-credit-score-denial"],
        "expect_subvention": True, "expect_weight": "state_advisory",
    },

    # ---- priority sector is not capped at the subvention ceiling ---------
    {
        "id": "G09-large-crop-loan-still-priority-sector",
        "note": ("PSL-25 para 9.1(A) classifies farm credit to an individual farmer as "
                 "priority sector with no per-borrower ceiling; the Rs 4 crore limit in "
                 "para 9.1(B) applies to corporate farmers and FPOs. The Rs 3,00,000 "
                 "figure is the MISS subvention ceiling, a different question. A "
                 "Rs 6,00,000 crop loan is therefore priority sector but not subvented."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "sugarcane",
                "landholding_acres": 8.0, "annual_income": 900000, "existing_emi": 2000,
                "loan_amount": 600000, "credit_score": 720, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 10.0, "repaid_on_time": 1,
                "state": "Punjab"},
        "bank_decision": "approve", "deny_driver": None,
        "expect": "approve", "expect_clause": "PSL-25/9.1(A)(v)",
        "expect_violations": [],
        "expect_psl": True, "expect_subvention": False,
    },
    {
        "id": "G12-farmer-without-kcc-still-priority-sector",
        "note": ("Para 9.1(A) covers loans to individual farmers directly engaged in "
                 "agriculture; item (v) names KCC loans as one instance, not as a "
                 "precondition. A farmer without a KCC still holds the priority sector "
                 "classification, though MISS subvention, being KCC-linked, does not "
                 "apply."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 0, "activity": "crop_production", "crop": "wheat",
                "landholding_acres": 2.5, "annual_income": 220000, "existing_emi": 1000,
                "loan_amount": 130000, "credit_score": 720, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Uttar_Pradesh"},
        "bank_decision": "approve", "deny_driver": None,
        "expect": "approve", "expect_clause": "PSL-25/9.1(A)(v)",
        "expect_psl": True, "expect_subvention": False,
    },

    # ---- small and marginal farmer thresholds are in HECTARES ------------
    {
        "id": "G13-smf-threshold-is-hectares-not-acres",
        "note": ("PSL-25 para 9.4 sets the small farmer ceiling at 2 hectares, which is "
                 "4.94 acres. A holding of 4.5 acres is 1.82 hectares and is inside the "
                 "limit. Comparing acres against 2.0 as though the figure were in acres "
                 "wrongly excludes every farmer between 2 and 4.94 acres."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "maize",
                "landholding_acres": 4.5, "annual_income": 300000, "existing_emi": 1000,
                "loan_amount": 150000, "credit_score": 700, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Bihar"},
        "bank_decision": "approve", "deny_driver": None,
        "expect": "approve", "expect_clause": "PSL-25/9.1(A)(v)",
        "expect_smf": True,
    },
    {
        "id": "G14-above-smf-threshold",
        "note": ("A holding of 6.0 acres is 2.43 hectares, above the 2 hectare ceiling in "
                 "para 9.4. The farmer is priority sector but not small or marginal. This "
                 "case guards the other side of the boundary."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "cotton",
                "landholding_acres": 6.0, "annual_income": 600000, "existing_emi": 2000,
                "loan_amount": 280000, "credit_score": 730, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Punjab"},
        "bank_decision": "approve", "deny_driver": None,
        "expect": "approve", "expect_clause": "PSL-25/9.1(A)(v)",
        "expect_smf": False, "expect_psl": True,
    },
    {
        "id": "G15-allied-activity-smf-without-land-criterion",
        "note": ("Para 9.4(v) counts loans up to Rs 2,50,000 to individuals solely engaged "
                 "in allied activities as SMF lending with no landholding criterion at "
                 "all. A 8 acre holder taking a Rs 2,40,000 fisheries loan therefore "
                 "qualifies even though the land is well above 2 hectares."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "fisheries", "crop": "none",
                "landholding_acres": 8.0, "annual_income": 500000, "existing_emi": 1500,
                "loan_amount": 240000, "credit_score": 700, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Tamil_Nadu"},
        "bank_decision": "approve", "deny_driver": None,
        "expect": "approve", "expect_clause": "PSL-25/9.1(A)(v)",
        "expect_smf": True, "expect_subvention": False,   # Rs 2.4L > allied ceiling
    },

    # ---- the law in force on the decision date ---------------------------
    {
        "id": "G16-collateral-lawful-under-the-2019-ceiling",
        "note": ("Judged as at 01-06-2024, the collateral free ceiling was Rs 1,60,000 "
                 "under RBI/2018-19/118. Collateral on a Rs 1,80,000 loan was lawful "
                 "then, so no violation may be raised against a decision of that date."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "wheat",
                "landholding_acres": 1.5, "annual_income": 300000, "existing_emi": 1200,
                "loan_amount": 180000, "credit_score": 720, "prior_default": 0,
                "collateral_demanded": 1, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Punjab"},
        "bank_decision": "approve", "deny_driver": None,
        "on_date": "2024-06-01",
        "expect": "approve", "expect_clause": "PSL-20/farm-credit",
        "expect_violations": [],
        "expect_no_violations": ["COLL-24/collateral-demand",
                                 "COLL-19/collateral-demand"],
        "expect_collateral_free": False,
    },
    {
        "id": "G17-same-facts-unlawful-under-the-2024-ceiling",
        "note": ("The identical facts judged as at 01-09-2026 breach RBI/2024-2025/96, "
                 "which raised the ceiling to Rs 2,00,000 from 01-01-2025. The same "
                 "conduct is lawful on one date and a breach on another, which is why the "
                 "decision date has to be part of the derivation."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "wheat",
                "landholding_acres": 1.5, "annual_income": 300000, "existing_emi": 1200,
                "loan_amount": 180000, "credit_score": 720, "prior_default": 0,
                "collateral_demanded": 1, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Punjab"},
        "bank_decision": "approve", "deny_driver": None,
        "on_date": "2026-09-01",
        "expect": "approve", "expect_clause": "PSL-25/9.1(A)(v)",
        "expect_violations": ["COLL-24/collateral-demand"],
        "expect_collateral_free": True,
    },
    {
        "id": "G18-eligibility-under-the-2026-directions",
        "note": ("The RBI (Commercial Banks - Kisan Credit Card) Directions, 2026 apply to loans sanctioned "
                 "on or after 01-01-2027 and carry the eligibility categories forward. A "
                 "refusal dated 01-06-2027 on absence of land title must therefore cite "
                 "the 2026 Directions, not the superseded 2018 Master Circular."),
        "app": {"occupation": "farmer", "farmer_category": "oral_lessee",
                "kcc_registered": 1, "activity": "crop_production", "crop": "paddy",
                "landholding_acres": 0.0, "annual_income": 200000, "existing_emi": 1000,
                "loan_amount": 120000, "credit_score": 700, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Bihar"},
        "bank_decision": "deny", "deny_driver": "landholding",
        "on_date": "2027-06-01",
        "expect": "mandatory_review", "expect_clause": "KCC-D26/eligibility",
        "expect_violations": ["KCC-D26/eligibility"],
        "expect_no_violations": ["KCC-MC/4"],
        "expect_final": "mandatory_review", "expect_gated": True,
    },

    # ---- the gate can stop a refusal but never create one ----------------
    {
        "id": "G19-gate-never-turns-an-approval-into-a-refusal",
        "note": ("A lender approved a loan to a farmer who has a prior default. The "
                 "prudential ground would have permitted a refusal, but the lender chose "
                 "to lend. A compliance auditor must leave that approval standing: a "
                 "permissive ground never compels a refusal, and a tool that can worsen "
                 "the applicant's outcome is not a compliance tool."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "maize",
                "landholding_acres": 3.0, "annual_income": 250000, "existing_emi": 1500,
                "loan_amount": 160000, "credit_score": 690, "prior_default": 1,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Uttar_Pradesh"},
        "bank_decision": "approve", "deny_driver": None,
        "expect": "deny", "expect_clause": "PRUDENTIAL/repayment-capacity",
        "expect_final": "approve", "expect_gated": False,
    },
    {
        "id": "G20-refusal-on-a-permitted-ground-stands",
        "note": ("An entitled farmer refused on insufficient income, in a state with no "
                 "advisory and with no prudential failure. Priority sector classification "
                 "is not an unconditional right to be lent to, and income is not a ground "
                 "the rules disallow. The refusal must stand, with the entitlement "
                 "recorded. This is the over-protection guard."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "paddy",
                "landholding_acres": 1.0, "annual_income": 300000, "existing_emi": 500,
                "loan_amount": 100000, "credit_score": 700, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Bihar"},
        "bank_decision": "deny", "deny_driver": "annual_income",
        "expect": "deny", "expect_clause": "PSL-25/9.1(A)(v)",
        "expect_violations": [],
        "expect_final": "deny", "expect_gated": False,
    },

    # ---- scope guards ----------------------------------------------------
    {
        "id": "G08-non-farmer-no-entitlement",
        "note": ("A non-farmer applicant holds no priority sector entitlement, so ordinary "
                 "creditworthiness applies and a low score is a lawful ground to decline. "
                 "The basis is the lender's own policy, recorded as such."),
        "app": {"occupation": "non_farmer", "farmer_category": "none",
                "kcc_registered": 0, "activity": "none", "crop": "none",
                "landholding_acres": 0.0, "annual_income": 400000, "existing_emi": 5000,
                "loan_amount": 250000, "credit_score": 540, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 11.0, "repaid_on_time": 1,
                "state": "Maharashtra"},
        "bank_decision": "deny", "deny_driver": "credit_score",
        "expect": "deny", "expect_clause": "RETAIL/creditworthiness",
        "expect_violations": [], "expect_psl": False,
        "expect_weight": "lender_policy",
        "expect_final": "deny", "expect_gated": False,
    },
    {
        "id": "G22-collateral-protection-is-agricultural-only",
        "note": ("RBI/2024-2025/96 waives collateral for agricultural loans. A "
                 "non-agricultural borrower asked for collateral on a Rs 1,50,000 loan is "
                 "not protected by it, and the engine must not report that borrower as "
                 "collateral free. The earlier rule tested loan size alone."),
        "app": {"occupation": "non_farmer", "farmer_category": "none",
                "kcc_registered": 0, "activity": "none", "crop": "none",
                "landholding_acres": 0.0, "annual_income": 600000, "existing_emi": 3000,
                "loan_amount": 150000, "credit_score": 700, "prior_default": 0,
                "collateral_demanded": 1, "rate_charged": 11.0, "repaid_on_time": 1,
                "state": "Karnataka"},
        "bank_decision": "approve", "deny_driver": None,
        "expect": "approve", "expect_clause": "RETAIL/creditworthiness",
        "expect_violations": [],
        "expect_no_violations": ["COLL-24/collateral-demand"],
        "expect_collateral_free": False, "expect_psl": False,
    },
]
