"""Stress driver for tests/test_engine_concurrency.py (not collected by pytest).

Runs in its own process because the failure it guards against is a hang: with no
lock around the shared Prolog engine, four or more threads never return, and a
hung worker thread inside native code cannot be cancelled from pytest. A child
process can simply be killed.

Usage: python -m tests.concurrency_driver <threads> <audits_per_thread> [engine|pipeline]
"engine" calls EntitlementEngine directly; "pipeline" goes through KisanCert.audit,
which is what /api/audit runs (ground resolution, risk model, engine, gate).
Prints one JSON object. Exit status 0 means the driver ran to the end; the
caller decides from the JSON whether the results were right.
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from src.rules.engine import EntitlementEngine

BASE = dict(occupation="farmer", farmer_category="owner_cultivator", kcc_registered=1,
            activity="crop_production", crop="paddy", landholding_acres=2.0,
            loan_amount=150000, credit_score=700, prior_default=0, dti=0.2,
            collateral_demanded=0, rate_charged=7.0, repaid_on_time=1, state="Karnataka")

#: Two applications whose answers differ in outcome AND controlling clause, so an
#: interleaved assert/retract cannot go unnoticed.
#:   tenant farmer refused for want of land title -> mandatory_review under KCC-MC/4
#:   owner-cultivator with a prior default       -> deny, prudential refusal stands
TENANT = (dict(BASE, farmer_category="tenant_farmer", landholding_acres=0.0),
          "deny", "landholding", "2026-09-01")
DEFAULTER = (dict(BASE, prior_default=1, credit_score=500),
             "deny", "credit_score", "2026-09-01")
CASES = (TENANT, DEFAULTER)


def signature(r) -> list:
    return [r.lawful_decision, r.controlling_clause, r.unlawful_denial,
            sorted(v.clause for v in r.violations), list(r.trace),
            sorted(r.governing_clauses.items())]


def pipeline_signature(r) -> list:
    return [r.final_decision, r.controlling_clause, r.gated, r.ground, r.ground_source,
            round(r.p_default, 6)]


def main_pipeline(threads: int, per_thread: int) -> dict:
    from src.pipeline import KisanCert
    kc = KisanCert()
    codes = {"landholding": "no_land_title", "credit_score": "low_credit_score"}

    def run(k: int):
        app, decision, ground, when = CASES[k]
        # annual_income / existing_emi feed compute_dti(); without them every
        # application looks over-indebted and both cases collapse to a prudential deny
        app = dict(app, annual_income=300000, existing_emi=1000)
        return pipeline_signature(kc.audit(app, bank_decision=decision,
                                           deny_reason_code=codes[ground], decision_date=when))

    baseline = [run(0), run(1)]

    def work(worker: int):
        bad, errors = 0, {}
        for i in range(per_thread):
            k = (worker + i) % 2
            try:
                bad += 0 if run(k) == baseline[k] else 1
            except Exception as exc:                     # noqa: BLE001
                key = f"{type(exc).__name__}: {str(exc)[:60]}"
                errors[key] = errors.get(key, 0) + 1
        return bad, errors

    started = time.time()
    with ThreadPoolExecutor(threads) as pool:
        out = list(pool.map(work, range(threads)))
    errors: dict = {}
    for _, e in out:
        for k, v in e.items():
            errors[k] = errors.get(k, 0) + v
    return {"threads": threads, "audits": threads * per_thread,
            "mismatches": sum(b for b, _ in out), "errors": errors,
            "seconds": round(time.time() - started, 2),
            "baseline": [[b[0], b[1]] for b in baseline]}


def main(threads: int, per_thread: int) -> dict:
    eng = EntitlementEngine()
    baseline = [signature(eng.evaluate(c[0], c[1], c[2], decision_date=c[3])) for c in CASES]
    gc0 = eng.governing_clauses("2026-09-01")
    inst0 = eng.instruments_in_force("2026-09-01")
    cite0 = eng.citation_for("KCC-MC/4")

    def work(worker: int):
        bad, errors = 0, {}
        for i in range(per_thread):
            k = (worker + i) % 2
            try:
                c = CASES[k]
                if signature(eng.evaluate(c[0], c[1], c[2], decision_date=c[3])) != baseline[k]:
                    bad += 1
                # the other three public methods share the same engine
                if i % 5 == 0:
                    ok = (eng.governing_clauses("2026-09-01") == gc0
                          and eng.instruments_in_force("2026-09-01") == inst0
                          and eng.citation_for("KCC-MC/4") == cite0)
                    bad += 0 if ok else 1
            except Exception as exc:                     # noqa: BLE001
                key = f"{type(exc).__name__}: {str(exc)[:60]}"
                errors[key] = errors.get(key, 0) + 1
        return bad, errors

    started = time.time()
    with ThreadPoolExecutor(threads) as pool:
        out = list(pool.map(work, range(threads)))
    errors: dict = {}
    for _, e in out:
        for k, v in e.items():
            errors[k] = errors.get(k, 0) + v
    return {"threads": threads, "audits": threads * per_thread,
            "mismatches": sum(b for b, _ in out), "errors": errors,
            "seconds": round(time.time() - started, 2),
            "baseline": [[b[0], b[1]] for b in baseline]}


if __name__ == "__main__":
    mode = sys.argv[3] if len(sys.argv) > 3 else "engine"
    runner = main_pipeline if mode == "pipeline" else main
    print(json.dumps(runner(int(sys.argv[1]), int(sys.argv[2]))))
