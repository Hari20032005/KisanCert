"""Run the rule base through SWI-Prolog's own checks, with no Python in the loop.

* `check/0` is SWI-Prolog's static analysis (undefined predicates, discontiguous
  clauses, unreachable code). It should say nothing about src/rules/kcc_psl.pl.
* tests/prolog/exhaustive_kcc.plt (plunit) enumerates 537,600 combinations of a finite
  boundary-value abstraction of the fact space and checks that controlling_clause/3
  has exactly one solution in every one, and that unlawful_denial/2 implies the bank
  denied and the lawful outcome is not 'deny'. That is verification by exhaustion over
  a stated finite abstraction, not a proof about the whole input space.

The grid takes about 20 s. Set KISANCERT_SKIP_EXHAUSTIVE=1 to skip it for a quick run.
"""
import os
import shutil
import subprocess

import pytest

from src.rules.engine import RULES_PATH

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLT = os.path.join(ROOT, "tests", "prolog", "exhaustive_kcc.plt")

pytestmark = pytest.mark.skipif(shutil.which("swipl") is None, reason="swipl is not on PATH")


def _swipl(goal, timeout=240):
    return subprocess.run(["swipl", "-q", "-g", goal, "-t", "halt(0)"],
                          capture_output=True, text=True, cwd=ROOT, timeout=timeout)


def _grid_goal(rules, reduced=False):
    flag = "create_prolog_flag(kisancert_reduced_grid,true,[])," if reduced else ""
    return f"{flag}consult('{rules}'),consult('{PLT}'),run_tests,grid_report"


def test_check_finds_nothing_to_report():
    proc = _swipl(f"consult('{RULES_PATH}'),check")
    out = (proc.stdout + proc.stderr).lower()
    assert proc.returncode == 0, out
    assert "warning" not in out and "undefined" not in out and "error" not in out, out


def test_the_reduced_grid_passes_on_the_real_rules():
    proc = _swipl(_grid_goal(RULES_PATH, reduced=True), timeout=120)
    assert proc.returncode == 0, proc.stdout[-600:] + proc.stderr[-600:]
    assert "cases checked:" in proc.stdout


def test_the_grid_fails_when_a_rule_stops_being_deterministic(tmp_path):
    """Remove the cut that makes the prudential clause final: exactly-one-solution breaks."""
    with open(RULES_PATH, encoding="utf-8") as f:
        src = f.read()
    old = "controlling_clause(F, deny, 'PRUDENTIAL/repayment-capacity') :-\n    bad_repayment_capacity(F), !."
    assert old in src
    mutant = tmp_path / "mutant.pl"
    mutant.write_text(src.replace(old, old.replace("(F), !.", "(F)."), 1), encoding="utf-8")
    proc = _swipl(_grid_goal(mutant, reduced=True), timeout=120)
    assert proc.returncode != 0
    # a failing test's captured output is shown on stderr by SWI-Prolog 10, stdout by 9
    assert "VIOLATION: not_exactly_one" in proc.stdout + proc.stderr


@pytest.mark.skipif(os.environ.get("KISANCERT_SKIP_EXHAUSTIVE") == "1",
                    reason="KISANCERT_SKIP_EXHAUSTIVE=1")
@pytest.mark.timeout(300)
def test_the_full_grid_has_exactly_one_controlling_clause_everywhere():
    proc = _swipl(_grid_goal(RULES_PATH), timeout=280)
    assert proc.returncode == 0, proc.stdout[-800:] + proc.stderr[-400:]
    assert "cases checked: 537600" in proc.stdout
