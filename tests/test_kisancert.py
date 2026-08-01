"""KisanCert — test suite covering the core guarantees.

Run:  python3 -m pytest -q
"""
import json
import os

import pytest

from src.data.augment import generate
from src.rules.engine import EntitlementEngine
from src.gate.gating import apply_gate
from src.cert.certificate import CertificateAuthority
from src.cert.verify import verify_certificate, verify_chain


# ---- data generator -------------------------------------------------------
def test_generator_ground_truth_consistency():
    rows = generate(200, seed=1)
    for r in rows:
        # a PSL-entitled farmer must be a KCC-registered farmer within the MISS limit
        if r.gt_psl_entitled:
            assert r.occupation == "farmer" and r.kcc_registered == 1 and r.loan_amount <= 500_000
        # collateral-free iff within the Rs 2,00,000 ceiling
        assert r.gt_collateral_free == int(r.loan_amount <= 200_000)


# ---- symbolic engine ------------------------------------------------------
@pytest.fixture(scope="module")
def engine():
    return EntitlementEngine()


def _app(**over):
    base = dict(occupation="farmer", kcc_registered=1, crop="paddy", loan_amount=150000,
                credit_score=600, prior_default=0, dti=0.2, state="Karnataka")
    base.update(over)
    return base


def test_entitled_denied_on_credit_score_is_unlawful(engine):
    r = engine.evaluate(_app(credit_score=520), bank_decision="deny", deny_driver="credit_score")
    assert r.psl_entitled is True
    assert r.unlawful_denial is True
    assert r.lawful_decision == "mandatory_review"
    assert r.controlling_clause == "RBI/PSL/KCC/no-credit-score-denial"
    assert r.effective_rate == 4


def test_prior_default_is_lawful_deny(engine):
    r = engine.evaluate(_app(prior_default=1), bank_decision="deny", deny_driver="credit_score")
    assert r.unlawful_denial is False
    assert r.lawful_decision == "deny"
    assert r.controlling_clause == "RBI/MD/Priority-Sector/repayment-capacity"


def test_non_farmer_not_entitled(engine):
    r = engine.evaluate(_app(occupation="non_farmer", kcc_registered=0, crop="none", credit_score=550),
                        bank_decision="deny", deny_driver="credit_score")
    assert r.psl_entitled is False
    assert r.lawful_decision == "deny"


# ---- gate -----------------------------------------------------------------
def test_gate_blocks_unlawful_denial():
    out = apply_gate(bank_decision="deny", lawful_decision="mandatory_review",
                     unlawful_denial=True, controlling_clause="RBI/PSL/KCC/no-credit-score-denial")
    assert out.gated is True
    assert out.final_decision == "mandatory_review"


def test_gate_upholds_lawful_denial():
    out = apply_gate(bank_decision="deny", lawful_decision="deny",
                     unlawful_denial=False, controlling_clause="RBI/MD/Priority-Sector/repayment-capacity")
    assert out.gated is False
    assert out.final_decision == "deny"


# ---- certificate ----------------------------------------------------------
@pytest.fixture()
def ca(tmp_path):
    return CertificateAuthority(db_path=str(tmp_path / "ledger.db"), key_dir=str(tmp_path / "keys"))


def _audit_dict():
    return {"app_id": "T", "final_decision": "mandatory_review", "bank_decision": "deny",
            "controlling_clause": "RBI/PSL/KCC/no-credit-score-denial", "predicate": "x",
            "observed": 340, "threshold": 650, "margin": 310, "redressal_channel": "RBI",
            "gated": True, "psl_entitled": True, "collateral_free": True, "effective_rate": 4,
            "unlawful_denial": True, "model_top_driver": "credit_score"}


def test_certificate_verifies(ca):
    cert = ca.issue(_audit_dict())
    assert verify_certificate(cert, cert["issuer_pubkey"])["ok"] is True


def test_certificate_tamper_detected(ca):
    cert = ca.issue(_audit_dict())
    tampered = json.loads(json.dumps(cert))
    tampered["payload"]["final_decision"] = "approve"
    res = verify_certificate(tampered, cert["issuer_pubkey"])
    assert res["ok"] is False
    assert any("hash mismatch" in r for r in res["reasons"])


def test_chain_verifies(ca):
    for i in range(5):
        ca.issue(dict(_audit_dict(), app_id=f"T{i}"))
    report = verify_chain(ca.db_path, pubkey_hex=ca.public_key_hex())
    assert report["ok"] is True
    assert report["n_certificates"] == 5
