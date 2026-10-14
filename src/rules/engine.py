"""KisanCert -- symbolic entitlement engine (Layer 2), SWI-Prolog via pyswip.

Loads the RBI KCC / PSL / MISS rule base, asserts the facts for one application
together with the date the decision was taken, and reads back the controlling
statutory clause, every violation that holds, the real instrument citation
behind the clause, and an explanation trace. Facts are retracted between
evaluations so a single engine instance serves many requests.

The decision date matters. A lending decision has to be judged against the law
in force when it was made, so the rule base selects the instrument version that
governed on that date and the engine reports which one it used.
"""
from __future__ import annotations

import glob
import os
import functools
import re
import subprocess
import threading
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

RULES_PATH = os.path.join(os.path.dirname(__file__), "kcc_psl.pl")

_FACT_PREDS = ["occupation", "farmer_category", "kcc_registered", "crop", "activity",
               "landholding", "loan_amount", "credit_score", "prior_default", "dti",
               "bank_decision", "deny_driver", "collateral_demanded", "rate_charged",
               "repaid_on_time", "state", "decision_date"]
_APP = "app"
_ISO_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")    # ASCII digits only

#: Rule families reported alongside the controlling clause, so a certificate can
#: show which version of each rule governed the decision.
FAMILIES = ["kcc_eligibility", "psl_farm_credit", "psl_smf",
            "collateral_free", "collateral_breach", "subvention", "rate_breach"]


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

#: One lock for every touch of the Prolog engine in this process.
#:
#: The API runs its sync endpoints in a thread pool over a single engine, and the
#: facts for one audit are asserted under the fixed name `app`. Two threads in
#: evaluate() at once therefore interleave assert and retract, and pyswip keeps its
#: "a query is open" flag on the class, so a second open query raises
#: NestedQueryError. Measured with no lock (Linux x86-64, SWI-Prolog 9.0.4,
#: pyswip 0.3.3): two threads, 299 of 300 audits raised; four or more never
#: returned. A review run on macOS arm64 saw the same race return wrong controlling
#: clauses in 25-40% of calls. The lock is re-entrant because evaluate() calls
#: citation_for() and governing_clauses(). It is module-level, not per-engine,
#: because SWI-Prolog's database is process-wide: a fact asserted through one
#: EntitlementEngine is visible to every other one. Regression test:
#: tests/test_engine_concurrency.py.
_PROLOG_LOCK = threading.RLock()


