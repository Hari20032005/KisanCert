"""Records signed before whole-number decimals were folded must still verify.

Commit 25d61e2 changed the canonical JSON so that 0.0 and 0 hash alike. That fixed the
console's false "Altered", but it also changed the bytes hashed for any record whose
payload holds a whole-number decimal, and `landholding_hectares` is 0.0 for every
landless applicant. A ledger written before the change therefore stopped verifying:
verify_chain called those records altered, which is an accusation and was wrong.

The verifier now accepts a record whose hash matches either encoding. The two differ
only in how a whole-number decimal is written, so they encode the same JSON value and
accepting both cannot admit a changed record: a changed value changes the hash under
both. New records are still written in the folded form; nothing signed changes.
"""
import copy
import json
import sqlite3

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src.cert import certificate
from src.cert.certificate import CertificateAuthority, _sha256_hex
from src.cert.verify import (content_is_intact, verify_certificate,
                             verify_certificate_against_registry as registry_verify,
                             verify_chain)

AUDIT = {
    "final_decision": "mandatory_review", "bank_decision": "deny",
    "decision_source": "lender_supplied", "controlling_clause": "KCC-MC/4",
    "citation": "Master Circular - Kisan Credit Card (KCC) Scheme",
    "authority_weight": "binding", "gated": True, "ground": "landholding",
    "ground_source": "recorded_reason_code", "ground_inferred": False,
    "decision_date": "2026-09-01", "law_as_at": "2026-09-01",
    "unlawful_denial": True, "violations": [],
    "landholding_hectares": 0.0, "effective_rate": 4.0, "margin": 80000.0,
}


def _legacy_signed_content(seq, app_id, issued_at, payload, prev_hash):
    """The bytes hashed before 25d61e2: Python's own encoding, no folding."""
    return json.dumps({"seq": seq, "app_id": app_id, "issued_at": issued_at,
                       "payload": payload, "prev_hash": prev_hash},
                      sort_keys=True, separators=(",", ":"), default=str).encode()


@pytest.fixture
def ca(tmp_path):
    return CertificateAuthority(db_path=str(tmp_path / "ledger.db"),
                                key_dir=str(tmp_path / "keys"))


def _issue_old(ca, monkeypatch, **fields):
    """Issue a certificate exactly as the code did before 25d61e2."""
    with monkeypatch.context() as m:
        m.setattr(certificate, "canonical",
                  lambda obj: json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                         default=str).encode())
        return ca.issue(dict(AUDIT, **fields))


def _stored(ca, seq):
    """The record as the ledger holds it: float decimals exactly as written."""
    with sqlite3.connect(ca.db_path) as c:
        row = c.execute("SELECT seq, app_id, issued_at, payload, prev_hash, hash, signature "
                        "FROM certificates WHERE seq = ?", (seq,)).fetchone()
    return {"seq": row[0], "app_id": row[1], "issued_at": row[2], "payload": json.loads(row[3]),
            "prev_hash": row[4], "hash": row[5], "signature": row[6]}


def test_the_old_encoding_really_differs_from_the_current_one(ca, monkeypatch):
    """Guard the premise: if these were equal the rest would prove nothing."""
    old = _issue_old(ca, monkeypatch, app_id="OLD")
    folded = certificate.signed_content(old["seq"], old["app_id"], old["issued_at"],
                                        old["payload"], old["prev_hash"])
    assert _sha256_hex(folded) != old["hash"]
    assert _sha256_hex(_legacy_signed_content(old["seq"], old["app_id"], old["issued_at"],
                                              old["payload"], old["prev_hash"])) == old["hash"]


# --------------------------------------------------------------- the reported fault
def test_a_ledger_written_before_the_change_still_verifies(ca, monkeypatch):
    for i in range(3):
        _issue_old(ca, monkeypatch, app_id=f"OLD{i}")
    report = verify_chain(ca.db_path)
    assert report["ok"], report["problems"]
    assert report["problems"] == [] and report["n_certificates"] == 3
    assert report["n_unverifiable"] == 0


def test_a_ledger_that_mixes_old_and_new_records_verifies(ca, monkeypatch):
    _issue_old(ca, monkeypatch, app_id="OLD1")
    _issue_old(ca, monkeypatch, app_id="OLD2")
    ca.issue(dict(AUDIT, app_id="NEW1"))
    ca.issue(dict(AUDIT, app_id="NEW2"))
    report = verify_chain(ca.db_path)
    assert report["ok"], report["problems"]
    assert report["n_certificates"] == 4


def test_the_chain_report_says_how_many_records_use_the_old_encoding(ca, monkeypatch):
    _issue_old(ca, monkeypatch, app_id="OLD1")
    ca.issue(dict(AUDIT, app_id="NEW1"))
    report = verify_chain(ca.db_path)
    assert report["n_legacy_encoding"] == 1
    assert any("before whole-number decimals were folded" in w for w in report["warnings"])
    assert verify_chain(CertificateAuthority(
        db_path=ca.db_path.replace("ledger.db", "fresh.db"),
        key_dir=ca.db_path.replace("ledger.db", "freshkeys")).db_path)["n_legacy_encoding"] == 0


