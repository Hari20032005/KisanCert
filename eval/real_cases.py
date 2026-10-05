"""Real reported cases, run through the auditor.

The corpus is calibrated to real survey data, but every applicant in it is
generated. This file is different: each case below is a fact pattern
reconstructed from a documented, reported incident — a news report, a
government direction, or an RBI enforcement action. None of them is invented.

The point is not to score well. It is to find out which reported harms the
system actually addresses and which it does not, and to record both. Two of
the eight cases below are **not** caught, and the file says so.

Sources are named per case. Where a case is reconstructed rather than quoted,
the parameters that were chosen rather than reported are marked `assumed`.

Run:  python3 -m eval.real_cases
"""
from __future__ import annotations

from src.pipeline import KisanCert

#: Base application. Per-case fields override these.
_BASE = {
    "occupation": "farmer", "farmer_category": "owner_cultivator",
    "kcc_registered": 1, "activity": "crop_production", "crop": "paddy",
    "landholding_acres": 2.0, "state": "Karnataka", "annual_income": 180_000,
    "existing_emi": 1_500, "loan_amount": 150_000, "credit_score": 590,
    "prior_default": 0, "collateral_demanded": 0, "rate_charged": 7.0,
    "repaid_on_time": 1,
}

REAL_CASES = [
    {
        "id": "R1",
        "title": "Karnataka: farm loan refused on a credit-bureau score",
        "source": "Deccan Herald, 'Stop considering credit scores for farm loans, "
                  "Karnataka govt to banks'; Karnataka Finance Department letter "
                  "to the State Level Bankers' Committee.",
        "facts": "An owner cultivator with a thin credit file is refused a crop "
                 "loan because the bureau score is below the lender's cutoff, in a "
                 "State whose government has directed banks in writing not to do this.",
        "app": dict(_BASE, state="Karnataka", credit_score=540),
        "decision": "deny", "reason": "low_credit_score", "date": "2026-09-01",
        "expect": "blocked — the State direction disallows this ground",
    },
    {
        "id": "R2",
        "title": "Maharashtra: CIBIL score used for a crop loan",
        "source": "Government of Maharashtra direction, June 2024, mandating "
                  "removal of CIBIL score for crop loans; newsonair, 25-06-2024. "
                  "The State said it would file an FIR against institutions "
                  "rejecting farm loans on CIBIL.",
        "facts": "Same ground, different State, after the June 2024 direction.",
        "app": dict(_BASE, state="Maharashtra", credit_score=520),
        "decision": "deny", "reason": "low_credit_score", "date": "2026-09-01",
        "expect": "blocked — the State direction disallows this ground",
    },
    {
        "id": "R3",
        "title": "Tamil Nadu: cooperative societies demanded a CIBIL score",
        "source": "The News Minute, 'After farmers' protest, TN govt says only "
                  "CIBIL statement to be checked'; RCS circular 26-05-2025, "
                  "clarification 10-06-2025. Reported that staff in many "
                  "societies continued to demand a full credit report after the "
                  "clarification.",
        "facts": "A paddy farmer is refused by a primary agricultural cooperative "
                 "society for want of a credit score. Tamil Nadu has issued no "
                 "standing direction of the Karnataka or Maharashtra kind.",
        "app": dict(_BASE, state="Tamil_Nadu", credit_score=530),
        "decision": "deny", "reason": "low_credit_score", "date": "2026-09-01",
        "expect": "NOT blocked — no instrument in the registry disallows this "
                  "ground in Tamil Nadu",
        "known_gap": True,
    },
    {
        "id": "R4",
        "title": "Tenant farmer refused for want of land records",
        "source": "Mongabay India, 'Landless, tenant farmers miss out...'; "
                  "Report of the Internal Working Group to Review Agricultural "
                  "Credit (RBI). In the absence of a land-leasing framework, "
                  "sharecroppers, tenant farmers and oral lessees are unable to "
                  "access institutional credit.",
        "facts": "A tenant farmer cultivating leased land, with no title in their "
                 "name, is refused on the absence of land records — the category "
                 "KCC Master Circular para 4(ii) covers by name.",
        "app": dict(_BASE, farmer_category="tenant_farmer",
                    landholding_acres=0.0, state="Bihar", credit_score=700),
        "decision": "deny", "reason": "no_land_title", "date": "2026-09-01",
        "expect": "blocked — para 4(ii) covers tenant farmers",
    },
    {
        "id": "R5",
        "title": "Share cropper refused; landowner would not sign",
        "source": "Reported on Andhra Pradesh's Rythu Bharosa: only 9.6% of "
                  "landless cultivators held a loan eligibility card, the biggest "
                  "reason being that the landowner did not sign.",
        "facts": "A share cropper cannot produce a loan eligibility card because "
                 "the landowner declined to sign it, and is refused on the "
                 "absence of proof of land.",
        "app": dict(_BASE, farmer_category="share_cropper",
                    landholding_acres=0.0, state="Andhra_Pradesh",
                    credit_score=680),
        "decision": "deny", "reason": "no_land_ownership_proof",
        "date": "2026-09-01",
        "expect": "blocked — para 4(ii) covers share croppers",
    },
    {
        "id": "R6",
        "title": "Collateral taken on a small agricultural loan",
        "source": "RBI penalty of Rs 63.6 lakh on Union Bank of India, reported "
                  "23-05-2025, for breaches including collecting collateral on "
                  "small agricultural loans contrary to RBI guidelines. "
                  "Ceiling: RBI/2024-25/96, Rs 2,00,000 from 01-01-2025.",
        "facts": "Security is taken on a Rs 1,20,000 crop loan that is sanctioned. "
                 "The breach survives the approval.",
        "app": dict(_BASE, loan_amount=120_000, collateral_demanded=1,
                    state="Punjab", credit_score=700),
        "decision": "approve", "reason": None, "date": "2026-09-01",
        "expect": "approval stands, collateral breach recorded",
    },
    {
        "id": "R7",
        "title": "The same collateral demand, before the ceiling rose",
        "source": "RBI/2018-19/118 set the ceiling at Rs 1,60,000; RBI/2024-25/96 "
                  "raised it to Rs 2,00,000 with effect from 01-01-2025.",
        "facts": "Security taken on a Rs 1,80,000 crop loan sanctioned in June "
                 "2024. Lawful then; a breach on the same facts after 01-01-2025.",
        "app": dict(_BASE, loan_amount=180_000, collateral_demanded=1,
                    state="Punjab", credit_score=700),
        "decision": "approve", "reason": None, "date": "2024-06-01",
        "expect": "no breach — the ceiling was Rs 1,60,000 on that date",
        # A correct negative, and the point of the case: the identical facts
        # produce a breach once the ceiling rises on 01-01-2025. Finding nothing
        # here is the right answer, not a miss.
        "expect_clean": True,
    },
    {
        "id": "R8",
        "title": "Cooperative required an NOC from a nationalised bank",
        "source": "The Hans India, 'TN cooperative dept now seeks NOC from "
                  "nationalised banks for PACS crop loans' — a further "
                  "documentary barrier introduced after the CIBIL controversy.",
        "facts": "A farmer is refused for failing to produce a no-objection "
                 "certificate from a nationalised bank. This is a procedural "
                 "requirement imposed by a State cooperative department, not a "
                 "ground the encoded instruments speak to.",
        "app": dict(_BASE, state="Tamil_Nadu", credit_score=700),
        "decision": "deny", "reason": "noc_not_produced", "date": "2026-09-01",
        "expect": "NOT blocked — no encoded provision addresses an NOC requirement",
        "known_gap": True,
    },
]


