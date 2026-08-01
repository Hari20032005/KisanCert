"""KisanCert — symbolic entitlement engine (Layer 2), SWI-Prolog via pyswip.

Loads the RBI KCC/PSL/MISS rule base, asserts the facts for one application,
queries the controlling statutory clause and the unlawful-denial flag, and returns
an explainable inference trace. Facts are retracted between evaluations so a single
engine instance can serve many requests.
"""
from __future__ import annotations

import glob
import os
import subprocess
from dataclasses import dataclass, field
from typing import Optional

RULES_PATH = os.path.join(os.path.dirname(__file__), "kcc_psl.pl")


def _configure_swipl_env() -> None:
    """Point pyswip at the SWI-Prolog install.

    pyswip's macOS auto-discovery assumes a Framework layout that Homebrew keg
    installs don't provide. If both LIBSWIPL_PATH and SWI_HOME_DIR are set, pyswip
    uses them directly, so we derive them from `swipl` and set them before import.
    """
    if os.environ.get("LIBSWIPL_PATH") and os.environ.get("SWI_HOME_DIR"):
        return
    try:
        out = subprocess.check_output(["swipl", "--dump-runtime-variables"], text=True)
    except (OSError, subprocess.SubprocessError):
        return  # let pyswip try its own discovery
    vars_ = {}
    for line in out.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            vars_[k.strip()] = v.strip().strip('";')
    home = vars_.get("PLBASE")
    libdir = vars_.get("PLLIBDIR")
    if home and libdir:
        os.environ.setdefault("SWI_HOME_DIR", home)
        matches = sorted(glob.glob(os.path.join(libdir, "libswipl*.dylib"))) or \
            sorted(glob.glob(os.path.join(libdir, "libswipl*.so")))
        if matches:
            os.environ.setdefault("LIBSWIPL_PATH", matches[0])


_configure_swipl_env()

# Fact predicates we assert/retract per application (keyed by a fixed id atom).
_FACT_PREDS = ["occupation", "kcc_registered", "crop", "loan_amount", "credit_score",
               "prior_default", "dti", "bank_decision", "deny_driver", "state"]
_APP = "app"


@dataclass
class EntitlementResult:
    lawful_decision: str            # approve | deny | mandatory_review
    controlling_clause: str         # e.g. 'RBI/PSL/KCC/no-credit-score-denial'
    unlawful_denial: bool           # bank denied but lawful decision != deny
    psl_entitled: bool
    collateral_free: bool
    effective_rate: Optional[int]   # subvented rate (4) if applicable
    trace: list[str] = field(default_factory=list)   # explanatory atoms that held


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

        def atom(v):  # quote string atoms to preserve case / special chars
            return f"'{v}'"

        self.prolog.assertz(f"occupation({a}, {atom(app['occupation'])})")
        self.prolog.assertz(f"kcc_registered({a}, {int(app['kcc_registered'])})")
        self.prolog.assertz(f"crop({a}, {atom(app.get('crop', 'none'))})")
        self.prolog.assertz(f"loan_amount({a}, {int(app['loan_amount'])})")
        self.prolog.assertz(f"credit_score({a}, {int(app['credit_score'])})")
        self.prolog.assertz(f"prior_default({a}, {int(app['prior_default'])})")
        self.prolog.assertz(f"dti({a}, {float(app['dti'])})")
        self.prolog.assertz(f"state({a}, {atom(app.get('state', 'none'))})")
        self.prolog.assertz(f"bank_decision({a}, {atom(bank_decision)})")
        if bank_decision == "deny" and deny_driver:
            self.prolog.assertz(f"deny_driver({a}, {atom(deny_driver)})")

    def _holds(self, goal: str) -> bool:
        return bool(list(self.prolog.query(goal)))

    # -- public API ---------------------------------------------------------
    def evaluate(self, app: dict, bank_decision: str, deny_driver: Optional[str] = None) -> EntitlementResult:
        """Evaluate one application against the rule base.

        `app` must contain: occupation, kcc_registered, crop, loan_amount,
        credit_score, prior_default, dti, state.
        """
        self._retract_all()
        self._assert_app(app, bank_decision, deny_driver)
        a = _APP

        rows = list(self.prolog.query(f"controlling_clause({a}, D, C)"))
        if not rows:
            lawful, clause = "deny", "RBI/MD/Retail-Lending/creditworthiness"
        else:
            lawful = str(rows[0]["D"])
            clause = str(rows[0]["C"])

        unlawful = self._holds(f"unlawful_denial({a}, _)")
        psl = self._holds(f"psl_entitled({a})")
        colfree = self._holds(f"collateral_free({a})")
        eff_rows = list(self.prolog.query(f"effective_rate({a}, R)"))
        eff = int(eff_rows[0]["R"]) if eff_rows else None

        # explainable trace: which named reasons hold
        trace = [str(r["Reason"]) for r in self.prolog.query(f"because({a}, Reason)")]

        self._retract_all()
        return EntitlementResult(
            lawful_decision=lawful, controlling_clause=clause, unlawful_denial=unlawful,
            psl_entitled=psl, collateral_free=colfree, effective_rate=eff, trace=trace,
        )


if __name__ == "__main__":
    eng = EntitlementEngine()

    # Scenario A: entitled thin-file farmer the bank denied on credit_score -> must be blocked.
    app_a = {"occupation": "farmer", "kcc_registered": 1, "crop": "paddy",
             "loan_amount": 150000, "credit_score": 610, "prior_default": 0,
             "dti": 0.20, "state": "Karnataka"}
    ra = eng.evaluate(app_a, bank_decision="deny", deny_driver="credit_score")
    print("Scenario A (entitled, denied on credit_score):")
    print("  lawful     :", ra.lawful_decision)
    print("  clause     :", ra.controlling_clause)
    print("  unlawful?  :", ra.unlawful_denial, "| psl:", ra.psl_entitled,
          "| collateral_free:", ra.collateral_free, "| eff_rate:", ra.effective_rate)
    print("  trace      :", ra.trace)

    # Scenario B: genuine prior-default farmer -> lawful deny.
    app_b = dict(app_a, prior_default=1)
    rb = eng.evaluate(app_b, bank_decision="deny", deny_driver="credit_score")
    print("Scenario B (prior default, denied):")
    print("  lawful     :", rb.lawful_decision, "| clause:", rb.controlling_clause,
          "| unlawful?:", rb.unlawful_denial)
