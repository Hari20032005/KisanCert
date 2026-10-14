"""Boundary probes for the Prolog rule base (not collected by pytest).

A mutation run over src/rules/kcc_psl.pl (172 mutants) showed the 22 golden cases kill
26.7% of them and the whole suite 47.7%. The survivors cluster at boundaries: the
credit-score cutoff of 600, the debt-to-income ceiling of 0.60, the MISS Rs 3 lakh
ceiling, and 15 of 18 registry window edges. Each probe below evaluates one application
at one side of one such boundary and records one observable.

The expected values are written out by hand from the instrument text, not captured
from the engine. tests/test_boundaries.py checks the engine against them, and then
checks the probes have teeth by mutating a copy of the rule base and requiring every
mutant to change at least one probe.
"""
from __future__ import annotations

BASE = dict(occupation="farmer", farmer_category="owner_cultivator", kcc_registered=1,
            activity="crop_production", crop="paddy", landholding_acres=2.0,
            loan_amount=150000, credit_score=700, prior_default=0, dti=0.2,
            collateral_demanded=0, rate_charged=7.0, repaid_on_time=1, state="Bihar")
NOW = "2026-09-01"


def _r(over=None, bank="approve", driver=None, on=NOW):
    return (dict(BASE, **(over or {})), bank, driver, on)


def _outcome(r):
    return (r.lawful_decision, r.controlling_clause)


def _viols(r):
    return sorted(v.clause for v in r.violations)


#: name -> (case, observable, expected)
PROBES: dict[str, tuple] = {}


def probe(name, case, observable, expected):
    assert name not in PROBES, name
    PROBES[name] = (case, observable, expected)


# ---- retail credit-score cutoff: a non-farmer is refused below 600 --------------------
probe("retail credit 599", _r(dict(occupation="salaried", credit_score=599)), _outcome, ("deny", "RETAIL/creditworthiness"))
probe("retail credit 600", _r(dict(occupation="salaried", credit_score=600)), _outcome, ("approve", "RETAIL/creditworthiness"))
probe("retail credit 601", _r(dict(occupation="salaried", credit_score=601)), _outcome, ("approve", "RETAIL/creditworthiness"))

# ---- debt-to-income ceiling 0.60 (the lender's own standard, not statute) -------------
probe("dti 0.60", _r(dict(dti=0.60)), _outcome, ("approve", "PSL-25/9.1(A)(v)"))
probe("dti 0.600001", _r(dict(dti=0.600001)), _outcome, ("deny", "PRUDENTIAL/repayment-capacity"))
probe("dti 0.61", _r(dict(dti=0.61)), _outcome, ("deny", "PRUDENTIAL/repayment-capacity"))
probe("dti 0.59", _r(dict(dti=0.59)), _outcome, ("approve", "PSL-25/9.1(A)(v)"))
probe("prior default", _r(dict(prior_default=1)), _outcome, ("deny", "PRUDENTIAL/repayment-capacity"))

# ---- MISS: Rs 3 lakh ceiling (Rs 2 lakh for allied activities), KCC-linked ------------
probe("miss 300000", _r(dict(loan_amount=300000)), lambda r: r.subvention_eligible, True)
probe("miss 300001", _r(dict(loan_amount=300001)), lambda r: r.subvention_eligible, False)
probe("miss 299999", _r(dict(loan_amount=299999)), lambda r: r.subvention_eligible, True)
probe("miss allied 200000", _r(dict(activity="fisheries", loan_amount=200000)), lambda r: r.subvention_eligible, True)
probe("miss allied 200001", _r(dict(activity="fisheries", loan_amount=200001)), lambda r: r.subvention_eligible, False)
probe("miss needs a KCC", _r(dict(kcc_registered=0)), lambda r: r.subvention_eligible, False)
probe("miss rate with PRI", _r(), lambda r: r.effective_rate, 4)
probe("miss rate without PRI", _r(dict(repaid_on_time=0)), lambda r: r.effective_rate, 7)
probe("miss rate over limit", _r(dict(rate_charged=7.01)), _viols, ["MISS-2526/rate-overcharge"])
probe("miss rate at limit", _r(dict(rate_charged=7.0)), _viols, [])
probe("miss rate over limit, FY2425", _r(dict(rate_charged=7.01), on="2024-06-01"), _viols, ["MISS-2425/rate-overcharge"])
probe("no miss before FY2024-25", _r(on="2024-03-31"), lambda r: r.subvention_eligible, False)
probe("miss from 2024-04-01", _r(on="2024-04-01"), lambda r: r.subvention_eligible, True)

