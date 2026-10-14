"""KisanCert — verifiable compliance certificate (Layer 4).

Each audited decision is written to an append-only SQLite ledger as a certificate that
is (a) hash-chained (each record's hash covers the previous record's hash, git/
certificate-transparency style) and (b) Ed25519-signed by the issuing authority.
Altering any field of any past certificate breaks its hash and every subsequent link,
and invalidates the signature — so the certificate is tamper-evident and independently
verifiable (see verify.py).

Signing keys are dated, and for the same reason the instruments are
--------------------------------------------------------------------
A certificate is meant to be checked years after it was issued, by someone who
was not there when it was. That only works if the verifier can answer two
questions about the key that signed it: was this key the authority's key, and
was it still trustworthy on the day it signed? So the key registry has the
shape the instrument registry has — an identifier, a validity window, and a
status — and the key identifier is inside the signed payload, so it cannot be
swapped afterwards.

A revoked key does not make a certificate unreadable. It makes it *reportable*:
the signature still verifies, and the verifier says the key was revoked on a
given date and for a given reason, which is what a grievance officer needs to
know in order to decide how much the record is worth.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import threading
import uuid
from datetime import datetime, timezone

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

GENESIS_HASH = "0" * 64
#: Serialises issue(). It reads the last record, derives the next sequence number and
#: previous hash from it, then inserts. Two threads doing that at once read the same
#: last record, and the second INSERT fails on the primary key: measured on the live
#: API with 16 concurrent clients, 2 of 30 audits returned HTTP 500 (UNIQUE constraint
#: failed: certificates.seq). The key stopped the chain forking; the lock stops the
#: request failing. It does not touch what is hashed or signed. A second server
#: process on the same database is still protected only by the primary key.
_ISSUE_LOCK = threading.Lock()

DEFAULT_DB = "data/ledger.db"
KEY_DIR = "keys"
PRIV_KEY_PATH = os.path.join(KEY_DIR, "issuer_ed25519.pem")
PUB_KEY_PATH = os.path.join(KEY_DIR, "issuer_ed25519.pub")
MODEL_VERSION = "risk_xgb.v1"
RULEBASE_VERSION = "kcc_psl.v3"   # temporal registry + dated key registry

# Fields of the audit result that become the immutable certificate payload.
# The citation fields matter most: they let a farmer or a grievance officer look
# up the actual RBI instrument behind the decision.
#
# Three of these carry the honesty of the record rather than its content.
# `ground_source` and `ground_inferred` say whether the ground tested against
# the provision was the lender's own recorded reason or a guess read off a
# model, and `law_as_at` says which day's law was applied. A reader who cannot
# see any of those cannot tell how much the certificate is worth.
_PAYLOAD_FIELDS = [
    "final_decision", "bank_decision", "decision_source",
    "controlling_clause", "citation", "citation_date", "authority_weight",
    "source_status", "predicate", "observed", "threshold", "margin",
    "redressal_channel", "gated", "gate_rationale",
    "ground", "ground_source", "ground_inferred",
    "ground_supported", "ground_support_note", "recorded_reason_code",
    "decision_date", "law_as_at", "governing_clauses",
    "kcc_eligible", "kcc_scheme_loan", "psl_entitled", "collateral_free",
    "subvention_eligible", "small_or_marginal", "landholding_hectares",
    "effective_rate", "unlawful_denial", "violations", "model_top_driver",
]


def _normalise_numbers(obj):
    """Fold integral floats to int so the encoding does not depend on the
    producer's number type.

    JSON has one number type; Python has two. ``landholding_hectares`` is
    ``0.0`` for every landless applicant -- the case this system exists for --
    and Python encodes that as ``0.0`` while JavaScript encodes the same value
    as ``0``. So a verifier that re-serialised a certificate before submitting
    it, which is what every browser does, recomputed a different hash and was
    told the record had been *altered*. An untouched certificate reported as
    tampered with is the worst failure this layer has: it is an accusation, and
    it was wrong.

    The fix belongs here rather than in any one client, because the promise made
    about a certificate is that *anyone* can verify it, in any language. That is
    only true if the canonical form is the same in every language. RFC 8785 (the
    JSON Canonicalization Scheme) resolves it the same way.
    """
    if isinstance(obj, float) and obj.is_integer():
        return int(obj)
    if isinstance(obj, dict):
        return {k: _normalise_numbers(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_normalise_numbers(v) for v in obj]
    return obj


def canonical(obj) -> bytes:
    """Deterministic JSON encoding used for hashing/signing."""
    return json.dumps(_normalise_numbers(obj), sort_keys=True,
                      separators=(",", ":"), default=str).encode()


def canonical_legacy(obj) -> bytes:
    """The encoding used before whole-number decimals were folded (commit 25d61e2).

    Identical to `canonical` except that a float such as ``0.0`` is written as Python
    writes it, ``0.0``, not folded to ``0``. Nothing is signed this way any more. It
    exists so the verifier can still recognise records that were: a ledger written
    before the change holds landless-applicant certificates (``landholding_hectares``
    is ``0.0``) whose hashes were computed over these bytes. Only the verifier calls it.
    """
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode()


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def signed_content(seq: int, app_id: str, issued_at: str, payload: dict,
                   prev_hash: str) -> bytes:
    """The exact bytes covered by the hash + signature."""
    return canonical({
        "seq": seq, "app_id": app_id, "issued_at": issued_at,
        "payload": payload, "prev_hash": prev_hash,
    })


def signed_content_legacy(seq: int, app_id: str, issued_at: str, payload: dict,
                          prev_hash: str) -> bytes:
    """`signed_content` as it was before whole-number decimals were folded.

    For recognising old records only; new records are always signed over
    `signed_content`.
    """
    return canonical_legacy({
        "seq": seq, "app_id": app_id, "issued_at": issued_at,
        "payload": payload, "prev_hash": prev_hash,
    })


class CertificateAuthority:
    """Owns the signing keys and the append-only ledger."""

    def __init__(self, db_path: str = DEFAULT_DB, key_dir: str = KEY_DIR):
        self.db_path = db_path
        self.key_dir = key_dir
        os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
        os.makedirs(key_dir, exist_ok=True)
        self._init_db()
        self._key_id, self._priv = self._load_or_create_key()

    # -- key management -----------------------------------------------------
    def _key_path(self, key_id: str) -> str:
        return os.path.join(self.key_dir, f"issuer_{key_id}.pem")

    @property
    def _legacy_priv_path(self) -> str:
        return os.path.join(self.key_dir, "issuer_ed25519.pem")

    @property
    def _legacy_pub_path(self) -> str:
        return os.path.join(self.key_dir, "issuer_ed25519.pub")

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
            c.execute("""
                CREATE TABLE IF NOT EXISTS issuer_keys (
                    key_id TEXT PRIMARY KEY,
                    pubkey_hex TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    valid_from TEXT NOT NULL,
                    valid_until TEXT,
                    revoked_at TEXT,
                    revocation_reason TEXT
                )""")

    def _register_key(self, key_id: str, pubkey_hex: str) -> None:
        with sqlite3.connect(self.db_path) as c:
            c.execute(
                "INSERT OR IGNORE INTO issuer_keys "
                "(key_id, pubkey_hex, created_at, valid_from) VALUES (?,?,?,?)",
                (key_id, pubkey_hex, _now(), _now()))

    def _active_key_row(self) -> tuple | None:
        with sqlite3.connect(self.db_path) as c:
            return c.execute(
                "SELECT key_id, pubkey_hex FROM issuer_keys "
                "WHERE valid_until IS NULL AND revoked_at IS NULL "
                "ORDER BY created_at DESC LIMIT 1").fetchone()

    def _load_or_create_key(self) -> tuple[str, Ed25519PrivateKey]:
        row = self._active_key_row()
        if row:
            key_id = row[0]
            path = self._key_path(key_id)
            if os.path.exists(path):
                with open(path, "rb") as f:
                    return key_id, serialization.load_pem_private_key(
                        f.read(), password=None)

        # A ledger written before keys were dated carries the unnamed key file.
        # Adopt it under a derived identifier rather than orphaning its records.
        if os.path.exists(self._legacy_priv_path) and not row:
            with open(self._legacy_priv_path, "rb") as f:
                priv = serialization.load_pem_private_key(f.read(), password=None)
            key_id = "legacy"
            self._register_key(key_id, _pub_hex(priv))
            if not os.path.exists(self._key_path(key_id)):
                _write_key(priv, self._key_path(key_id))
            return key_id, priv

        return self._new_key()

    def _new_key(self) -> tuple[str, Ed25519PrivateKey]:
        priv = Ed25519PrivateKey.generate()
        key_id = uuid.uuid4().hex[:12]
        _write_key(priv, self._key_path(key_id))
        # Keep the unsuffixed pair too, so the existing tooling and the README
        # instructions keep working against the current key.
        _write_key(priv, self._legacy_priv_path)
        with open(self._legacy_pub_path, "wb") as f:
            f.write(priv.public_key().public_bytes(
                serialization.Encoding.PEM,
                serialization.PublicFormat.SubjectPublicKeyInfo))
        self._register_key(key_id, _pub_hex(priv))
        return key_id, priv

    @property
    def key_id(self) -> str:
        return self._key_id

    def public_key_hex(self) -> str:
        return _pub_hex(self._priv)

    def rotate_key(self, reason: str = "scheduled rotation") -> str:
        """Close the current key's validity window and start signing with a new one.

        Certificates already signed under the old key stay valid. The old key is
        closed rather than revoked, because rotation is not a statement that the
        key was ever compromised.
        """
        with sqlite3.connect(self.db_path) as c:
            c.execute("UPDATE issuer_keys SET valid_until = ?, "
                      "revocation_reason = COALESCE(revocation_reason, ?) "
                      "WHERE key_id = ? AND valid_until IS NULL",
                      (_now(), f"superseded: {reason}", self._key_id))
        self._key_id, self._priv = self._new_key()
        return self._key_id

    def revoke_key(self, key_id: str, reason: str) -> None:
        """Mark a key as no longer trustworthy, with the date and the reason.

        Revocation does not delete or invalidate anything. Every certificate
        signed under the key still verifies cryptographically; the verifier now
        reports that the key was revoked, so a reader can weigh the record
        accordingly. If the revoked key is the one in use, a new one is started.
        """
        with sqlite3.connect(self.db_path) as c:
            cur = c.execute(
                "UPDATE issuer_keys SET revoked_at = ?, revocation_reason = ?, "
                "valid_until = COALESCE(valid_until, ?) WHERE key_id = ?",
                (_now(), reason, _now(), key_id))
            if cur.rowcount == 0:
                raise KeyError(f"unknown key_id {key_id!r}")
        if key_id == self._key_id:
            self._key_id, self._priv = self._new_key()

    def key_registry(self) -> list[dict]:
        """Every issuing key, with its window and status."""
        with sqlite3.connect(self.db_path) as c:
            rows = c.execute(
                "SELECT key_id, pubkey_hex, created_at, valid_from, valid_until, "
                "revoked_at, revocation_reason FROM issuer_keys "
                "ORDER BY created_at ASC").fetchall()
        return [{"key_id": r[0], "pubkey_hex": r[1], "created_at": r[2],
                 "valid_from": r[3], "valid_until": r[4], "revoked_at": r[5],
                 "revocation_reason": r[6],
                 "status": ("revoked" if r[5] else
                            "superseded" if r[4] else "active")}
                for r in rows]

    # -- ledger -------------------------------------------------------------
    def _last(self) -> tuple[int, str]:
        with sqlite3.connect(self.db_path) as c:
            row = c.execute("SELECT seq, hash FROM certificates "
                            "ORDER BY seq DESC LIMIT 1").fetchone()
        return (row[0], row[1]) if row else (0, GENESIS_HASH)

    def get(self, seq: int) -> dict | None:
        """One certificate by sequence number, in the shape verify.py expects."""
        with sqlite3.connect(self.db_path) as c:
            row = c.execute(
                "SELECT seq, app_id, issued_at, payload, prev_hash, hash, signature "
                "FROM certificates WHERE seq = ?", (seq,)).fetchone()
        if not row:
            return None
        return {"seq": row[0], "app_id": row[1], "issued_at": row[2],
                "payload": json.loads(row[3]), "prev_hash": row[4],
                "hash": row[5], "signature": row[6]}

    def count(self) -> int:
        with sqlite3.connect(self.db_path) as c:
            return c.execute("SELECT COUNT(*) FROM certificates").fetchone()[0]

    # -- issue --------------------------------------------------------------
    def issue(self, audit: dict) -> dict:
        payload = {k: audit.get(k) for k in _PAYLOAD_FIELDS}
        payload["model_version"] = MODEL_VERSION
        payload["rulebase_version"] = RULEBASE_VERSION
        # The key identifier is inside the signed payload, so a certificate
        # cannot later be re-attributed to a different key.
        payload["issuer_key_id"] = self._key_id

        app_id = str(audit.get("app_id", "app"))
        with _ISSUE_LOCK:
            last_seq, prev_hash = self._last()
            seq = last_seq + 1
            issued_at = _now()

            content = signed_content(seq, app_id, issued_at, payload, prev_hash)
            cert_hash = _sha256_hex(content)
            signature = self._priv.sign(bytes.fromhex(cert_hash)).hex()

            with sqlite3.connect(self.db_path) as c:
                c.execute(
                    "INSERT INTO certificates VALUES (?,?,?,?,?,?,?)",
                    (seq, app_id, issued_at, json.dumps(payload), prev_hash,
                     cert_hash, signature),
                )

        return {
            "seq": seq, "app_id": app_id, "issued_at": issued_at, "payload": payload,
            "prev_hash": prev_hash, "hash": cert_hash, "signature": signature,
            "issuer_pubkey": self.public_key_hex(), "issuer_key_id": self._key_id,
        }


def _pub_hex(priv: Ed25519PrivateKey) -> str:
    return priv.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


def _write_key(priv: Ed25519PrivateKey, path: str) -> None:
    with open(path, "wb") as f:
        f.write(priv.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption()))
    os.chmod(path, 0o600)


if __name__ == "__main__":
    from src.pipeline import KisanCert
    kc = KisanCert()
    ca = CertificateAuthority()
    demo = {"occupation": "farmer", "kcc_registered": 1, "landholding_acres": 2.0,
            "crop": "paddy", "state": "Karnataka", "annual_income": 150000,
            "existing_emi": 1000, "loan_amount": 120000, "credit_score": 340,
            "prior_default": 0}
    audit = kc.audit(demo, app_id="KCC-CERT-DEMO").to_dict()
    cert = ca.issue(audit)
    print(json.dumps(cert, indent=2, default=str))
    print("\nkey registry:")
    for k in ca.key_registry():
        print(f"  {k['key_id']}  {k['status']:<11} {k['created_at']}")
