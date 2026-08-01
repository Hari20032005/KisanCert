"""KisanCert — end-to-end audit orchestrator.

Ties together the neural risk model (L1), the symbolic entitlement engine (L2), and
the constraint gate (L3) into a single `audit()` call that returns everything the
certificate layer (L4) needs.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Optional

from src.model.train import RiskModel
from src.rules.engine import EntitlementEngine
from src.gate.gating import apply_gate


def compute_dti(app: dict) -> float:
    """Debt-to-income, consistent with the dataset generator."""
    income = max(int(app.get("annual_income", 1)), 1)
    return round((int(app.get("existing_emi", 0)) * 12 + int(app.get("loan_amount", 0)) * 0.10) / income, 3)


def clause_detail(app: dict, clause: str) -> dict:
    """Clause-specific predicate + observed/threshold/margin for the certificate."""
    dti = compute_dti(app)
    if clause == "RBI/MD/Priority-Sector/repayment-capacity":
        if int(app.get("prior_default", 0)) == 1:
            return {"predicate": "prior_default == 1", "observed": 1, "threshold": 0, "margin": 1}
        return {"predicate": "dti > 0.60", "observed": dti, "threshold": 0.60, "margin": round(dti - 0.60, 3)}
    if clause == "RBI/PSL/KCC/no-credit-score-denial":
        cs = int(app.get("credit_score", 0))
        return {"predicate": "psl_entitled AND deny_driver == credit_score",
                "observed": cs, "threshold": 650, "margin": 650 - cs}
    if clause == "RBI/PSL/KCC/entitlement":
        return {"predicate": "psl_entitled AND loan_amount <= 500000",
                "observed": int(app.get("loan_amount", 0)), "threshold": 500000,
                "margin": 500000 - int(app.get("loan_amount", 0))}
    # creditworthiness
    cs = int(app.get("credit_score", 0))
    return {"predicate": "credit_score < 600", "observed": cs, "threshold": 600, "margin": 600 - cs}


@dataclass
class AuditResult:
    app_id: str
    # neural (L1)
    p_default: float
    bank_decision: str
    model_top_driver: str
    # symbolic (L2)
    psl_entitled: bool
    collateral_free: bool
    effective_rate: Optional[int]
    lawful_decision: str
    controlling_clause: str
    unlawful_denial: bool
    trace: list[str]
    # gate (L3)
    final_decision: str
    gated: bool
    redressal_channel: str
    # clause detail (for the certificate)
    predicate: str
    observed: object
    threshold: object
    margin: object

    def to_dict(self) -> dict:
        return asdict(self)


class KisanCert:
    def __init__(self):
        self.model = RiskModel()
        self.engine = EntitlementEngine()

    def audit(self, app: dict, app_id: str = "app") -> AuditResult:
        # L1 — neural risk decision + top driver
        pred = self.model.predict(app)
        bank_decision = pred["decision"]
        top_driver = pred["top_driver"]

        # L2 — symbolic entitlement evaluation (needs derived dti)
        eng_app = dict(app, dti=compute_dti(app))
        ent = self.engine.evaluate(
            eng_app, bank_decision=bank_decision,
            deny_driver=top_driver if bank_decision == "deny" else None,
        )

        # L3 — gate
        gate = apply_gate(bank_decision, ent.lawful_decision, ent.unlawful_denial,
                          ent.controlling_clause)

        detail = clause_detail(app, ent.controlling_clause)
        return AuditResult(
            app_id=app_id,
            p_default=pred["p_default"], bank_decision=bank_decision, model_top_driver=top_driver,
            psl_entitled=ent.psl_entitled, collateral_free=ent.collateral_free,
            effective_rate=ent.effective_rate, lawful_decision=ent.lawful_decision,
            controlling_clause=ent.controlling_clause, unlawful_denial=ent.unlawful_denial,
            trace=ent.trace, final_decision=gate.final_decision, gated=gate.gated,
            redressal_channel=gate.redressal_channel,
            predicate=detail["predicate"], observed=detail["observed"],
            threshold=detail["threshold"], margin=detail["margin"],
        )


if __name__ == "__main__":
    import json
    kc = KisanCert()
    demo = {"occupation": "farmer", "kcc_registered": 1, "landholding_acres": 2.0,
            "crop": "paddy", "state": "Karnataka", "annual_income": 180000,
            "existing_emi": 1500, "loan_amount": 150000, "credit_score": 590, "prior_default": 0}
    res = kc.audit(demo, app_id="KCC-DEMO-1")
    print(json.dumps(res.to_dict(), indent=2, default=str))
