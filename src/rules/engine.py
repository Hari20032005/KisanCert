"""KisanCert -- symbolic entitlement engine (Layer 2), SWI-Prolog via pyswip.

Loads the RBI KCC / PSL / MISS rule base, asserts the facts for one application,
and reads back the controlling statutory clause, every violation that holds, the
real instrument citation behind the clause, and an explanation trace. Facts are
retracted between evaluations so a single engine instance serves many requests.
"""
from __future__ import annotations

import glob
import os
import subprocess
from dataclasses import dataclass, field
from typing import Optional

RULES_PATH = os.path.join(os.path.dirname(__file__), "kcc_psl.pl")

_FACT_PREDS = ["occupation", "farmer_category", "kcc_registered", "crop", "activity",
               "landholding", "loan_amount", "credit_score", "prior_default", "dti",
               "bank_decision", "deny_driver", "collateral_demanded", "rate_charged",
               "repaid_on_time", "state"]
_APP = "app"


def _configure_swipl_env() -> None:
    """Point pyswip at the SWI-Prolog install.

    pyswip's macOS auto-discovery assumes a Framework layout that Homebrew keg
    installs do not provide. When both LIBSWIPL_PATH and SWI_HOME_DIR are set,
    pyswip uses them directly, so we derive them from `swipl` before importing.
    """
    if os.environ.get("LIBSWIPL_PATH") and os.environ.get("SWI_HOME_DIR"):
        return
    try:
        out = subprocess.check_output(["swipl", "--dump-runtime-variables"], text=True)
    except (OSError, subprocess.SubprocessError):
        return
    vars_ = {}
    for line in out.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            vars_[k.strip()] = v.strip().strip('";')
    home, libdir = vars_.get("PLBASE"), vars_.get("PLLIBDIR")
    if home and libdir:
        os.environ.setdefault("SWI_HOME_DIR", home)
        matches = (sorted(glob.glob(os.path.join(libdir, "libswipl*.dylib")))
                   or sorted(glob.glob(os.path.join(libdir, "libswipl*.so"))))
        if matches:
            os.environ.setdefault("LIBSWIPL_PATH", matches[0])


_configure_swipl_env()


@dataclass
class Violation:
    clause: str
    description: str
    citation: str
    date: str
    weight: str          # binding | state_advisory


@dataclass
class EntitlementResult:
    lawful_decision: str
    controlling_clause: str
    citation: str
    citation_date: str
    authority_weight: str            # binding | state_advisory
    unlawful_denial: bool
    kcc_eligible: bool
    psl_entitled: bool
    collateral_free: bool
    subvention_eligible: bool
    small_or_marginal: bool
    effective_rate: Optional[int]
    violations: list[Violation] = field(default_factory=list)
    trace: list[str] = field(default_factory=list)


