"""The verifier must never take its trust anchor from the certificate itself.

Before this was fixed, verify_certificate_against_registry() (and /api/verify, which
repeated the fallback) verified a certificate against the `issuer_pubkey` printed on
it whenever the registry did not know its key id. An outsider could therefore sign a
certificate with their own fresh key, put that key on it, and be told
ok=True, integrity="intact". A matching hash proves nothing against someone who can
recompute it, and a key carried by the certificate proves nothing about who holds it.
"""
import json
import sqlite3

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src.cert.certificate import CertificateAuthority, signed_content, _sha256_hex
from src.cert.verify import (verify_certificate, verify_certificate_against_registry as registry_verify,
                             verify_chain)

AUDIT = {
    "final_decision": "mandatory_review", "bank_decision": "deny",
    "decision_source": "lender_supplied", "controlling_clause": "KCC-MC/4",
    "citation": "Master Circular - Kisan Credit Card (KCC) Scheme",
    "citation_date": "2018-07-04", "authority_weight": "binding",
    "source_status": "verified", "gated": True, "ground": "landholding",
    "ground_source": "recorded_reason_code", "ground_inferred": False,
    "decision_date": "2026-09-01", "law_as_at": "2026-09-01",
    "unlawful_denial": True, "violations": [],
}


def _pub(priv):
    return priv.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


def _forge(priv, key_id="zzzzzzzzzzzz", seq=99, carry_key=True, decision="approve"):
    """A certificate an outsider can make with nothing but their own key."""
    f = {"seq": seq, "app_id": "FORGED", "issued_at": "2026-09-01T00:00:00+00:00",
         "payload": {"final_decision": decision, "issuer_key_id": key_id},
         "prev_hash": "0" * 64}
    f["hash"] = _sha256_hex(signed_content(f["seq"], f["app_id"], f["issued_at"],
                                           f["payload"], f["prev_hash"]))
    f["signature"] = priv.sign(bytes.fromhex(f["hash"])).hex()
    if carry_key:
        f["issuer_pubkey"] = _pub(priv)
    return f


@pytest.fixture
def ca(tmp_path):
    return CertificateAuthority(db_path=str(tmp_path / "ledger.db"),
                                key_dir=str(tmp_path / "keys"))


@pytest.fixture
def client(ca, monkeypatch):
    """The real /api/verify route, reading this test's ledger instead of data/ledger.db."""
    from fastapi.testclient import TestClient
    import src.api.main as api
    monkeypatch.setattr(api, "DEFAULT_DB", ca.db_path)
    return TestClient(api.app)


# ---------------------------------------------------------------- the forgery
def test_a_certificate_signed_with_the_outsiders_own_key_is_not_verified(ca):
    forged = _forge(Ed25519PrivateKey.generate())
    res = registry_verify(forged, ca.db_path)
    assert res["ok"] is False
    assert res["integrity"] != "intact"
    assert res["key_status"] == "unknown"
    assert any("UNVERIFIED" in r for r in res["reasons"])


def test_the_same_forgery_is_rejected_by_the_api(client):
    forged = _forge(Ed25519PrivateKey.generate())
    body = client.post("/api/verify", json=forged).json()
    assert body["ok"] is False
    assert body["integrity"] != "intact"
    assert body["key_status"] == "unknown"


def test_a_forgery_with_no_key_id_at_all_is_not_verified_either(ca):
    atk = Ed25519PrivateKey.generate()
    f = _forge(atk)
    f["payload"].pop("issuer_key_id")
    f["hash"] = _sha256_hex(signed_content(f["seq"], f["app_id"], f["issued_at"],
                                           f["payload"], f["prev_hash"]))
    f["signature"] = atk.sign(bytes.fromhex(f["hash"])).hex()     # valid under the carried key
    assert verify_certificate(f, f["issuer_pubkey"])["ok"]         # which is exactly the trap
    res = registry_verify(f, ca.db_path)
    assert res["ok"] is False and res["integrity"] != "intact"


def test_a_forgery_that_names_a_registered_key_is_still_rejected(ca):
    """Naming the real key id does not help: the signature is checked against the real key."""
    forged = _forge(Ed25519PrivateKey.generate(), key_id=ca.key_id)
    res = registry_verify(forged, ca.db_path)
    assert res["ok"] is False
    assert res["key_status"] == "active"


def test_a_genuine_record_edited_and_rehashed_by_a_forger_is_not_verified(ca):
    """The forger recomputes the hash (no key needed) and keeps the old signature."""
    cert = ca.issue(dict(AUDIT, app_id="G1"))
    forged = json.loads(json.dumps(cert))
    forged["payload"]["final_decision"] = "approve"
    forged["hash"] = _sha256_hex(signed_content(forged["seq"], forged["app_id"],
                                                forged["issued_at"], forged["payload"],
                                                forged["prev_hash"]))
    res = registry_verify(forged, ca.db_path)
    assert res["ok"] is False and res["integrity"] != "intact"


# ------------------------------------------------- what must keep working
def test_a_certificate_this_ledger_issued_still_verifies(ca):
    cert = ca.issue(dict(AUDIT, app_id="OK1"))
    res = registry_verify(cert, ca.db_path)
    assert res["ok"] and res["integrity"] == "intact" and res["key_status"] == "active"


def test_the_console_buttons_still_say_valid_then_altered(ca, client):
    """Verify posts the certificate as issued; Tamper posts a copy with the decision flipped."""
    cert = ca.issue(dict(AUDIT, app_id="CONSOLE"))
    ok = client.post("/api/verify", json=cert).json()
    assert ok["ok"] is True and ok["integrity"] == "intact"

    tampered = json.loads(json.dumps(cert))
    tampered["payload"]["final_decision"] = "approve"
    bad = client.post("/api/verify", json=tampered).json()
    assert bad["ok"] is False and bad["integrity"] == "altered"


