"""KisanCert test suite.

Run:  python3 -m pytest
"""
import json

import pytest

from src.data.augment import generate, COLLATERAL_FREE_CEILING, MISS_CEILING
from src.rules.engine import EntitlementEngine
from src.gate.gating import apply_gate
from src.cert.certificate import CertificateAuthority
from src.cert.verify import verify_certificate, verify_chain
from eval.golden_cases import GOLDEN_CASES
from src.pipeline import compute_dti


# ---- data generator -------------------------------------------------------
def test_generator_ground_truth_consistency():
    for r in generate(300, seed=1):
        if r.gt_psl_entitled:
            assert r.occupation == "farmer" and r.kcc_registered == 1
            assert r.loan_amount <= MISS_CEILING
        assert r.gt_collateral_free == int(r.loan_amount <= COLLATERAL_FREE_CEILING)
        # allied activities carry the lower subvention sub-ceiling
        if r.gt_subvention_eligible and r.activity in ("animal_husbandry", "fisheries"):
            assert r.loan_amount <= 200_000


def test_generator_covers_all_clauses():
    clauses = {r.gt_controlling_clause for r in generate(3000, seed=3)}
    assert "KCC-MC/eligibility/3.1" in clauses
    assert "COLL-24/collateral-demand" in clauses
    assert "KA-ADV/no-credit-score-denial" in clauses
    assert "PSL-25/repayment-capacity" in clauses


# ---- symbolic engine ------------------------------------------------------
@pytest.fixture(scope="module")
def engine():
    return EntitlementEngine()


def _app(**over):
    base = dict(occupation="farmer", farmer_category="owner_cultivator",
                kcc_registered=1, activity="crop_production", crop="paddy",
                landholding_acres=2.0, loan_amount=150000, credit_score=700,
                prior_default=0, dti=0.2, collateral_demanded=0,
                rate_charged=7.0, repaid_on_time=1, state="Karnataka")
    base.update(over)
    return base


@pytest.mark.parametrize("case", GOLDEN_CASES, ids=[c["id"] for c in GOLDEN_CASES])
def test_golden_case(engine, case):
    """Each hand-written case, derived from the RBI instruments, must hold."""
    app = dict(case["app"], dti=compute_dti(case["app"]))
    r = engine.evaluate(app, bank_decision=case["bank_decision"],
                        deny_driver=case.get("deny_driver"))
    assert r.lawful_decision == case["expect"], case["note"]
    assert r.controlling_clause == case["expect_clause"], case["note"]
    got = {v.clause for v in r.violations}
    for want in case.get("expect_violations", []):
        assert want in got, f"{case['id']} missing {want}"
    if "expect_subvention" in case:
        assert r.subvention_eligible == case["expect_subvention"]
    if "expect_weight" in case:
        assert r.authority_weight == case["expect_weight"]


def test_every_clause_has_a_real_citation(engine):
    """No clause may be emitted without resolving to a named RBI instrument."""
    for case in GOLDEN_CASES:
        app = dict(case["app"], dti=compute_dti(case["app"]))
        r = engine.evaluate(app, bank_decision=case["bank_decision"],
                            deny_driver=case.get("deny_driver"))
        assert r.citation and r.citation != "(uncited)", case["id"]
        assert r.authority_weight in ("binding", "state_advisory")


def test_state_advisory_ranked_below_binding(engine):
    """The Karnataka advisory must be reported as weaker than an RBI direction."""
    r = engine.evaluate(_app(credit_score=410), bank_decision="deny",
                        deny_driver="credit_score")
    assert r.controlling_clause == "KA-ADV/no-credit-score-denial"
    assert r.authority_weight == "state_advisory"


def test_prior_default_is_lawful_deny(engine):
    r = engine.evaluate(_app(prior_default=1), bank_decision="deny",
                        deny_driver="credit_score")
    assert r.unlawful_denial is False
    assert r.controlling_clause == "PSL-25/repayment-capacity"


def test_allied_subceiling_blocks_subvention(engine):
    r = engine.evaluate(_app(activity="fisheries", loan_amount=260000),
                        bank_decision="approve")
    assert r.psl_entitled is True
    assert r.subvention_eligible is False


def test_violations_reported_on_approved_loan(engine):
    """An approved loan can still breach pricing and collateral rules."""
    r = engine.evaluate(_app(collateral_demanded=1, rate_charged=9.5),
                        bank_decision="approve")
    clauses = {v.clause for v in r.violations}
    assert "COLL-24/collateral-demand" in clauses
    assert "MISS-25/rate-overcharge" in clauses


# ---- gate -----------------------------------------------------------------
def test_gate_blocks_unlawful_denial():
    out = apply_gate("deny", "mandatory_review", True, "KA-ADV/no-credit-score-denial")
    assert out.gated is True and out.final_decision == "mandatory_review"


def test_gate_upholds_lawful_denial():
    out = apply_gate("deny", "deny", False, "PSL-25/repayment-capacity")
    assert out.gated is False and out.final_decision == "deny"


# ---- certificate ----------------------------------------------------------
@pytest.fixture()
def ca(tmp_path):
    return CertificateAuthority(db_path=str(tmp_path / "l.db"), key_dir=str(tmp_path / "k"))


def _audit_dict():
    return {"app_id": "T", "final_decision": "mandatory_review", "bank_decision": "deny",
            "controlling_clause": "KA-ADV/no-credit-score-denial",
            "citation": "Karnataka State advisory", "citation_date": "2021-01-01",
            "authority_weight": "state_advisory", "predicate": "x", "observed": 410,
            "threshold": 650, "margin": 240, "redressal_channel": "RB-IOS",
            "gated": True, "kcc_eligible": True, "psl_entitled": True,
            "collateral_free": True, "subvention_eligible": True, "effective_rate": 4,
            "unlawful_denial": True, "violations": [], "model_top_driver": "credit_score"}


def test_certificate_verifies(ca):
    cert = ca.issue(_audit_dict())
    assert verify_certificate(cert, cert["issuer_pubkey"])["ok"] is True


def test_certificate_carries_citation(ca):
    cert = ca.issue(_audit_dict())
    assert cert["payload"]["citation"]
    assert cert["payload"]["authority_weight"] in ("binding", "state_advisory")


@pytest.mark.parametrize("field", ["final_decision", "controlling_clause", "citation", "observed"])
def test_certificate_tamper_detected(ca, field):
    cert = ca.issue(_audit_dict())
    tampered = json.loads(json.dumps(cert))
    tampered["payload"][field] = "TAMPERED"
    res = verify_certificate(tampered, cert["issuer_pubkey"])
    assert res["ok"] is False


def test_chain_verifies_and_detects_break(ca):
    for i in range(5):
        ca.issue(dict(_audit_dict(), app_id=f"T{i}"))
    report = verify_chain(ca.db_path, pubkey_hex=ca.public_key_hex())
    assert report["ok"] is True and report["n_certificates"] == 5

    import sqlite3
    with sqlite3.connect(ca.db_path) as c:
        c.execute("UPDATE certificates SET payload = ? WHERE seq = 3",
                  (json.dumps({"final_decision": "approve"}),))
    broken = verify_chain(ca.db_path, pubkey_hex=ca.public_key_hex())
    assert broken["ok"] is False and broken["problems"]