# ---- collateral-free ceilings by date --------------------------------------------------
_coll = dict(collateral_demanded=1)
probe("coll 200000 in 2026", _r(dict(_coll, loan_amount=200000)), _viols, ["COLL-24/collateral-demand"])
probe("coll 200001 in 2026", _r(dict(_coll, loan_amount=200001)), _viols, [])
probe("coll 160000 in 2024", _r(dict(_coll, loan_amount=160000), on="2024-06-01"), _viols, ["COLL-19/collateral-demand"])
probe("coll 160001 in 2024", _r(dict(_coll, loan_amount=160001), on="2024-06-01"), _viols, [])
probe("coll 100000 in 2018", _r(dict(_coll, loan_amount=100000), on="2018-01-01"), _viols, ["COLL-10/collateral-demand"])
probe("coll 100001 in 2018", _r(dict(_coll, loan_amount=100001), on="2018-01-01"), _viols, [])
probe("coll 160000 the day before COLL-19", _r(dict(_coll, loan_amount=160000), on="2019-02-06"), _viols, [])
probe("coll 160000 on COLL-19's first day", _r(dict(_coll, loan_amount=160000), on="2019-02-07"), _viols, ["COLL-19/collateral-demand"])
probe("coll 200000 the day before COLL-24", _r(dict(_coll, loan_amount=200000), on="2024-12-31"), _viols, [])
probe("coll 200000 on COLL-24's first day", _r(dict(_coll, loan_amount=200000), on="2025-01-01"), _viols, ["COLL-24/collateral-demand"])
probe("coll needs agricultural eligibility", _r(dict(_coll, occupation="salaried", loan_amount=100000)), lambda r: r.collateral_free, False)
probe("coll before COLL-10", _r(dict(_coll, loan_amount=100000), on="2010-06-17"), lambda r: r.collateral_free, False)

# ---- small and marginal farmers (hectares; 1 ha = 2.4710 acres, 2 ha = 4.9421) --------
probe("marginal just under 1 ha", _r(dict(landholding_acres=2.4710)), lambda r: (r.marginal_farmer, r.small_farmer), (True, False))
probe("small just over 1 ha", _r(dict(landholding_acres=2.4712)), lambda r: (r.marginal_farmer, r.small_farmer), (False, True))
probe("small just under 2 ha", _r(dict(landholding_acres=4.9420)), lambda r: r.small_or_marginal, True)
# 2 ha is 4.94211 acres at the rule base's conversion factor (0.404686 ha per acre); 4.94209
# acres is 1.99999 ha. A factor rounded to 0.40469 would push it over.
probe("small at 4.94209 acres, just under 2 ha", _r(dict(landholding_acres=4.94209)), lambda r: r.small_or_marginal, True)
probe("not small just over 2 ha", _r(dict(landholding_acres=4.9430)), lambda r: r.small_or_marginal, False)
probe("landless tenant, 0 ha", _r(dict(farmer_category="tenant_farmer", landholding_acres=0.0)), lambda r: r.small_or_marginal, True)
probe("tenant over 2 ha is not SMF", _r(dict(farmer_category="share_cropper", landholding_acres=4.9430)), lambda r: r.small_or_marginal, False)
probe("allied loan 250000 is SMF lending", _r(dict(activity="fisheries", landholding_acres=20.0, loan_amount=250000)), lambda r: r.small_or_marginal, True)
probe("allied loan 250001 is not", _r(dict(activity="fisheries", landholding_acres=20.0, loan_amount=250001)), lambda r: r.small_or_marginal, False)

# ---- the unlawful-denial flag may only ever be raised on a refusal --------------------
probe("an approval is never an unlawful denial", _r(), lambda r: r.unlawful_denial, False)
probe("a blocked refusal is", _r(dict(farmer_category="tenant_farmer", landholding_acres=0.0), "deny", "landholding"),
      lambda r: (r.unlawful_denial, r.lawful_decision, r.controlling_clause), (True, "mandatory_review", "KCC-MC/4"))
probe("a lawful refusal is not", _r(dict(prior_default=1), "deny", "prior_default"), lambda r: r.unlawful_denial, False)

