"""KisanCert -- end-to-end audit orchestrator.

Combines the neural risk model (L1), the symbolic entitlement engine (L2) and
the constraint gate (L3) into one audit() call returning everything the
certificate layer needs, including the real instrument citation behind the
controlling clause.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Optional

from src.model.train import RiskModel
from src.rules.engine import EntitlementEngine
from src.gate.gating import apply_gate

COLLATERAL_FREE_CEILING = 200_000
MISS_CEILING = 300_000
MISS_ALLIED_CEILING = 200_000
MISS_RATE = 7


def compute_dti(app: dict) -> float:
    income = max(int(app.get("annual_income", 1)), 1)
    return round((int(app.get("existing_emi", 0)) * 12
                  + int(app.get("loan_amount", 0)) * 0.10) / income, 3)


def clause_detail(app: dict, clause: str) -> dict:
    """Clause-specific predicate, observed value, threshold and margin."""
    dti = compute_dti(app)
    loan = int(app.get("loan_amount", 0))
    score = int(app.get("credit_score", 0))

    if clause == "PSL-25/repayment-capacity":
        if int(app.get("prior_default", 0)) == 1:
            return {"predicate": "prior_default = 1", "observed": 1,
                    "threshold": 0, "margin": 1}
        return {"predicate": "debt_to_income > 0.60", "observed": dti,
                "threshold": 0.60, "margin": round(dti - 0.60, 3)}

    if clause == "COLL-24/collateral-demand":
        return {"predicate": "collateral demanded while loan_amount <= 200000",
                "observed": loan, "threshold": COLLATERAL_FREE_CEILING,
                "margin": COLLATERAL_FREE_CEILING - loan}

    if clause == "KA-ADV/no-credit-score-denial":
        return {"predicate": "entitled farmer denied on credit_score",
                "observed": score, "threshold": 650, "margin": 650 - score}

    if clause == "KCC-MC/eligibility/3.1":
        return {"predicate": "landless eligible category denied on landholding",
                "observed": float(app.get("landholding_acres", 0.0)),
                "threshold": 0.0, "margin": 0.0}

    if clause == "MISS-25/rate-overcharge":
        rate = float(app.get("rate_charged", MISS_RATE))
        return {"predicate": "rate_charged > 7% concessional rate",
                "observed": rate, "threshold": MISS_RATE,
                "margin": round(rate - MISS_RATE, 2)}

    if clause == "PSL-25/agriculture/entitlement":
        return {"predicate": "priority sector entitlement, loan within MISS ceiling",
                "observed": loan, "threshold": MISS_CEILING,
                "margin": MISS_CEILING - loan}

    return {"predicate": "credit_score < 600", "observed": score,
            "threshold": 600, "margin": 600 - score}


@dataclass
class AuditResult:
    app_id: str
    # L1 neural
    p_default: float
    bank_decision: str
    model_top_driver: str
    # L2 symbolic
    kcc_eligible: bool
    psl_entitled: bool
    collateral_free: bool
    subvention_eligible: bool
    small_or_marginal: bool
    effective_rate: Optional[int]
    lawful_decision: str
    controlling_clause: str
    citation: str
    citation_date: str
    authority_weight: str
    unlawful_denial: bool
    violations: list = field(default_factory=list)
    trace: list = field(default_factory=list)
    # L3 gate
    final_decision: str = ""
    gated: bool = False
    redressal_channel: str = ""
    # clause detail
    predicate: str = ""
    observed: object = None
    threshold: object = None
    margin: object = None

    def to_dict(self) -> dict:
        return asdict(self)


class KisanCert:
    def __init__(self):
        self.model = RiskModel()
        self.engine = EntitlementEngine()

    def audit(self, app: dict, app_id: str = "app") -> AuditResult:
        pred = self.model.predict(app)
        bank_decision = pred["decision"]
        top_driver = pred["top_driver"]

        eng_app = dict(app, dti=compute_dti(app))
        ent = self.engine.evaluate(
            eng_app, bank_decision=bank_decision,
            deny_driver=top_driver if bank_decision == "deny" else None)

        gate = apply_gate(bank_decision, ent.lawful_decision,
                          ent.unlawful_denial, ent.controlling_clause)
        detail = clause_detail(app, ent.controlling_clause)

        return AuditResult(
            app_id=app_id,
            p_default=pred["p_default"], bank_decision=bank_decision,
            model_top_driver=top_driver,
            kcc_eligible=ent.kcc_eligible, psl_entitled=ent.psl_entitled,
            collateral_free=ent.collateral_free,
            subvention_eligible=ent.subvention_eligible,
            small_or_marginal=ent.small_or_marginal,
            effective_rate=ent.effective_rate,
            lawful_decision=ent.lawful_decision,
            controlling_clause=ent.controlling_clause,
            citation=ent.citation, citation_date=ent.citation_date,
            authority_weight=ent.authority_weight,
            unlawful_denial=ent.unlawful_denial,
            violations=[{"clause": v.clause, "description": v.description,
                         "citation": v.citation, "weight": v.weight}
                        for v in ent.violations],
            trace=ent.trace,
            final_decision=gate.final_decision, gated=gate.gated,
            redressal_channel=gate.redressal_channel,
            predicate=detail["predicate"], observed=detail["observed"],
            threshold=detail["threshold"], margin=detail["margin"],
        )


if __name__ == "__main__":
    import json
    kc = KisanCert()
    demo = {"occupation": "farmer", "farmer_category": "tenant_farmer",
            "kcc_registered": 1, "activity": "crop_production", "crop": "paddy",
            "landholding_acres": 0.0, "state": "Bihar", "annual_income": 150000,
            "existing_emi": 1000, "loan_amount": 120000, "credit_score": 340,
            "prior_default": 0, "collateral_demanded": 1, "rate_charged": 9.0,
            "repaid_on_time": 1}
    print(json.dumps(kc.audit(demo, app_id="KCC-DEMO").to_dict(), indent=2, default=str))