def _serialised(fn):
    """Run a method that touches self.prolog while holding _PROLOG_LOCK."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        with _PROLOG_LOCK:
            return fn(*args, **kwargs)
    return wrapper


class InvalidFactValue(ValueError):
    """A value that cannot be passed to the rule base (text that is not valid Unicode).

    Raised before anything reaches Prolog, so it is the caller's error and the engine is untouched.
    """


class InvalidDecisionDate(ValueError):
    """The decision date is not an ISO calendar date.

    Every temporal comparison in the rule base is a lexical comparison between
    date strings, which is correct for ISO 8601 and silently wrong for anything
    else. A date of "01/09/2026" -- the ordinary Indian format -- sorts before
    every registered instrument, so no instrument is in force, no protection
    attaches, and a tenant farmer refused on the absence of land title is left
    refused. A date of "garbage" sorts after every instrument and is judged
    under the 2027 Directions.

    Neither produced an error. Both produced a confident, wrong answer on a
    certificate that recorded the malformed string as the law it applied. The
    date is therefore validated here, at the one boundary every derivation
    passes through, rather than trusted.
    """


class EntitlementDerivationError(RuntimeError):
    """The rule base produced no controlling clause for a set of facts.

    This is a defect in the rule base, not a valid outcome. It is raised rather
    than defaulted so that a gap can never reach a certificate disguised as a
    legal conclusion.
    """


@dataclass
class Citation:
    """An instrument reference resolved from a clause identifier."""
    clause: str
    citation: str
    date: str                    # date the instrument was issued
    weight: str                  # binding | state_advisory | lender_policy
    source_status: str           # verified | date_approximate

    def to_dict(self) -> dict:
        return {"clause": self.clause, "citation": self.citation, "date": self.date,
                "weight": self.weight, "source_status": self.source_status}


@dataclass
class Violation:
    clause: str
    description: str
    citation: str
    date: str
    weight: str
    source_status: str


@dataclass
class EntitlementResult:
    lawful_decision: str
    controlling_clause: str
    citation: str
    citation_date: str
    authority_weight: str            # binding | state_advisory | lender_policy
    source_status: str
    unlawful_denial: bool
    kcc_eligible: bool
    kcc_scheme_loan: bool
    psl_entitled: bool
    collateral_free: bool
    subvention_eligible: bool
    small_or_marginal: bool
    marginal_farmer: bool
    small_farmer: bool
    effective_rate: Optional[int]
    law_as_at: str                   # the decision date the rules were applied at
    governing_clauses: dict = field(default_factory=dict)   # family -> clause id
    violations: list[Violation] = field(default_factory=list)
    trace: list[str] = field(default_factory=list)


class EntitlementEngine:
    def __init__(self, rules_path: str = RULES_PATH):
        from pyswip import Prolog
        with _PROLOG_LOCK:
            self.prolog = Prolog()
            self.prolog.consult(rules_path)
            # Without this, the first Prolog error in the process (a syntax error from a
            # hostile value, say) leaves SWI-Prolog in its interactive debugger: the next
            # call prints "Call: (1) ... ?" and reads the keyboard. Under a terminal the
            # whole server then waits forever, holding the engine lock; with stdin closed
            # the process exits with status 4. One request from anyone could do either.
            # With the flag off an error is only an error: pyswip raises PrologError, the
            # request fails, and the next request is served normally.
            list(self.prolog.query("set_prolog_flag(debug_on_error, false)"))

    # -- fact management ----------------------------------------------------
    def _retract_all(self) -> None:
        for pred in _FACT_PREDS:
            list(self.prolog.query(f"retractall({pred}(_,_))"))

    @staticmethod
    def _atom(value) -> str:
        """Quote a Python value as a Prolog atom, escaping it properly.

        Facts are asserted by building term text, so any value that reaches
        this function is about to be parsed as Prolog. A bare f"'{v}'" broke on
        the first apostrophe: a state recorded as "Jammu's" produced an
        unterminated quoted atom, which the reader could not recover from, and
        the caller saw a PrologError where it should have seen a result. No
        injection attempt was ever able to forge an outcome or leave a fact
        behind -- the reader rejected them all -- but a legal-record system
        should not be breakable by an apostrophe in a place name.

        Backslash is escaped first, then the quote, so an input ending in a
        backslash cannot escape the closing quote.

        Control characters are written as hexadecimal escapes (``\\x0\\``), which keeps
        the value intact and keeps the query text printable. A raw NUL does not
        survive the trip: the query travels as a C string, the NUL ends it, and the
        quoted atom is left unterminated -- a syntax error that, before
        debug_on_error was turned off, hung or killed the server. Text that is not
        valid Unicode (an unpaired surrogate) cannot be encoded at all and is
        refused as InvalidFactValue rather than sent.
        """
        text = str(value)
        try:
            text.encode("utf-8")
        except UnicodeEncodeError:
            raise InvalidFactValue(
                "a value contains a character that is not valid text (an unpaired "
                "surrogate), so it cannot be passed to the rule base") from None
        out = []
        for ch in text:
            o = ord(ch)
            if ch == "\\":
                out.append("\\\\")
            elif ch == "'":
                out.append("\\'")
            elif o < 0x20 or 0x7F <= o <= 0x9F:
                out.append(f"\\x{o:X}\\")
            else:
                out.append(ch)
        return "'" + "".join(out) + "'"

    def _assert_app(self, app: dict, bank_decision: str, deny_driver: Optional[str],
                    decision_date: str) -> None:
        a = _APP
        q = self._atom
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
        add(f"decision_date({a}, {q(decision_date)})")
        add(f"bank_decision({a}, {q(bank_decision)})")
        if bank_decision == "deny" and deny_driver:
            add(f"deny_driver({a}, {q(deny_driver)})")

    def _holds(self, goal: str) -> bool:
        return bool(list(self.prolog.query(goal)))

    # -- registry -----------------------------------------------------------
    # Every caller-supplied value below goes through _atom before it reaches a
    # query. Queries are built as text just as facts are, so the same rule
    # applies: a date or a clause id arriving from an HTTP parameter must be a
    # literal atom, never fragments of a goal. Before this, a decision date of
    # "2026-09-01'), pwned(z), foo('..." turned active_clause/3 into a
    # conjunction calling active_clause/2, which is a query-injection vector
    # even though no attempt succeeded in forging an outcome.
    @_serialised
    def citation_for(self, clause: str) -> Citation:
        """Resolve a clause identifier to its instrument."""
        rows = list(self.prolog.query(
            f"clause_citation({self._atom(clause)}, C, D, W, S)"))
        if not rows:
            return Citation(clause, "(uncited)", "", "unknown", "unknown")
        r = rows[0]
        return Citation(clause, str(r["C"]), str(r["D"]), str(r["W"]), str(r["S"]))

    @_serialised
    def governing_clauses(self, on_date: str) -> dict:
        """The clause of each rule family that governed on the given date."""
        on_date = self._validated_date(on_date)
        out = {}
        for fam in FAMILIES:
            rows = list(self.prolog.query(
                f"active_clause({fam}, {self._atom(on_date)}, C)"))
            if rows:
                out[fam] = str(rows[0]["C"])
        return out

    @_serialised
    def instruments_in_force(self, on_date: str) -> list[dict]:
        """Every registered instrument, with whether it was in force on a date."""
        on_date = self._validated_date(on_date)
        rows = list(self.prolog.query(
            "instrument(T, C, I, From, Until, W, S)"))
        out = []
        for r in rows:
            tag = str(r["T"])
            out.append({
                "tag": tag,
                "citation": str(r["C"]),
                "issued": str(r["I"]),
                "effective_from": str(r["From"]),
                "effective_until": str(r["Until"]),
                "weight": str(r["W"]),
                "source_status": str(r["S"]),
                "in_force": self._holds(
                    f"in_force({self._atom(tag)}, {self._atom(on_date)})"),
            })
        return sorted(out, key=lambda d: d["effective_from"])

    # -- public API ---------------------------------------------------------
    @staticmethod
    def _validated_date(decision_date: Optional[str]) -> str:
        """An ISO date, or today. Anything else is refused, not interpreted."""
        if not decision_date:
            return date.today().isoformat()
        text = str(decision_date).strip()
        # date.fromisoformat() is not a format check: from Python 3.11 it also reads
        # "20260901" and "2026-W36-2". Those are valid ISO 8601, but the registry is
        # compared lexically and only YYYY-MM-DD sorts correctly, so require exactly
        # that shape first, then let fromisoformat reject impossible calendar dates.
        try:
            if not _ISO_DATE.fullmatch(text):
                raise ValueError(text)
            parsed = date.fromisoformat(text)
        except ValueError:
            raise InvalidDecisionDate(
                f"decision_date must be an ISO calendar date (YYYY-MM-DD); got "
                f"{decision_date!r}. Dates are compared lexically against the "
                f"instrument registry, so a non-ISO date would silently select "
                f"the wrong law rather than fail.") from None
        return parsed.isoformat()

    @_serialised
    def evaluate(self, app: dict, bank_decision: str,
                 deny_driver: Optional[str] = None,
                 decision_date: Optional[str] = None) -> EntitlementResult:
        """Derive the entitlement for one application as the law stood on its decision date."""
        try:
            return self._evaluate(app, bank_decision, deny_driver, decision_date)
        finally:
            # Whatever happened above, no fact of this request may outlive it. The facts
            # share one fixed name, so a request that failed half-way through asserting
            # them would otherwise leave some behind for the next request to read.
            try:
                self._retract_all()
            except Exception:       # noqa: BLE001 - must not mask the original error
                pass

    def _evaluate(self, app: dict, bank_decision: str,
                  deny_driver: Optional[str] = None,
                  decision_date: Optional[str] = None) -> EntitlementResult:
        on_date = self._validated_date(decision_date)

        self._retract_all()
        self._assert_app(app, bank_decision, deny_driver, on_date)
        a = _APP

        rows = list(self.prolog.query(f"controlling_clause({a}, D, C)"))
        if rows:
            lawful, clause = str(rows[0]["D"]), str(rows[0]["C"])
        else:
            # controlling_clause/3 is total over the fact space the engine
            # asserts, so reaching this branch means the rule base has a gap.
            # The earlier code substituted ("deny", "RETAIL/creditworthiness")
            # here, which put the lender's own credit policy on the certificate
            # of a farmer the same certificate recorded as entitled, and
            # reported a lawful "deny" where the lender had approved. Say the
            # derivation produced nothing instead of inventing a basis for it.
            raise EntitlementDerivationError(
                f"controlling_clause/3 produced no solution for decision date "
                f"{on_date!r}. Facts: bank_decision={bank_decision!r}, "
                f"deny_driver={deny_driver!r}, "
                f"category={app.get('farmer_category')!r}, "
                f"activity={app.get('activity')!r}.")

        cite = self.citation_for(clause)

        # Materialise first: pyswip forbids opening a query inside another query.
        raw_violations = [(str(r["Clause"]), str(r["Desc"]))
                          for r in self.prolog.query(f"violation({a}, Clause, Desc)")]
        violations = []
        for cl, desc in raw_violations:
            c = self.citation_for(cl)
            violations.append(Violation(clause=cl, description=desc, citation=c.citation,
                                        date=c.date, weight=c.weight,
                                        source_status=c.source_status))

        eff_rows = list(self.prolog.query(f"effective_rate({a}, R)"))
        eff = int(eff_rows[0]["R"]) if eff_rows else None
        trace = [str(r["Reason"]) for r in self.prolog.query(f"because({a}, Reason)")]
        governing = self.governing_clauses(on_date)

        result = EntitlementResult(
            lawful_decision=lawful,
            controlling_clause=clause,
            citation=cite.citation,
            citation_date=cite.date,
            authority_weight=cite.weight,
            source_status=cite.source_status,
            unlawful_denial=self._holds(f"unlawful_denial({a}, _)"),
            kcc_eligible=self._holds(f"kcc_eligible({a})"),
            kcc_scheme_loan=self._holds(f"kcc_scheme_loan({a})"),
            psl_entitled=self._holds(f"psl_entitled({a})"),
            collateral_free=self._holds(f"collateral_free({a})"),
            subvention_eligible=self._holds(f"subvention_eligible({a})"),
            small_or_marginal=self._holds(f"small_or_marginal_farmer({a})"),
            marginal_farmer=self._holds(f"marginal_farmer({a})"),
            small_farmer=self._holds(f"small_farmer({a})"),
            effective_rate=eff,
            law_as_at=on_date,
            governing_clauses=governing,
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

    print("D. The same collateral demand, judged on two different dates")
    d = {"occupation": "farmer", "farmer_category": "owner_cultivator",
         "kcc_registered": 1, "activity": "crop_production", "crop": "wheat",
         "landholding_acres": 2.0, "loan_amount": 180000, "credit_score": 700,
         "prior_default": 0, "dti": 0.2, "collateral_demanded": 1, "state": "Punjab"}
    for when in ("2024-06-01", "2026-09-01"):
        r = eng.evaluate(d, bank_decision="approve", decision_date=when)
        print(f"   {when}: collateral_free={r.collateral_free} "
              f"viols={[v.clause for v in r.violations]}")

    print("E. Eligibility clause in force before and after the 2026 Directions")
    for when in ("2026-09-01", "2027-06-01"):
        print(f"   {when}: {eng.governing_clauses(when)['kcc_eligibility']}")
