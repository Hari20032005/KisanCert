"""Property-based tests (Hypothesis) over the engine and the gate.

The corpus counts in the README (665/665 approvals untouched, 56/56 unlawful refusals
stopped) are regression counts over generated applications. These properties state the
same claims over the whole input space instead, including awkward values (an apostrophe
in a state name, a loan of Rs 1.2 crore, a decision date in 2012 or 2031):

  * the gate never worsens an applicant: no code path turns an approval into a refusal,
    and any change it makes is a blocked refusal;
  * unlawful_denial implies the bank denied;
  * controlling_clause/3 has exactly one solution for any facts (total and deterministic);
  * moving the decision date inside one validity window of the registry changes nothing;
  * a field the rules do not read does not matter;
  * raising the debt-to-income ratio can never remove a prudential denial.

They are randomised, not proofs, and the favourability order approve > mandatory_review
> deny is a modelling choice. Runs are derandomised so a red build is reproducible; set
HYPOTHESIS_PROFILE=explore to search with fresh random examples.
"""
import dataclasses
import os
from datetime import date, timedelta

import pytest

hypothesis = pytest.importorskip("hypothesis")
from hypothesis import HealthCheck, given, note, settings, strategies as st  # noqa: E402

from src.gate.gating import GateOutcome, apply_gate  # noqa: E402
from src.rules import engine as engine_module  # noqa: E402
from src.rules.engine import EntitlementEngine  # noqa: E402

settings.register_profile("ci", max_examples=300, derandomize=True, deadline=None, database=None,
                          suppress_health_check=[HealthCheck.too_slow, HealthCheck.differing_executors])
settings.register_profile("explore", max_examples=2000, deadline=None, database=None,
                          suppress_health_check=[HealthCheck.too_slow, HealthCheck.differing_executors])
settings.load_profile(os.environ.get("HYPOTHESIS_PROFILE", "ci"))

ENGINE = EntitlementEngine()              # one shared Prolog instance, as in the API
RANK = {"deny": 0, "mandatory_review": 1, "approve": 2}      # applicant-favourability order

CATEGORIES = ["owner_cultivator", "tenant_farmer", "oral_lessee", "share_cropper",
              "shg_member", "jlg_member", "other"]
ACTIVITIES = ["crop_production", "animal_husbandry", "fisheries", "allied", "non_farm"]
GROUNDS = ["credit_score", "landholding", "annual_income", "existing_emi", "prior_default",
           "loan_amount", "kcc_registered", "no_land_title", "gibberish"]
STATES = ["Karnataka", "Maharashtra", "Bihar", "Punjab", "Jammu's"]          # apostrophe on purpose

applications = st.fixed_dictionaries({
    "occupation": st.sampled_from(["farmer", "farmer", "farmer", "salaried", "trader"]),
    "farmer_category": st.sampled_from(CATEGORIES),
    "kcc_registered": st.integers(0, 1),
    "crop": st.sampled_from(["paddy", "wheat", "none"]),
    "activity": st.sampled_from(ACTIVITIES),
    "landholding_acres": st.floats(0, 60, allow_nan=False, allow_infinity=False),
    "loan_amount": st.integers(0, 12_000_000),
    "credit_score": st.integers(300, 900),
    "prior_default": st.integers(0, 1),
    "dti": st.floats(0, 3, allow_nan=False, allow_infinity=False),
    "collateral_demanded": st.integers(0, 1),
    "rate_charged": st.floats(0, 30, allow_nan=False, allow_infinity=False),
    "repaid_on_time": st.integers(0, 1),
    "state": st.sampled_from(STATES),
})
banks = st.sampled_from(["approve", "deny"])
grounds = st.sampled_from(GROUNDS)
decision_dates = st.dates(min_value=date(2012, 1, 1), max_value=date(2031, 12, 31))


def run(app, bank, ground, on, gate=apply_gate):
    r = ENGINE.evaluate(app, bank, ground if bank == "deny" else None, decision_date=on.isoformat())
    return r, gate(bank, r.lawful_decision, r.unlawful_denial, r.controlling_clause)


# ---- the one-directional gate -------------------------------------------------------
def gate_never_worsens(app, bank, ground, on, gate=apply_gate):
    r, g = run(app, bank, ground, on, gate)
    note(f"lawful={r.lawful_decision} clause={r.controlling_clause} unlawful={r.unlawful_denial}")
    assert RANK[g.final_decision] >= RANK[bank]                       # the headline property
    assert (not r.unlawful_denial) or bank == "deny"                  # only a refusal can be unlawful
    if bank == "approve":                                             # approvals pass through untouched
        assert g.final_decision == "approve" and not g.gated
    if g.final_decision != bank:                                      # any change is a blocked refusal
        assert bank == "deny" and r.unlawful_denial and g.gated