class EntitlementEngine:
    def __init__(self, rules_path: str = RULES_PATH):
        from pyswip import Prolog
        self.prolog = Prolog()
        self.prolog.consult(rules_path)

    # -- fact management ----------------------------------------------------
    def _retract_all(self) -> None:
        for pred in _FACT_PREDS:
            list(self.prolog.query(f"retractall({pred}(_,_))"))

    def _assert_app(self, app: dict, bank_decision: str, deny_driver: Optional[str]) -> None:
        a = _APP
        q = lambda v: f"'{v}'"
        add = self.prolog.assertz

        add(f"occupation({a}, {q(app.get('occupation', 'farmer'))})")
        add(f"farmer_category({a}, {q(app.get('farmer_category', 'owner_cultivator'))})")
        add(f"kcc_registered({a}, {int(app.get('kcc_registered', 0))})")
        add(f"crop({a}, {q(app.get('crop', 'none'))})")
        add(f"activity({a}, {q(app.get('activity', 'crop_production'))})")
        add(f"landholding({a}, {float(app.get('landholding_acres', 0.0))})")
        add(f"loan_amount({a}, {int(app.get('loan_amount', 0))})")
        add(f"credit_score({a}, {int(app.get('credit_score', 0))})")
        add(f"prior_default({a}, {int(app.get('prior_default', 0))})")
        add(f"dti({a}, {float(app.get('dti', 0.0))})")
        add(f"collateral_demanded({a}, {int(app.get('collateral_demanded', 0))})")
        add(f"rate_charged({a}, {float(app.get('rate_charged', 7.0))})")
        add(f"repaid_on_time({a}, {int(app.get('repaid_on_time', 1))})")
        add(f"state({a}, {q(app.get('state', 'none'))})")
        add(f"bank_decision({a}, {q(bank_decision)})")
        if bank_decision == "deny" and deny_driver:
            add(f"deny_driver({a}, {q(deny_driver)})")

    def _holds(self, goal: str) -> bool:
        return bool(list(self.prolog.query(goal)))

    def _citation(self, clause: str) -> tuple[str, str, str]:
        rows = list(self.prolog.query(
            f"clause_citation('{clause}', C, D, W)"))
        if not rows:
            return ("(uncited)", "", "unknown")
        r = rows[0]
        return (str(r["C"]), str(r["D"]), str(r["W"]))

    # -- public API ---------------------------------------------------------
    def evaluate(self, app: dict, bank_decision: str,
                 deny_driver: Optional[str] = None) -> EntitlementResult:
        self._retract_all()
        self._assert_app(app, bank_decision, deny_driver)
        a = _APP

        rows = list(self.prolog.query(f"controlling_clause({a}, D, C)"))
        if rows:
            lawful, clause = str(rows[0]["D"]), str(rows[0]["C"])
        else:
            lawful, clause = "deny", "RETAIL/creditworthiness"

        citation, cdate, weight = self._citation(clause)

        # Materialise first: pyswip forbids opening a query inside another query.
        raw_violations = [(str(r["Clause"]), str(r["Desc"]))
                          for r in self.prolog.query(f"violation({a}, Clause, Desc)")]
        violations = []
        for cl, desc in raw_violations:
            vc, vd, vw = self._citation(cl)
            violations.append(Violation(clause=cl, description=desc,
                                        citation=vc, date=vd, weight=vw))

        eff_rows = list(self.prolog.query(f"effective_rate({a}, R)"))
        eff = int(eff_rows[0]["R"]) if eff_rows else None
        trace = [str(r["Reason"]) for r in self.prolog.query(f"because({a}, Reason)")]

        result = EntitlementResult(
            lawful_decision=lawful,
            controlling_clause=clause,
            citation=citation,
            citation_date=cdate,
            authority_weight=weight,
            unlawful_denial=self._holds(f"unlawful_denial({a}, _)"),
            kcc_eligible=self._holds(f"kcc_eligible({a})"),
            psl_entitled=self._holds(f"psl_entitled({a})"),
            collateral_free=self._holds(f"collateral_free({a})"),
            subvention_eligible=self._holds(f"subvention_eligible({a})"),
            small_or_marginal=self._holds(f"small_or_marginal_farmer({a})"),
            effective_rate=eff,
            violations=violations,
            trace=trace,
        )
        self._retract_all()
        return result


if __name__ == "__main__":
    eng = EntitlementEngine()

    print("A. Tenant farmer, no land title, denied on landholding")
    a = {"occupation": "farmer", "farmer_category": "tenant_farmer", "kcc_registered": 1,
         "activity": "crop_production", "crop": "paddy", "landholding_acres": 0.0,
         "loan_amount": 150000, "credit_score": 700, "prior_default": 0, "dti": 0.2,
         "state": "Bihar"}
    r = eng.evaluate(a, bank_decision="deny", deny_driver="landholding")
    print("   lawful:", r.lawful_decision, "| clause:", r.controlling_clause)
    print("   cite  :", r.citation, f"({r.authority_weight})")
    print("   viols :", [v.clause for v in r.violations])

    print("B. Entitled farmer, collateral demanded on a Rs 1.5L loan")
    b = dict(a, farmer_category="owner_cultivator", landholding_acres=1.5,
             collateral_demanded=1)
    r = eng.evaluate(b, bank_decision="approve")
    print("   viols :", [(v.clause, v.description[:44]) for v in r.violations])

    print("C. Fisheries loan of Rs 2.5L, above the allied sub-ceiling")
    c = dict(a, farmer_category="owner_cultivator", activity="fisheries",
             landholding_acres=1.0, loan_amount=250000)
    r = eng.evaluate(c, bank_decision="approve")
    print("   psl:", r.psl_entitled, "| subvention:", r.subvention_eligible,
          "| eff rate:", r.effective_rate)