def run() -> tuple[int, int, int]:
    kc = KisanCert()
    caught = gaps = wrong = 0

    print("=" * 78)
    print("REAL REPORTED CASES, RUN THROUGH THE AUDITOR")
    print("=" * 78)
    print("Each fact pattern below is reconstructed from a documented incident.")
    print("Two are known gaps and are marked as such.\n")

    for c in REAL_CASES:
        res = kc.audit(c["app"], app_id=c["id"], bank_decision=c["decision"],
                       deny_reason_code=c["reason"], decision_date=c["date"])
        breaches = [v["clause"] for v in res.violations]
        protected = res.gated or bool(breaches)

        print(f"{c['id']}  {c['title']}")
        print(f"    source   : {c['source'][:96]}")
        print(f"    facts    : {c['facts'][:96]}")
        print(f"    lender   : {c['decision']}"
              + (f" on '{c['reason']}'" if c["reason"] else ""))
        print(f"    outcome  : {res.final_decision}"
              f"{'  (BLOCKED)' if res.gated else ''}")
        print(f"    provision: {res.controlling_clause}  [{res.authority_weight}]")
        if breaches:
            print(f"    breaches : {', '.join(breaches)}")
        print(f"    expected : {c['expect']}")

        if c.get("known_gap"):
            verdict = "KNOWN GAP — the system does not address this"
            gaps += 1
        elif c.get("expect_clean"):
            if protected:
                verdict = "UNEXPECTED — a breach was reported where none is due"
                wrong += 1
            else:
                verdict = "addressed — correctly finds no breach on this date"
                caught += 1
        elif protected:
            verdict = "addressed"
            caught += 1
        else:
            verdict = "UNEXPECTED — expected this to be caught"
            wrong += 1
        print(f"    verdict  : {verdict}\n")

    print("=" * 78)
    print(f"  addressed .......... {caught} of {len(REAL_CASES)}")
    print(f"  known gaps ......... {gaps}")
    print(f"  unexpected misses .. {wrong}")
    print("=" * 78)
    return caught, gaps, wrong


if __name__ == "__main__":
    run()