@given(app=applications, bank=banks, ground=grounds, on=decision_dates)
def test_the_gate_never_worsens_an_applicant(app, bank, ground, on):
    gate_never_worsens(app, bank, ground, on)


def _the_original_bug(bank_decision, lawful_decision, unlawful_denial, controlling_clause):
    """gating.py's docstring describes it: the outcome was set to the lawful outcome
    unconditionally, so an approval could be converted into a refusal."""
    return GateOutcome(final_decision=lawful_decision, gated=lawful_decision != bank_decision,
                       redressal_channel="x", rationale="mutant")


def test_the_property_finds_the_original_gate_bug():
    @given(app=applications, bank=banks, ground=grounds, on=decision_dates)
    def with_the_bug(app, bank, ground, on):
        gate_never_worsens(app, bank, ground, on, gate=_the_original_bug)
    with pytest.raises(AssertionError):
        with_the_bug()


# ---- controlling_clause/3 is total and deterministic ------------------------------
@given(app=applications, bank=banks, ground=grounds, on=decision_dates)
def test_controlling_clause_has_exactly_one_solution(app, bank, ground, on):
    with engine_module._PROLOG_LOCK:
        ENGINE._retract_all()
        ENGINE._assert_app(app, bank, ground if bank == "deny" else None, on.isoformat())
        try:
            sols = list(ENGINE.prolog.query("controlling_clause(app, D, C)"))
        finally:
            ENGINE._retract_all()
    assert len(sols) == 1, f"expected exactly one solution, got {len(sols)}: {sols}"


# ---- metamorphic: the decision date only matters across a registry boundary ------
def _windows():
    edges = set()
    for row in ENGINE.instruments_in_force("2026-09-01"):
        for k in ("effective_from", "effective_until"):
            v = row[k]
            if v not in ("open", "1900-01-01"):
                edges.add(date.fromisoformat(v))
    pts = sorted(edges | {date(2000, 1, 1), date(2032, 1, 1)})
    return [(pts[i], pts[i + 1] - timedelta(days=1)) for i in range(len(pts) - 1) if pts[i] < pts[i + 1]]


WINDOWS = _windows()


@st.composite
def two_dates_in_one_window(draw):
    lo, hi = draw(st.sampled_from(WINDOWS))
    return draw(st.dates(lo, hi)), draw(st.dates(lo, hi))


def essence(result):
    d = dataclasses.asdict(result)
    d.pop("law_as_at")                     # the one field that is meant to differ
    return d


def test_there_is_a_window_for_every_gap_between_registry_edges():
    """12 instruments share 11 distinct edge dates, so 12 windows, the first before any law."""
    assert len(WINDOWS) >= 12, WINDOWS
    assert WINDOWS[0][0] == date(2000, 1, 1)
    for (_, hi), (lo, _) in zip(WINDOWS, WINDOWS[1:]):
        assert lo == hi + timedelta(days=1)          # no gap and no overlap


@given(app=applications, bank=banks, ground=grounds, pair=two_dates_in_one_window())
def test_a_date_shift_inside_one_validity_window_changes_nothing(app, bank, ground, pair):
    d1, d2 = pair
    r1, g1 = run(app, bank, ground, d1)
    r2, g2 = run(app, bank, ground, d2)
    assert essence(r1) == essence(r2), f"{d1} vs {d2}"
    assert (g1.final_decision, g1.gated) == (g2.final_decision, g2.gated)


# ---- metamorphic: a field the rules never read is irrelevant -----------------------
@given(app=applications, bank=banks, ground=grounds, on=decision_dates,
       junk=st.dictionaries(st.sampled_from(["applicant_name", "branch_code", "annual_income", "notes"]),
                            st.text(max_size=20), max_size=4))
def test_an_irrelevant_field_does_not_matter(app, bank, ground, on, junk):
    r1, _ = run(app, bank, ground, on)
    r2, _ = run({**app, **junk}, bank, ground, on)
    assert essence(r1) == essence(r2)


# ---- metamorphic: monotonicity of the prudential test ------------------------------
@given(app=applications, bank=banks, ground=grounds, on=decision_dates,
       lo=st.floats(0, 3, allow_nan=False), hi=st.floats(0, 3, allow_nan=False))
def test_raising_dti_never_removes_a_prudential_denial(app, bank, ground, on, lo, hi):
    lo, hi = sorted((lo, hi))
    r_lo, _ = run({**app, "dti": lo}, bank, ground, on)
    r_hi, _ = run({**app, "dti": hi}, bank, ground, on)
    if r_lo.controlling_clause == "PRUDENTIAL/repayment-capacity":
        assert r_hi.controlling_clause == "PRUDENTIAL/repayment-capacity"