def test_a_rotated_or_revoked_key_still_verifies_with_a_warning(ca):
    old = ca.issue(dict(AUDIT, app_id="R1"))
    ca.rotate_key("scheduled")
    assert registry_verify(old, ca.db_path)["key_status"] == "superseded"
    assert registry_verify(old, ca.db_path)["ok"]


def test_a_record_that_predates_the_registry_verifies_against_a_key_this_ledger_holds(ca):
    cert = ca.issue(dict(AUDIT, app_id="OLD"))
    # rebuild it as a pre-registry record: no key id in the signed payload
    payload = {k: v for k, v in cert["payload"].items() if k != "issuer_key_id"}
    h = _sha256_hex(signed_content(cert["seq"], cert["app_id"], cert["issued_at"],
                                   payload, cert["prev_hash"]))
    old = dict(cert, payload=payload, hash=h)
    old.pop("issuer_pubkey"); old.pop("issuer_key_id")
    old["signature"] = ca._priv.sign(bytes.fromhex(h)).hex()
    res = registry_verify(old, ca.db_path)
    assert res["ok"] and res["key_status"] == "pre-registry"


def test_verify_chain_behaves_as_before(ca):
    for i in range(3):
        ca.issue(dict(AUDIT, app_id=f"C{i}"))
    report = verify_chain(ca.db_path)
    assert report["ok"] and report["n_certificates"] == 3 and report["n_unverifiable"] == 0
    with sqlite3.connect(ca.db_path) as c:
        c.execute("UPDATE certificates SET payload = replace(payload, 'mandatory_review', 'approve') WHERE seq = 2")
    broken = verify_chain(ca.db_path)
    assert not broken["ok"] and any("seq 2" in p for p in broken["problems"])


# ----------------------------------------------------------- the pinned-key path
def test_a_pinned_public_key_lets_a_foreign_certificate_be_verified_offline(ca, tmp_path):
    other = CertificateAuthority(db_path=str(tmp_path / "other.db"),
                                 key_dir=str(tmp_path / "otherkeys"))
    cert = other.issue(dict(AUDIT, app_id="FOREIGN"))
    # unknown to `ca`'s registry, and the certificate carries its own key: not trusted...
    assert registry_verify(cert, ca.db_path)["ok"] is False
    # ...but verifies once the reader supplies the public key they obtained out of band
    res = registry_verify(cert, ca.db_path, pinned_pubkey_hex=other.public_key_hex())
    assert res["ok"] and res["integrity"] == "intact" and res["key_status"] == "pinned"


def test_a_pinned_key_that_is_not_the_signers_does_not_verify(ca, tmp_path):
    other = CertificateAuthority(db_path=str(tmp_path / "other.db"),
                                 key_dir=str(tmp_path / "otherkeys"))
    cert = other.issue(dict(AUDIT, app_id="FOREIGN2"))
    res = registry_verify(cert, ca.db_path, pinned_pubkey_hex=_pub(Ed25519PrivateKey.generate()))
    assert res["ok"] is False


def test_the_api_accepts_a_pinned_key_and_rejects_a_malformed_one(ca, client, tmp_path):
    other = CertificateAuthority(db_path=str(tmp_path / "other.db"),
                                 key_dir=str(tmp_path / "otherkeys"))
    cert = other.issue(dict(AUDIT, app_id="FOREIGN3"))
    assert client.post("/api/verify", json=cert).json()["ok"] is False
    good = client.post(f"/api/verify?pinned_pubkey={other.public_key_hex()}", json=cert).json()
    assert good["ok"] and good["key_status"] == "pinned"
    assert client.post("/api/verify?pinned_pubkey=nothex", json=cert).status_code == 422
    assert client.post("/api/verify?pinned_pubkey=abcd", json=cert).status_code == 422


def test_a_pinned_key_must_be_32_bytes_of_hex(ca):
    cert = ca.issue(dict(AUDIT, app_id="PIN"))
    for bad in ("zz", "abcd", "00" * 31, "00" * 33):
        with pytest.raises(ValueError):
            registry_verify(cert, ca.db_path, pinned_pubkey_hex=bad)


# ---------------------------------------------------------------- the wording
def test_the_unverified_state_does_not_claim_nothing_was_altered(ca, tmp_path):
    """A forger who lacks the key also lands in 'hash matches, signature does not verify'."""
    forged = _forge(Ed25519PrivateKey.generate())
    res = registry_verify(forged, ca.db_path)
    text = " ".join(res["reasons"] + res["warnings"]).lower()
    assert "nothing was altered" not in text
    assert "not altered" not in text.replace("does not show the record is unaltered", "")
    assert "unverified" in text

    # the same for a chain of records whose key is gone
    stranger = CertificateAuthority(db_path=str(tmp_path / "s.db"), key_dir=str(tmp_path / "sk"))
    for i in range(2):
        stranger.issue(dict(AUDIT, app_id=f"S{i}"))
    with sqlite3.connect(stranger.db_path) as c:
        c.execute("DELETE FROM issuer_keys")
    import shutil; shutil.rmtree(tmp_path / "sk")
    report = verify_chain(stranger.db_path, pubkey_hex=None)
    assert report["n_unverifiable"] == 2 and report["ok"]
    joined = " ".join(report["warnings"]).lower()
    assert "nothing was altered" not in joined and "simply not available" not in joined
    assert "unverified" in joined


def test_verify_certificate_with_a_wrong_key_is_unverified_not_intact(ca, tmp_path):
    cert = ca.issue(dict(AUDIT, app_id="W1"))
    res = verify_certificate(cert, _pub(Ed25519PrivateKey.generate()))
    assert res["ok"] is False and res["integrity"] == "unattributable"
