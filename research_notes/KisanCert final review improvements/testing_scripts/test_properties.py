"""Property-based tests for KisanCert (Hypothesis). Run from the repo root:
    pytest -q test_properties.py
Domain values are taken from src/rules/kcc_psl.pl (eligible_category/1, allied_activity/1, KNOWN_GROUNDS)."""
import dataclasses
import sys
from datetime import date, timedelta

sys.path.insert(0, "/Users/hariharansundaramoorthy/Documents/my projects/kisancert")

import pytest
from hypothesis import HealthCheck, given, note, settings, strategies as st

from src.gate.gating import apply_gate, GateOutcome
import os
if os.environ.get("GATE_MUTANT"):          # re-introduce the bug the docstring in gating.py describes
    def apply_gate(bank_decision, lawful_decision, unlawful_denial, controlling_clause):
        return GateOutcome(final_decision=lawful_decision, gated=lawful_decision != bank_decision,
                           redressal_channel="x", rationale="mutant")
from src.rules.engine import EntitlementEngine

ENGINE = EntitlementEngine()                      # one shared Prolog instance, as in the API
RANK = {"deny": 0, "mandatory_review": 1, "approve": 2}   # applicant-favourability order (a modelling choice)

# ---------- strategies: the whole input space, including awkward values ----------
CATEGORIES = ["owner_cultivator", "tenant_farmer", "oral_lessee", "share_cropper",
              "shg_member", "jlg_member", "other"]
ACTIVITIES = ["crop_production", "animal_husbandry", "fisheries", "allied", "non_farm"]
GROUNDS = ["credit_score", "landholding", "annual_income", "existing_emi", "prior_default",
           "loan_amount", "kcc_registered", "no_land_title", "gibberish"]
STATES = ["Karnataka", "Maharashtra", "Bihar", "Punjab", "Jammu's"]       # apostrophe on purpose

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

SLOW = dict(deadline=None, max_examples=300,
            suppress_health_check=[HealthCheck.too_slow, HealthCheck.differing_executors])


def run(app, bank, ground, on):
    r = ENGINE.evaluate(app, bank, ground if bank == "deny" else None, decision_date=on.isoformat())
    g = apply_gate(bank, r.lawful_decision, r.unlawful_denial, r.controlling_clause)
    return r, g


# ---------- (a) the one-directional gate, over agents x decisions x dates ----------
@settings(**SLOW)
@given(app=applications, bank=banks, ground=grounds, on=decision_dates)
def test_gate_never_worsens_applicant(app, bank, ground, on):
    r, g = run(app, bank, ground, on)
    note(f"lawful={r.lawful_decision} clause={r.controlling_clause} unlawful={r.unlawful_denial}")
    assert RANK[g.final_decision] >= RANK[bank]                        # the headline property
    assert (not r.unlawful_denial) or bank == "deny"                   # the rule base can only call a DENIAL unlawful
    if bank == "approve":                                              # approvals pass through untouched
        assert g.final_decision == "approve" and not g.gated
    if g.final_decision != bank:                                       # any change must be a blocked refusal
        assert bank == "deny" and r.unlawful_denial and g.gated


# ---------- (c) totality + determinism of controlling_clause/3 ----------
@settings(**SLOW)
@given(app=applications, bank=banks, ground=grounds, on=decision_dates)
def test_controlling_clause_total_and_deterministic(app, bank, ground, on):
    ENGINE._retract_all()
    ENGINE._assert_app(app, bank, ground if bank == "deny" else None, on.isoformat())
    try:
        sols = list(ENGINE.prolog.query("controlling_clause(app, D, C)"))
        assert len(sols) == 1, f"expected exactly one solution, got {len(sols)}: {sols}"
    finally:
        ENGINE._retract_all()


# ---------- (b1) metamorphic: moving the decision date inside one validity window changes nothing ----------
def _boundaries():
    b = set()
    for row in ENGINE.instruments_in_force("2026-09-01"):
        for k in ("effective_from", "effective_until"):
            v = row[k]
            if v not in ("open", "1900-01-01"):
                b.add(date.fromisoformat(v))
    return sorted(b)

BOUNDS = _boundaries()
# windows [b_i, b_{i+1}-1day]; before the first and after the last boundary are windows too
EDGES = [date(2012, 1, 1)] + BOUNDS + [date(2032, 1, 1)]
WINDOWS = [(EDGES[i], EDGES[i + 1] - timedelta(days=1)) for i in range(len(EDGES) - 1) if EDGES[i] < EDGES[i + 1]]


@st.composite
def two_dates_same_window(draw):
    lo, hi = draw(st.sampled_from(WINDOWS))
    return draw(st.dates(lo, hi)), draw(st.dates(lo, hi))


def essence(r):
    d = dataclasses.asdict(r)
    d.pop("law_as_at")                                                  # the only field that is *supposed* to differ
    return d


@settings(**SLOW)
@given(app=applications, bank=banks, ground=grounds, pair=two_dates_same_window())
def test_date_shift_within_validity_window_is_invisible(app, bank, ground, pair):
    d1, d2 = pair
    r1, _ = run(app, bank, ground, d1)
    r2, _ = run(app, bank, ground, d2)
    assert essence(r1) == essence(r2), f"{d1} vs {d2}"


# ---------- (b2) metamorphic: an irrelevant field is irrelevant ----------
@settings(**SLOW)
@given(app=applications, bank=banks, ground=grounds, on=decision_dates,
       junk=st.dictionaries(st.sampled_from(["applicant_name", "branch_code", "annual_income", "notes"]),
                            st.text(max_size=20), max_size=4))
def test_irrelevant_fields_do_not_matter(app, bank, ground, on, junk):
    r1, _ = run(app, bank, ground, on)
    r2, _ = run({**app, **junk}, bank, ground, on)
    assert essence(r1) == essence(r2)


# ---------- (b3) metamorphic: threshold monotonicity (DTI) ----------
@settings(**SLOW)
@given(app=applications, bank=banks, ground=grounds, on=decision_dates,
       lo=st.floats(0, 3, allow_nan=False), hi=st.floats(0, 3, allow_nan=False))
def test_raising_dti_never_removes_a_prudential_denial(app, bank, ground, on, lo, hi):
    lo, hi = sorted((lo, hi))
    r_lo, _ = run({**app, "dti": lo}, bank, ground, on)
    r_hi, _ = run({**app, "dti": hi}, bank, ground, on)
    if r_lo.controlling_clause == "PRUDENTIAL/repayment-capacity":
        assert r_hi.controlling_clause == "PRUDENTIAL/repayment-capacity"