# ---- state advisories bind only in their state, only while in force -------------------
_ks = dict(state="Karnataka")
_ms = dict(state="Maharashtra")
probe("KA advisory the day before", _r(_ks, "deny", "credit_score", "2019-12-31"), _outcome, ("deny", "PSL-16/farm-credit"))
probe("KA advisory on its first day", _r(_ks, "deny", "credit_score", "2020-01-01"), _outcome, ("mandatory_review", "KA-ADV/no-credit-score-denial"))
probe("KA advisory is not national", _r(dict(state="Bihar"), "deny", "credit_score", NOW), _outcome, ("deny", "PSL-25/9.1(A)(v)"))
probe("MH advisory the day before", _r(_ms, "deny", "credit_score", "2024-06-24"), _outcome, ("deny", "PSL-20/farm-credit"))
probe("MH advisory on its first day", _r(_ms, "deny", "credit_score", "2024-06-25"), _outcome, ("mandatory_review", "MH-ADV/no-credit-score-denial"))
probe("credit-score refusal with a default stands", _r(dict(state="Karnataka", prior_default=1), "deny", "credit_score", NOW), _outcome, ("deny", "PRUDENTIAL/repayment-capacity"))

# ---- registry windows: [effective_from, effective_until) -----------------------------
#: tag -> (effective_from, effective_until or None for open). Transcribed from the README
#: table of instruments, independently of the facts in kcc_psl.pl.
WINDOWS = {
    "COLL-10": ("2010-06-18", "2019-02-07"), "PSL-16": ("2016-07-07", "2020-09-04"),
    "KCC-MC": ("2018-07-04", "2027-01-01"), "COLL-19": ("2019-02-07", "2025-01-01"),
    "PSL-20": ("2020-09-04", "2025-04-01"), "KA-ADV": ("2020-01-01", None),
    "MISS-2425": ("2024-04-01", "2025-04-01"), "MH-ADV": ("2024-06-25", None),
    "COLL-24": ("2025-01-01", None), "PSL-25": ("2025-04-01", None),
    "MISS-2526": ("2025-04-01", None), "KCC-D26": ("2027-01-01", None),
}


def _day(iso, delta):
    from datetime import date, timedelta
    return (date.fromisoformat(iso) + timedelta(days=delta)).isoformat()


def window_probes():
    """(probe name, date, tag, expected in_force) for both sides of all 18 edges."""
    out = []
    for tag, (frm, until) in WINDOWS.items():
        out.append((f"{tag} not in force the day before {frm}", _day(frm, -1), tag, False))
        out.append((f"{tag} in force on {frm}", frm, tag, True))
        if until:
            out.append((f"{tag} in force the day before {until}", _day(until, -1), tag, True))
            out.append((f"{tag} not in force on {until}", until, tag, False))
    return out


#: family -> [(date, governing clause or None)]
GOVERNING = {
    "kcc_eligibility": [("2018-07-03", None), ("2018-07-04", "KCC-MC/4"), ("2026-12-31", "KCC-MC/4"),
                        ("2027-01-01", "KCC-D26/eligibility")],
    "psl_farm_credit": [("2016-07-06", None), ("2016-07-07", "PSL-16/farm-credit"), ("2020-09-03", "PSL-16/farm-credit"),
                        ("2020-09-04", "PSL-20/farm-credit"), ("2025-03-31", "PSL-20/farm-credit"),
                        ("2025-04-01", "PSL-25/9.1(A)(v)")],
    "collateral_free": [("2010-06-17", None), ("2010-06-18", "COLL-10/collateral-free-limit"),
                        ("2019-02-06", "COLL-10/collateral-free-limit"), ("2019-02-07", "COLL-19/collateral-free-limit"),
                        ("2024-12-31", "COLL-19/collateral-free-limit"), ("2025-01-01", "COLL-24/collateral-free-limit")],
    "subvention": [("2024-03-31", None), ("2024-04-01", "MISS-2425/subvention-rate"),
                   ("2025-03-31", "MISS-2425/subvention-rate"), ("2025-04-01", "MISS-2526/subvention-rate")],
}


def governing_probes():
    return [(f"{fam} on {d}", d, fam, clause) for fam, rows in GOVERNING.items() for d, clause in rows]


def run_all(engine) -> dict:
    """Every probe's observed value, keyed by probe name. JSON-serialisable."""
    seen = {}
    for name, (case, observable, _expected) in PROBES.items():
        app, bank, driver, on = case
        seen[name] = _jsonable(observable(engine.evaluate(app, bank, driver, decision_date=on)))
    for name, d, tag, _exp in window_probes():
        seen[name] = next(r["in_force"] for r in engine.instruments_in_force(d) if r["tag"] == tag)
    for name, d, fam, _exp in governing_probes():
        seen[name] = engine.governing_clauses(d).get(fam)
    return seen


def expected_all() -> dict:
    exp = {name: _jsonable(e) for name, (_c, _o, e) in PROBES.items()}
    exp.update({name: e for name, _d, _t, e in window_probes()})
    exp.update({name: e for name, _d, _f, e in governing_probes()})
    return exp


def _jsonable(v):
    return list(v) if isinstance(v, tuple) else v
