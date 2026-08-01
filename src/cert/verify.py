"""KisanCert — certificate verification (Layer 5).

Two independent checks:
  * verify_certificate(cert, pubkey_hex): recompute the hash from the certificate's
    own fields and verify the Ed25519 signature. Detects any single-field tamper.
  * verify_chain(db_path): re-walk the whole ledger, confirming every record's
    prev_hash links to the real previous hash and every hash/signature is valid.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from src.cert.certificate import GENESIS_HASH, signed_content, PUB_KEY_PATH


def _pubkey_from_hex(pubkey_hex: str) -> Ed25519PublicKey:
    return Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubkey_hex))


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_certificate(cert: dict, pubkey_hex: str) -> dict:
    """Verify a single certificate object. Returns {ok, reasons}."""
    reasons: list[str] = []

    recomputed = _sha256_hex(signed_content(
        cert["seq"], cert["app_id"], cert["issued_at"], cert["payload"], cert["prev_hash"]))
    if recomputed != cert["hash"]:
        reasons.append("hash mismatch — certificate contents were altered")

    try:
        pub = _pubkey_from_hex(pubkey_hex)
        pub.verify(bytes.fromhex(cert["signature"]), bytes.fromhex(cert["hash"]))
    except (InvalidSignature, ValueError):
        reasons.append("invalid signature — not issued by the trusted authority")

    return {"ok": not reasons, "reasons": reasons}


def verify_chain(db_path: str, pubkey_hex: str | None = None) -> dict:
    """Re-walk the ledger and verify every link. Returns a structured report."""
    if pubkey_hex is None:
        # load the authority public key (raw) from PEM
        from cryptography.hazmat.primitives import serialization
        with open(PUB_KEY_PATH, "rb") as f:
            pub = serialization.load_pem_public_key(f.read())
        pubkey_hex = pub.public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()

    with sqlite3.connect(db_path) as c:
        rows = c.execute(
            "SELECT seq, app_id, issued_at, payload, prev_hash, hash, signature "
            "FROM certificates ORDER BY seq ASC").fetchall()

    problems: list[str] = []
    prev = GENESIS_HASH
    for seq, app_id, issued_at, payload_json, prev_hash, h, sig in rows:
        payload = json.loads(payload_json)
        if prev_hash != prev:
            problems.append(f"seq {seq}: broken chain link (prev_hash != previous hash)")
        cert = {"seq": seq, "app_id": app_id, "issued_at": issued_at,
                "payload": payload, "prev_hash": prev_hash, "hash": h, "signature": sig}
        res = verify_certificate(cert, pubkey_hex)
        if not res["ok"]:
            problems.append(f"seq {seq}: " + "; ".join(res["reasons"]))
        prev = h

    return {"ok": not problems, "n_certificates": len(rows), "problems": problems}


if __name__ == "__main__":
    from src.cert.certificate import CertificateAuthority, DEFAULT_DB
    from src.pipeline import KisanCert

    kc, ca = KisanCert(), CertificateAuthority()
    demo = {"occupation": "farmer", "kcc_registered": 1, "landholding_acres": 2.0,
            "crop": "paddy", "state": "Karnataka", "annual_income": 150000,
            "existing_emi": 1000, "loan_amount": 120000, "credit_score": 340, "prior_default": 0}
    cert = ca.issue(kc.audit(demo, app_id="KCC-VERIFY-DEMO").to_dict())

    print("1) verify genuine certificate:")
    print("  ", verify_certificate(cert, cert["issuer_pubkey"]))

    print("2) tamper with a field (flip decision to approve) and re-verify:")
    tampered = json.loads(json.dumps(cert))
    tampered["payload"]["final_decision"] = "approve"
    print("  ", verify_certificate(tampered, cert["issuer_pubkey"]))

    print("3) verify the whole ledger chain:")
    print("  ", verify_chain(DEFAULT_DB))
