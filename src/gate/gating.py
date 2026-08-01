"""KisanCert — constraint-gating logic (Layer 3).

Given the bank's (neural) decision and the symbolic entitlement result, decide the
*enforced* final decision. The key rule: an unlawful denial of an entitled farmer is
BLOCKED before issuance and escalated to mandatory human review — the system does not
merely explain the denial, it prevents it.
"""
from __future__ import annotations

from dataclasses import dataclass

# Statutory redressal channel per clause family.
_REDRESSAL = {
    "RBI/PSL/KCC/no-credit-score-denial": "RBI Banking Ombudsman (cms.rbi.org.in) + NABARD grievance cell",
    "RBI/PSL/KCC/entitlement": "RBI Banking Ombudsman (cms.rbi.org.in) + NABARD grievance cell",
    "RBI/MD/Priority-Sector/repayment-capacity": "RBI CMS Portal (cms.rbi.org.in)",
    "RBI/MD/Retail-Lending/creditworthiness": "RBI CMS Portal (cms.rbi.org.in)",
}


@dataclass
class GateOutcome:
    final_decision: str      # enforced outcome: approve | deny | mandatory_review
    gated: bool              # True if the gate blocked an unlawful bank denial
    redressal_channel: str


def apply_gate(bank_decision: str, lawful_decision: str, unlawful_denial: bool,
               controlling_clause: str) -> GateOutcome:
    redressal = _REDRESSAL.get(controlling_clause, "RBI CMS Portal (cms.rbi.org.in)")

    # Hard gate: the bank denied, but the lawful decision is not 'deny'.
    if unlawful_denial:
        # Enforce the lawful outcome (review/approve) instead of the unlawful denial.
        return GateOutcome(final_decision=lawful_decision, gated=True, redressal_channel=redressal)

    # Otherwise the enforced decision follows the lawful decision.
    return GateOutcome(final_decision=lawful_decision, gated=False, redressal_channel=redressal)
