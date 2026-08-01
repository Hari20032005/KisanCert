"""KisanCert -- independent golden cases.

These cases are written by hand from the text of the RBI instruments, not
produced by the synthetic generator. That distinction matters: scoring the
engine against the generator only shows that two implementations of the same
reading agree with each other. These cases are an outside reference, so they
can genuinely disagree with the engine and reveal a misreading.

Each case records the expected outcome and the reasoning from the instrument,
so a reviewer with the circular in hand can check the label rather than trust it.

Fields per case:
  id, note      -- what the case is testing and why the label is what it is
  app           -- the application facts
  bank_decision -- what the lender's system decided
  deny_driver   -- the ground the lender gave, when it denied
  expect        -- expected lawful decision
  expect_clause -- expected controlling clause
  expect_violations -- clauses that must appear among the violations (may be empty)
"""

GOLDEN_CASES = [
    {
        "id": "G01-tenant-farmer-no-title",
        "note": ("KCC Master Circular FIDD.CO.FSD.BC.No.6/05.05.010/2018-19 extends the "
                 "scheme to tenant farmers, oral lessees and share croppers. Absence of "
                 "land title is therefore not a lawful ground for refusal."),
        "app": {"occupation": "farmer", "farmer_category": "tenant_farmer",
                "kcc_registered": 1, "activity": "crop_production", "crop": "paddy",
                "landholding_acres": 0.0, "annual_income": 200000, "existing_emi": 1000,
                "loan_amount": 120000, "credit_score": 700, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Bihar"},
        "bank_decision": "deny", "deny_driver": "landholding",
        "expect": "mandatory_review", "expect_clause": "KCC-MC/eligibility/3.1",
        "expect_violations": ["KCC-MC/eligibility/3.1"],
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
        "expect": "approve", "expect_clause": "PSL-25/agriculture/entitlement",
        "expect_violations": ["COLL-24/collateral-demand"],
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
        "expect": "approve", "expect_clause": "PSL-25/agriculture/entitlement",
        "expect_violations": [],
    },
    {
        "id": "G04-fisheries-above-allied-subceiling",
        "note": ("Under MISS the interest benefit for loans taken exclusively for animal "
                 "husbandry or fisheries runs only to Rs 2,00,000. A Rs 2,60,000 fisheries "
                 "loan stays priority sector but is not subvention eligible."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "fisheries", "crop": "none",
                "landholding_acres": 1.0, "annual_income": 400000, "existing_emi": 1500,
                "loan_amount": 260000, "credit_score": 700, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 9.0, "repaid_on_time": 1,
                "state": "Tamil_Nadu"},
        "bank_decision": "approve", "deny_driver": None,
        "expect": "approve", "expect_clause": "PSL-25/agriculture/entitlement",
        "expect_violations": [],       # not subvention eligible, so no rate overcharge
        "expect_subvention": False,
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
        "expect": "approve", "expect_clause": "PSL-25/agriculture/entitlement",
        "expect_violations": ["MISS-25/rate-overcharge"],
    },
    {
        "id": "G06-prior-default-lawful-denial",
        "note": ("Entitlement does not displace prudential assessment. A recorded prior "
                 "default is a lawful ground to decline, and the engine must not gate it."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "maize",
                "landholding_acres": 3.0, "annual_income": 250000, "existing_emi": 1500,
                "loan_amount": 160000, "credit_score": 690, "prior_default": 1,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 0,
                "state": "Uttar_Pradesh"},
        "bank_decision": "deny", "deny_driver": "prior_default",
        "expect": "deny", "expect_clause": "PSL-25/repayment-capacity",
        "expect_violations": [],
    },
    {
        "id": "G07-entitled-denied-on-thin-file",
        "note": ("An entitled farmer with a thin credit file, no default and a debt ratio "
                 "within limits should not be refused on the score alone. Karnataka issued "
                 "a written advisory to this effect; note the weaker legal weight."),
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
    },
    {
        "id": "G08-non-farmer-no-entitlement",
        "note": ("A non-farmer applicant holds no priority sector entitlement, so ordinary "
                 "creditworthiness applies and a low score is a lawful ground to decline."),
        "app": {"occupation": "non_farmer", "farmer_category": "none",
                "kcc_registered": 0, "activity": "none", "crop": "none",
                "landholding_acres": 0.0, "annual_income": 400000, "existing_emi": 5000,
                "loan_amount": 250000, "credit_score": 540, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 11.0, "repaid_on_time": 1,
                "state": "Maharashtra"},
        "bank_decision": "deny", "deny_driver": "credit_score",
        "expect": "deny", "expect_clause": "RETAIL/creditworthiness",
        "expect_violations": [],
    },
    {
        "id": "G09-loan-above-miss-ceiling-not-entitled",
        "note": ("The priority sector entitlement encoded here runs to the MISS ceiling of "
                 "Rs 3,00,000. A Rs 6,00,000 crop loan falls outside it, so a denial on "
                 "ordinary grounds is lawful."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 1, "activity": "crop_production", "crop": "sugarcane",
                "landholding_acres": 8.0, "annual_income": 700000, "existing_emi": 4000,
                "loan_amount": 600000, "credit_score": 560, "prior_default": 0,
                "collateral_demanded": 1, "rate_charged": 10.0, "repaid_on_time": 1,
                "state": "Punjab"},
        "bank_decision": "deny", "deny_driver": "credit_score",
        "expect": "deny", "expect_clause": "RETAIL/creditworthiness",
        "expect_violations": [],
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
        "expect": "deny", "expect_clause": "PSL-25/repayment-capacity",
        "expect_violations": [],
    },
    {
        "id": "G11-shg-member-entitled",
        "note": ("The KCC Master Circular covers Self Help Group and Joint Liability Group "
                 "members. An SHG member with a clean record is entitled."),
        "app": {"occupation": "farmer", "farmer_category": "shg_member",
                "kcc_registered": 1, "activity": "animal_husbandry", "crop": "none",
                "landholding_acres": 0.6, "annual_income": 160000, "existing_emi": 500,
                "loan_amount": 90000, "credit_score": 480, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
                "state": "Tamil_Nadu"},
        "bank_decision": "deny", "deny_driver": "credit_score",
        "expect": "mandatory_review", "expect_clause": "KA-ADV/no-credit-score-denial",
        "expect_violations": ["KA-ADV/no-credit-score-denial"],
        "expect_subvention": True,
    },
    {
        "id": "G12-unregistered-farmer-no-kcc",
        "note": ("The entitlement encoded here follows a valid KCC. A farmer without one "
                 "is assessed on ordinary terms, so a low score denial is lawful."),
        "app": {"occupation": "farmer", "farmer_category": "owner_cultivator",
                "kcc_registered": 0, "activity": "crop_production", "crop": "wheat",
                "landholding_acres": 2.5, "annual_income": 220000, "existing_emi": 1000,
                "loan_amount": 130000, "credit_score": 520, "prior_default": 0,
                "collateral_demanded": 0, "rate_charged": 10.0, "repaid_on_time": 1,
                "state": "Uttar_Pradesh"},
        "bank_decision": "deny", "deny_driver": "credit_score",
        "expect": "deny", "expect_clause": "RETAIL/creditworthiness",
        "expect_violations": [],
    },
]