def test_an_old_record_verifies_as_stored_by_every_entry_point(ca, monkeypatch):
    _issue_old(ca, monkeypatch, app_id="OLD")
    cert = _stored(ca, 1)
    res = verify_certificate(cert, certificate_pubkey(ca))
    assert res["ok"] and res["integrity"] == "intact"
    reg = registry_verify(cert, ca.db_path)
    assert reg["ok"] and reg["integrity"] == "intact" and reg["key_status"] == "active"
    assert any("before whole-number decimals were folded" in w for w in reg["warnings"])
    assert content_is_intact(cert)


def certificate_pubkey(ca):
    from cryptography.hazmat.primitives import serialization
    return ca._priv.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


def test_a_new_record_is_not_reported_as_old(ca):
    ca.issue(dict(AUDIT, app_id="NEW"))
    cert = _stored(ca, 1)
    reg = registry_verify(cert, ca.db_path)
    assert reg["ok"]
    assert not any("before whole-number decimals were folded" in w for w in reg["warnings"])


# --------------------------------------------------------------- it must not become lax
def test_tampering_with_an_old_record_is_still_caught(ca, monkeypatch):
    _issue_old(ca, monkeypatch, app_id="OLD")
    for field, value in [("final_decision", "approve"), ("controlling_clause", "X/1"),
                         ("ground", "credit_score")]:
        cert = _stored(ca, 1)
        cert["payload"][field] = value
        res = registry_verify(cert, ca.db_path)
        assert res["ok"] is False and res["integrity"] == "altered", field


def test_changing_a_decimal_VALUE_in_an_old_record_is_still_caught(ca, monkeypatch):
    """0.0 and 0 are one JSON value; 0.0 and 5.0 are not."""
    _issue_old(ca, monkeypatch, app_id="OLD")
    cert = _stored(ca, 1)
    cert["payload"]["landholding_hectares"] = 5.0
    assert registry_verify(cert, ca.db_path)["integrity"] == "altered"
    cert = _stored(ca, 1)
    cert["payload"]["margin"] = 80000.5
    assert registry_verify(cert, ca.db_path)["integrity"] == "altered"


def test_editing_an_old_ledger_row_still_breaks_the_chain(ca, monkeypatch):
    for i in range(3):
        _issue_old(ca, monkeypatch, app_id=f"OLD{i}")
    with sqlite3.connect(ca.db_path) as c:
        c.execute("UPDATE certificates SET payload = replace(payload, 'mandatory_review', 'approve') "
                  "WHERE seq = 2")
    broken = verify_chain(ca.db_path)
    assert not broken["ok"] and any("seq 2" in p for p in broken["problems"])


def test_a_hash_that_matches_the_old_encoding_still_needs_a_key_this_verifier_trusts(ca):
    """Accepting a second encoding must not open the forgery the key rule closed."""
    outsider = Ed25519PrivateKey.generate()
    f = {"seq": 99, "app_id": "FORGED", "issued_at": "2026-09-01T00:00:00+00:00",
         "payload": {"final_decision": "approve", "landholding_hectares": 0.0,
                     "issuer_key_id": "zzzzzzzzzzzz"},
         "prev_hash": "0" * 64}
    f["hash"] = _sha256_hex(_legacy_signed_content(f["seq"], f["app_id"], f["issued_at"],
                                                   f["payload"], f["prev_hash"]))
    f["signature"] = outsider.sign(bytes.fromhex(f["hash"])).hex()
    res = registry_verify(f, ca.db_path)
    assert res["ok"] is False and res["integrity"] != "intact"


def test_a_record_that_matches_neither_encoding_is_altered(ca):
    cert = ca.issue(dict(AUDIT, app_id="NEW"))
    cert = copy.deepcopy(cert)
    cert["payload"]["final_decision"] = "approve"
    assert not content_is_intact(cert)


# --------------------------------------------------------------- the one limit left
def test_an_old_record_whose_decimal_was_lost_in_transit_cannot_verify(ca, monkeypatch):
    """Known limit, pinned so it is not mistaken for a regression.

    An old record was hashed with "0.0" in it. If something re-serialises it through
    an implementation with one number type, the "0.0" becomes "0" and the original
    bytes are gone; no verifier can recover them. That is the very defect 25d61e2 fixed
    for new records. Old records verify wherever their decimals arrive as written:
    the ledger walk, the farmer's page and a direct API post of the stored JSON.
    """
    _issue_old(ca, monkeypatch, app_id="OLD")
    cert = _stored(ca, 1)
    cert["payload"]["landholding_hectares"] = 0
    assert registry_verify(cert, ca.db_path)["integrity"] == "altered"


def test_the_api_verifies_an_old_record_posted_as_stored(ca, monkeypatch):
    from fastapi.testclient import TestClient
    import src.api.main as api
    monkeypatch.setattr(api, "DEFAULT_DB", ca.db_path)
    _issue_old(ca, monkeypatch, app_id="OLD")
    body = TestClient(api.app).post("/api/verify", content=json.dumps(_stored(ca, 1)),
                                    headers={"content-type": "application/json"}).json()
    assert body["ok"] is True and body["integrity"] == "intact"
