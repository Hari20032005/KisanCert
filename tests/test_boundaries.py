"""Boundary tests for the rule base, and proof that they have teeth.

tests/boundary_probes.py pins 106 observations at both sides of every threshold and
registry edge the mutation run found unguarded. These tests (1) check the engine
against the hand-written expectations, and (2) mutate a copy of src/rules/kcc_psl.pl
in the way a careless edit would and require every mutant to change at least one
probe. A mutation that survives means a boundary is unguarded again.
"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

from src.rules.engine import RULES_PATH, EntitlementEngine
from tests import boundary_probes as bp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def engine():
    return EntitlementEngine()


@pytest.fixture(scope="module")
def observed(engine):
    return bp.run_all(engine)


EXPECTED = bp.expected_all()


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_boundary(name, observed):
    assert observed[name] == EXPECTED[name], name


def test_every_registered_instrument_has_a_window_probe():
    """A new instrument must come with its edges, or the probes silently stop covering the registry."""
    engine = EntitlementEngine()
    registered = {r["tag"] for r in engine.instruments_in_force("2026-09-01")} - {"REGISTRY", "LENDER"}
    assert registered == set(bp.WINDOWS), registered ^ set(bp.WINDOWS)


def test_the_window_table_matches_the_registry_exactly():
    engine = EntitlementEngine()
    for r in engine.instruments_in_force("2026-09-01"):
        if r["tag"] in bp.WINDOWS:
            frm, until = bp.WINDOWS[r["tag"]]
            assert r["effective_from"] == frm, r["tag"]
            assert r["effective_until"] == (until or "open"), r["tag"]


# ---------------------------------------------------------------- mutants must die
def _shift(iso, days):
    from datetime import date, timedelta
    return (date.fromisoformat(iso) + timedelta(days=days)).isoformat()


#: (id, text to find in kcc_psl.pl, text to put there). Each is one careless edit.
MUTATIONS = [
    ("retail cutoff 600 -> <=", "credit_score(F, S), S < 600, !.", "credit_score(F, S), S =< 600, !."),
    ("retail cutoff 600 -> 599", "credit_score(F, S), S < 600, !.", "credit_score(F, S), S < 599, !."),
    ("retail cutoff 600 -> 650", "credit_score(F, S), S < 600, !.", "credit_score(F, S), S < 650, !."),
    ("dti ceiling 0.60 -> 0.61", "dti_ceiling(0.60).", "dti_ceiling(0.61)."),
    ("dti ceiling 0.60 -> 0.59", "dti_ceiling(0.60).", "dti_ceiling(0.59)."),
    ("dti test > -> >=", "dti(F, R), dti_ceiling(C), R > C.", "dti(F, R), dti_ceiling(C), R >= C."),
    ("MISS ceiling +1", "miss_ceiling(300000).", "miss_ceiling(300001)."),
    ("MISS ceiling -1", "miss_ceiling(300000).", "miss_ceiling(299999)."),
    ("MISS allied ceiling +1", "miss_allied_ceiling(200000).", "miss_allied_ceiling(200001)."),
    ("MISS test =< -> <", "applicable_miss_ceiling(F, Ceil),\n    Amt =< Ceil.", "applicable_miss_ceiling(F, Ceil),\n    Amt < Ceil."),
    ("MISS rate 7 -> 8", "miss_concessional_rate(7).", "miss_concessional_rate(8)."),
    ("MISS PRI 3 -> 2", "miss_prompt_repayment_incentive(3).", "miss_prompt_repayment_incentive(2)."),
    ("rate breach > -> >=", "    R > Max,", "    R >= Max,"),
    ("collateral test =< -> <", "collateral_free_ceiling(Date, Ceil),\n    Amt =< Ceil.", "collateral_free_ceiling(Date, Ceil),\n    Amt < Ceil."),
    ("COLL-24 ceiling +1", "collateral_free_ceiling(Date, 200000)", "collateral_free_ceiling(Date, 200001)"),
    ("COLL-19 ceiling +1", "collateral_free_ceiling(Date, 160000)", "collateral_free_ceiling(Date, 160001)"),
    ("COLL-10 ceiling +1", "collateral_free_ceiling(Date, 100000)", "collateral_free_ceiling(Date, 100001)"),
    ("registry: From @=< -> @<", "From @=< Date,", "From @< Date,"),
    ("registry: Until @< -> @=<", "Date @< Until )", "Date @=< Until )"),
    ("COLL-24 starts a day late", "'2024-12-06', '2025-01-01', open", "'2024-12-06', '2025-01-02', open"),
    ("PSL-25 starts a day late", "'2025-03-24', '2025-04-01', open", "'2025-03-24', '2025-04-02', open"),
    ("MH-ADV starts a day late", "'2024-06-25', '2024-06-25', open", "'2024-06-25', '2024-06-26', open"),
    ("KA-ADV starts a day late", "'2020-01-01', '2020-01-01', open, state_advisory", "'2020-01-01', '2020-01-02', open, state_advisory"),
    ("KCC-MC ends a day late", "'2018-07-04', '2018-07-04', '2027-01-01'", "'2018-07-04', '2018-07-04', '2027-01-02'"),
    ("MISS-2425 ends a day early", "'2024-04-01', '2025-04-01', binding", "'2024-04-01', '2025-03-31', binding"),
    ("PSL-16 ends a day late", "'2016-07-07', '2016-07-07', '2020-09-04'", "'2016-07-07', '2016-07-07', '2020-09-05'"),
    ("marginal ceiling 1 ha -> 1.01", "psl_marginal_ceiling_ha(1.0).", "psl_marginal_ceiling_ha(1.01)."),
    ("SMF ceiling 2 ha -> 2.01", "psl_smf_ceiling_ha(2.0).", "psl_smf_ceiling_ha(2.01)."),
    ("acre conversion 0.404686 -> 0.40469", "Ha is Acres * 0.404686", "Ha is Acres * 0.40469"),
    ("allied SMF limit +1", "psl_allied_smf_limit(250000).", "psl_allied_smf_limit(250001)."),
    ("allied SMF limit -1", "psl_allied_smf_limit(250000).", "psl_allied_smf_limit(249999)."),
    ("KA advisory applies in Kerala", "state(F, 'Karnataka'),", "state(F, 'Kerala'),"),
    ("unlawful_denial drops its own bank_decision guard",
     "unlawful_denial(F, Clause) :-\n    bank_decision(F, deny),\n    controlling_clause(F, Lawful, Clause),",
     "unlawful_denial(F, Clause) :-\n    controlling_clause(F, Lawful, Clause),"),
]

_PROBE_RUNNER = (
    "import json, sys\n"
    "from src.rules.engine import EntitlementEngine\n"
    "from tests import boundary_probes as bp\n"
    "print(json.dumps(bp.run_all(EntitlementEngine(sys.argv[1]))))\n")


def _killed(index, mid, old, new, folder, src):
    assert src.count(old) >= 1, f"mutation {mid!r}: text not found in kcc_psl.pl: {old!r}"
    path = folder / f"mutant_{index:02d}.pl"
    path.write_text(src.replace(old, new, 1), encoding="utf-8")
    proc = subprocess.run([sys.executable, "-c", _PROBE_RUNNER, str(path)],
                          capture_output=True, text=True, cwd=ROOT, timeout=120)
    if proc.returncode != 0:
        return mid, "did not run: " + proc.stderr.strip().splitlines()[-1][:120]
    seen = json.loads(proc.stdout.strip().splitlines()[-1])
    differing = [k for k in EXPECTED if seen.get(k) != EXPECTED[k]]
    return mid, differing


@pytest.mark.timeout(300)
def test_every_mutant_changes_at_least_one_probe(tmp_path):
    with open(RULES_PATH, encoding="utf-8") as f:
        src = f.read()
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(lambda im: _killed(im[0], *im[1], tmp_path, src), enumerate(MUTATIONS)))
    survivors = [mid for mid, d in results if d == []]
    unrunnable = [(mid, d) for mid, d in results if isinstance(d, str)]
    assert not unrunnable, unrunnable
    assert not survivors, f"mutants no probe notices: {survivors}"


def test_the_mutation_harness_notices_when_a_mutation_is_a_no_op(tmp_path):
    """Guard the guard: replacing text with itself must leave every probe unchanged."""
    with open(RULES_PATH, encoding="utf-8") as f:
        src = f.read()
    mid, d = _killed(0, "identity", "dti_ceiling(0.60).", "dti_ceiling(0.60).", tmp_path, src)
    assert d == []
