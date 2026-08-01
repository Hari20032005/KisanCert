"""KisanCert — verifiable compliance certificate (Layer 4).

Each audited decision is written to an append-only SQLite ledger as a certificate that
is (a) hash-chained (each record's hash covers the previous record's hash, git/
certificate-transparency style) and (b) Ed25519-signed by the issuing authority.
Altering any field of any past certificate breaks its hash and every subsequent link,
and invalidates the signature — so the certificate is tamper-evident and independently
verifiable (see verify.py).
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from datetime import datetime, timezone

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey, Ed25519PublicKey,
)
from cryptography.hazmat.primitives import serialization

GENESIS_HASH = "0" * 64
DEFAULT_DB = "data/ledger.db"
KEY_DIR = "keys"
PRIV_KEY_PATH = os.path.join(KEY_DIR, "issuer_ed25519.pem")
PUB_KEY_PATH = os.path.join(KEY_DIR, "issuer_ed25519.pub")
MODEL_VERSION = "risk_xgb.v1"

# Fields of the audit result that become the immutable certificate payload.
# The citation fields matter most: they let a farmer or a grievance officer look
# up the actual RBI instrument behind the decision.
_PAYLOAD_FIELDS = [
    "final_decision", "bank_decision", "controlling_clause", "citation",
    "citation_date", "authority_weight", "predicate", "observed", "threshold",
    "margin", "redressal_channel", "gated", "kcc_eligible", "psl_entitled",
    "collateral_free", "subvention_eligible", "effective_rate",
    "unlawful_denial", "violations", "model_top_driver",
]


def canonical(obj) -> bytes:
    """Deterministic JSON encoding used for hashing/signing."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode()


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def signed_content(seq: int, app_id: str, issued_at: str, payload: dict, prev_hash: str) -> bytes:
    """The exact bytes covered by the hash + signature."""
    return canonical({
        "seq": seq, "app_id": app_id, "issued_at": issued_at,
        "payload": payload, "prev_hash": prev_hash,
    })


class CertificateAuthority:
    """Owns the signing key and the append-only ledger."""

    def __init__(self, db_path: str = DEFAULT_DB, key_dir: str = KEY_DIR):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
        os.makedirs(key_dir, exist_ok=True)
        self._priv = self._load_or_create_key()
        self._init_db()

    # -- key management -----------------------------------------------------
    def _load_or_create_key(self) -> Ed25519PrivateKey:
        if os.path.exists(PRIV_KEY_PATH):
            with open(PRIV_KEY_PATH, "rb") as f:
                return serialization.load_pem_private_key(f.read(), password=None)
        priv = Ed25519PrivateKey.generate()
        with open(PRIV_KEY_PATH, "wb") as f:
            f.write(priv.private_bytes(
                serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption()))
        with open(PUB_KEY_PATH, "wb") as f:
            f.write(priv.public_key().public_bytes(
                serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
        return priv

    def public_key_hex(self) -> str:
        raw = self._priv.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        return raw.hex()

    # -- ledger -------------------------------------------------------------
    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as c:
            c.execute("""
                CREATE TABLE IF NOT EXISTS certificates (
                    seq INTEGER PRIMARY KEY,
                    app_id TEXT NOT NULL,
                    issued_at TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    prev_hash TEXT NOT NULL,
                    hash TEXT NOT NULL,
                    signature TEXT NOT NULL
                )""")

    def _last(self) -> tuple[int, str]:
        with sqlite3.connect(self.db_path) as c:
            row = c.execute("SELECT seq, hash FROM certificates ORDER BY seq DESC LIMIT 1").fetchone()
        return (row[0], row[1]) if row else (0, GENESIS_HASH)

    # -- issue --------------------------------------------------------------
    def issue(self, audit: dict) -> dict:
        payload = {k: audit.get(k) for k in _PAYLOAD_FIELDS}
        payload["model_version"] = MODEL_VERSION

        last_seq, prev_hash = self._last()
        seq = last_seq + 1
        app_id = str(audit.get("app_id", "app"))
        issued_at = datetime.now(timezone.utc).isoformat()

        content = signed_content(seq, app_id, issued_at, payload, prev_hash)
        cert_hash = _sha256_hex(content)
        signature = self._priv.sign(bytes.fromhex(cert_hash)).hex()

        with sqlite3.connect(self.db_path) as c:
            c.execute(
                "INSERT INTO certificates VALUES (?,?,?,?,?,?,?)",
                (seq, app_id, issued_at, json.dumps(payload), prev_hash, cert_hash, signature),
            )

        return {
            "seq": seq, "app_id": app_id, "issued_at": issued_at, "payload": payload,
            "prev_hash": prev_hash, "hash": cert_hash, "signature": signature,
            "issuer_pubkey": self.public_key_hex(),
        }


if __name__ == "__main__":
    from src.pipeline import KisanCert
    kc = KisanCert()
    ca = CertificateAuthority()
    demo = {"occupation": "farmer", "kcc_registered": 1, "landholding_acres": 2.0,
            "crop": "paddy", "state": "Karnataka", "annual_income": 150000,
            "existing_emi": 1000, "loan_amount": 120000, "credit_score": 340, "prior_default": 0}
    audit = kc.audit(demo, app_id="KCC-CERT-DEMO").to_dict()
    cert = ca.issue(audit)
    print(json.dumps(cert, indent=2, default=str))
