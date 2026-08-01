"""KisanCert -- constraint gate (Layer 3).

Given the bank's decision and the symbolic entitlement result, decide the
enforced outcome. An unlawful denial of an entitled farmer is blocked before
issuance and escalated to mandatory human review: the system prevents the
denial rather than explaining it afterwards.
"""
from __future__ import annotations

from dataclasses import dataclass

_REDRESSAL = {
    "KA-ADV/no-credit-score-denial":
        "Banking Ombudsman under RB-IOS (cms.rbi.org.in); State Level Bankers Committee",
    "KCC-MC/eligibility/3.1":
        "Banking Ombudsman under RB-IOS (cms.rbi.org.in); District Level Consultative Committee",
    "COLL-24/collateral-demand":
        "Banking Ombudsman under RB-IOS (cms.rbi.org.in); NABARD grievance cell",
    "MISS-25/rate-overcharge":
        "Banking Ombudsman under RB-IOS (cms.rbi.org.in); lending bank nodal officer",
    "PSL-25/agriculture/entitlement":
        "Banking Ombudsman under RB-IOS (cms.rbi.org.in)",
    "PSL-25/repayment-capacity":
        "Banking Ombudsman under RB-IOS (cms.rbi.org.in)",
    "RETAIL/creditworthiness":
        "Banking Ombudsman under RB-IOS (cms.rbi.org.in)",
}
_DEFAULT_REDRESSAL = "Banking Ombudsman under RB-IOS (cms.rbi.org.in)"


@dataclass
class GateOutcome:
    final_decision: str      # approve | deny | mandatory_review
    gated: bool              # True when an unlawful denial was blocked
    redressal_channel: str


def apply_gate(bank_decision: str, lawful_decision: str, unlawful_denial: bool,
               controlling_clause: str) -> GateOutcome:
    redressal = _REDRESSAL.get(controlling_clause, _DEFAULT_REDRESSAL)
    # The enforced decision always follows the lawful decision. When the bank
    # denied and the lawful outcome differs, that denial never leaves the system.
    return GateOutcome(final_decision=lawful_decision,
                       gated=bool(unlawful_denial),
                       redressal_channel=redressal)
