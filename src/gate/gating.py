"""KisanCert -- constraint gate (Layer 3).

Given the lender's decision and the symbolic entitlement result, decide the
enforced outcome. An unlawful denial of an entitled farmer is blocked before
issuance and escalated to mandatory human review: the system prevents the
denial rather than explaining it afterwards.

The gate is deliberately one-directional. It can stop a refusal; it can never
create one. An earlier version set the enforced outcome to the lawful outcome
unconditionally, which meant that where a lender had approved a loan and a
prudential ground happened to hold, the auditor converted that approval into a
refusal. That is wrong twice over: a lender may lend to whomever it chooses,
and a prudential ground permits a refusal without ever requiring one. A
compliance auditor that can worsen an applicant's outcome is not a compliance
auditor.
"""
from __future__ import annotations

from dataclasses import dataclass

#: The Reserve Bank - Integrated Ombudsman Scheme, 2026 replaced the 2021 scheme on
#: 1 July 2026. The channel is named, never promised: the Ombudsman does not
#: overturn a refusal on request, and clause 10(2)(a) of the scheme excludes
#: complaints about a bank's commercial judgment.
_OMBUDSMAN = ("RBI Ombudsman under the Reserve Bank - Integrated Ombudsman Scheme, "
              "2026 (cms.rbi.org.in)")

_REDRESSAL = {
    "KA-ADV/no-credit-score-denial":
        f"{_OMBUDSMAN}; State Level Bankers Committee, Karnataka",
    "MH-ADV/no-credit-score-denial":
        f"{_OMBUDSMAN}; State Level Bankers Committee, Maharashtra",
    "KCC-MC/4":
        f"{_OMBUDSMAN}; District Level Consultative Committee",
    "KCC-MC/12.2":
        f"{_OMBUDSMAN}; District Level Consultative Committee",
    "KCC-D26/eligibility":
        f"{_OMBUDSMAN}; District Level Consultative Committee",
    "COLL-10/collateral-demand":
        f"{_OMBUDSMAN}; NABARD grievance cell",
    "COLL-10/collateral-free-limit":
        f"{_OMBUDSMAN}; NABARD grievance cell",
    "COLL-19/collateral-demand":
        f"{_OMBUDSMAN}; NABARD grievance cell",
    "COLL-19/collateral-free-limit":
        f"{_OMBUDSMAN}; NABARD grievance cell",
    "COLL-24/collateral-free-limit":
        f"{_OMBUDSMAN}; NABARD grievance cell",
    "COLL-24/collateral-demand":
        f"{_OMBUDSMAN}; NABARD grievance cell",
    "MISS-2425/rate-overcharge":
        f"{_OMBUDSMAN}; lending bank nodal officer",
    "MISS-2526/rate-overcharge":
        f"{_OMBUDSMAN}; lending bank nodal officer",
    "MISS-2425/subvention-rate":
        f"{_OMBUDSMAN}; lending bank nodal officer",
    "MISS-2526/subvention-rate":
        f"{_OMBUDSMAN}; lending bank nodal officer",
    "PSL-25/9.1(A)(v)": _OMBUDSMAN,
    "PSL-25/9.4": _OMBUDSMAN,
    "PSL-20/farm-credit": _OMBUDSMAN,
    "PSL-20/smf": _OMBUDSMAN,
    "PSL-16/farm-credit": _OMBUDSMAN,
    "PSL-16/smf": _OMBUDSMAN,
    # No provision governed the decision, so there is no provision-specific
    # forum. The RBI Ombudsman remains open to the applicant regardless.
    "REGISTRY/no-instrument-in-force": _OMBUDSMAN,
    "PRUDENTIAL/repayment-capacity": _OMBUDSMAN,
    "RETAIL/creditworthiness": _OMBUDSMAN,
}


@dataclass
class GateOutcome:
    final_decision: str      # approve | deny | mandatory_review
    gated: bool              # True when an unlawful denial was blocked
    redressal_channel: str
    rationale: str


def apply_gate(bank_decision: str, lawful_decision: str, unlawful_denial: bool,
               controlling_clause: str) -> GateOutcome:
    """Enforce the lawful outcome where, and only where, a refusal is unlawful."""
    redressal = _REDRESSAL.get(controlling_clause, _OMBUDSMAN)

    if bank_decision == "deny" and unlawful_denial:
        # The refusal rests on a ground the rules disallow. It never leaves the
        # system; the case goes to a human instead.
        return GateOutcome(
            final_decision=lawful_decision,
            gated=True,
            redressal_channel=redressal,
            rationale=(f"Refusal blocked: the ground given is impermissible under "
                       f"{controlling_clause}. Escalated to mandatory human review."),
        )

    # Every other case stands as the lender decided it. Breaches that hold
    # alongside the decision are still recorded on the certificate.
    return GateOutcome(
        final_decision=bank_decision,
        gated=False,
        redressal_channel=redressal,
        rationale=(f"Lender decision upheld; controlling provision "
                   f"{controlling_clause}."),
    )
