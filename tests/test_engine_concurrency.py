"""The shared Prolog engine must give the same answer under concurrent requests.

/api/audit is a sync endpoint, so FastAPI runs it in a thread pool over ONE
engine whose facts are all asserted under the fixed name `app`. Without a lock
two requests interleave assert and retract. Measured before the lock was added
(Linux x86-64, SWI-Prolog 9.0.4, pyswip 0.3.3): two threads -> 299 of 300 audits
raised NestedQueryError; four or more threads -> no audit ever returned.

The stress runs in a child process (tests/concurrency_driver.py) because the
failure mode is a hang, which pytest cannot cancel inside native code. The
@pytest.mark.timeout is a second guard; the subprocess timeout is the first.
"""
import json
import os
import subprocess
import sys

import pytest

from src.rules.engine import EntitlementEngine
from tests.concurrency_driver import CASES, signature

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def engine():
    return EntitlementEngine()


def _run_driver(threads: int, per_thread: int, timeout: int, mode: str = "engine") -> dict:
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "tests.concurrency_driver", str(threads), str(per_thread), mode],
            capture_output=True, text=True, timeout=timeout, cwd=ROOT)
    except subprocess.TimeoutExpired:
        pytest.fail(f"{threads} threads x {per_thread} audits did not finish in {timeout}s: "
                    "the shared Prolog engine is not serialised")
    assert proc.returncode == 0, proc.stderr[-800:]
    return json.loads(proc.stdout.strip().splitlines()[-1])


def test_the_two_contrasting_cases_really_differ(engine):
    """Guard the guard: the stress would prove nothing if both cases agreed."""
    sigs = [signature(engine.evaluate(c[0], c[1], c[2], decision_date=c[3])) for c in CASES]
    assert sigs[0][:2] == ["mandatory_review", "KCC-MC/4"]
    assert sigs[1][:2] == ["deny", "PRUDENTIAL/repayment-capacity"]
    assert sigs[0] != sigs[1]


@pytest.mark.timeout(240)
def test_sixteen_threads_get_the_sequential_answers():
    r = _run_driver(threads=16, per_thread=300, timeout=200)
    assert r["audits"] == 16 * 300
    assert r["errors"] == {}, r["errors"]
    assert r["mismatches"] == 0, r
    assert r["baseline"][0] == ["mandatory_review", "KCC-MC/4"]
    assert r["baseline"][1] == ["deny", "PRUDENTIAL/repayment-capacity"]


@pytest.mark.timeout(120)
def test_two_threads_get_the_sequential_answers():
    """Two threads is the smallest case that failed without the lock."""
    r = _run_driver(threads=2, per_thread=150, timeout=90)
    assert r["errors"] == {} and r["mismatches"] == 0, r


@pytest.mark.timeout(240)
def test_sixteen_threads_through_the_whole_audit_pipeline():
    """What /api/audit runs: ground resolution, risk model, engine and gate."""
    r = _run_driver(threads=16, per_thread=40, timeout=200, mode="pipeline")
    assert r["errors"] == {}, r["errors"]
    assert r["mismatches"] == 0, r
    assert r["baseline"] == [["mandatory_review", "KCC-MC/4"],
                             ["deny", "PRUDENTIAL/repayment-capacity"]]
