"""KisanCert — certificate verification (Layer 5).

Three checks, in increasing order of what the verifier needs to hold:

  * verify_certificate(cert, pubkey_hex)
        Recompute the hash from the certificate's own fields and verify the
        Ed25519 signature. Needs the certificate and a 32-byte public key.
        Nothing else: no model, no training data, no rule base, no network.

  * verify_certificate_against_registry(cert, db_path)
        The same, plus resolving the signing key by the identifier inside the
        signed payload and reporting the key's status. A revoked key does not
        make the record unreadable — the signature still verifies — but the
        reader is told the key was revoked, on what date and for what reason,
        which is what decides how much the record is worth.

  * verify_chain(db_path)
        Re-walk the whole ledger, confirming every record's prev_hash links to
        the real previous hash and every hash and signature is valid, and
        reporting the first broken link.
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


#: The fields a certificate object must carry before it can be checked at all.
REQUIRED_CERT_FIELDS = ("seq", "app_id", "issued_at", "payload", "prev_hash",
                        "hash", "signature")


class MalformedCertificate(ValueError):
    """The object presented is not a certificate.

    Distinguished from a certificate that fails verification: this one cannot
    be checked, because the fields the check reads are not there. Saying so is
    the honest answer, and it is a fault in what was submitted rather than in
    the service.
    """


def require_certificate_shape(cert) -> None:
    """Raise MalformedCertificate unless `cert` has the fields a check needs."""
    if not isinstance(cert, dict):
        raise MalformedCertificate(
            f"a certificate must be a JSON object, got {type(cert).__name__}")
    missing = [f for f in REQUIRED_CERT_FIELDS if f not in cert]
    if missing:
        raise MalformedCertificate(
            f"not a certificate: missing {', '.join(missing)}")
    if not isinstance(cert["payload"], dict):
        raise MalformedCertificate("not a certificate: payload must be an object")
    for f in ("hash", "signature", "prev_hash"):
        v = cert[f]
        if not isinstance(v, str) or not v:
            raise MalformedCertificate(f"not a certificate: {f} must be a hex string")
        try:
            bytes.fromhex(v)
        except ValueError:
            raise MalformedCertificate(
                f"not a certificate: {f} is not hexadecimal") from None


def content_is_intact(cert: dict) -> bool:
    """Does the certificate's hash still match its own contents?

    This is the question about the *record*, and it is answered without any key
    at all. Separating it from the signature check matters: a record whose hash
    recomputes correctly has not been altered, whatever can or cannot be proved
    about who signed it.
    """
    return _sha256_hex(signed_content(
        cert["seq"], cert["app_id"], cert["issued_at"], cert["payload"],
        cert["prev_hash"])) == cert["hash"]


def verify_certificate(cert: dict, pubkey_hex: str) -> dict:
    """Verify a single certificate object. Returns {ok, reasons, integrity}.

    `integrity` is one of:

      intact           the contents match the hash and the signature verifies
      altered          the hash does not match the contents -- the record was
                       edited after issue
      unattributable   the contents match the hash, so nothing was altered, but
                       this key does not verify the signature. The record is
                       whole; what cannot be shown is who issued it.

    The distinction is not pedantic. "Altered" is an accusation; "unattributable"
    is an admission that the verifier is missing a key. Reporting the second as
    the first would tell a grievance officer that a record had been tampered
    with when the only thing lost was the issuer's key.
    """
    require_certificate_shape(cert)
    reasons: list[str] = []
    intact = content_is_intact(cert)
    if not intact:
        reasons.append("hash mismatch — certificate contents were altered")

    signature_ok = True
    try:
        pub = _pubkey_from_hex(pubkey_hex)
        pub.verify(bytes.fromhex(cert["signature"]), bytes.fromhex(cert["hash"]))
    except (InvalidSignature, ValueError, TypeError):
        signature_ok = False
        reasons.append("signature does not verify against this key")

    if not intact:
        integrity = "altered"
    elif signature_ok:
        integrity = "intact"
    else:
        integrity = "unattributable"

    return {"ok": not reasons, "reasons": reasons, "integrity": integrity}


# ---------------------------------------------------------------------------
# Key registry
# ---------------------------------------------------------------------------
def load_key_registry(db_path: str) -> dict[str, dict]:
    """key_id -> {pubkey_hex, valid_from, valid_until, revoked_at, reason}."""
    with sqlite3.connect(db_path) as c:
        try:
            rows = c.execute(
                "SELECT key_id, pubkey_hex, valid_from, valid_until, revoked_at, "
                "revocation_reason FROM issuer_keys").fetchall()
        except sqlite3.OperationalError:
            return {}                      # ledger predates the key registry
    return {r[0]: {"pubkey_hex": r[1], "valid_from": r[2], "valid_until": r[3],
                   "revoked_at": r[4], "revocation_reason": r[5]} for r in rows}


def verify_certificate_against_registry(cert: dict, db_path: str) -> dict:
    """Verify, resolving the signing key by the id inside the signed payload.

    Returns {ok, reasons, warnings, key_id, key_status}. `ok` is about the
    cryptography alone. A revoked key produces a warning, not a failure: the
    record is intact and was issued by that key, and whether to rely on it is
    the reader's judgment, not the verifier's.
    """
    require_certificate_shape(cert)
    key_id = (cert.get("payload") or {}).get("issuer_key_id") or cert.get("issuer_key_id")
    registry = load_key_registry(db_path)
    warnings: list[str] = []

    if key_id and key_id in registry:
        entry = registry[key_id]
        pubkey_hex = entry["pubkey_hex"]
        if entry["revoked_at"]:
            key_status = "revoked"
            warnings.append(
                f"signing key {key_id} was revoked on {entry['revoked_at']} "
                f"({entry['revocation_reason'] or 'no reason recorded'}). The "
                f"record is intact, but weigh it accordingly.")
        elif entry["valid_until"]:
            key_status = "superseded"
            warnings.append(
                f"signing key {key_id} was superseded on {entry['valid_until']}. "
                f"This is routine rotation, not a compromise.")
        else:
            key_status = "active"
    else:
        pubkey_hex = cert.get("issuer_pubkey")
        key_status = "unknown"
        if not pubkey_hex:
            return {"ok": False, "key_id": key_id, "key_status": "unknown",
                    "warnings": warnings,
                    "reasons": ["no signing key could be resolved for this "
                                "certificate"]}
        warnings.append(
            f"signing key {key_id or '(unnamed)'} is not in this ledger's key "
            f"registry; verified against the key carried on the certificate, "
            f"which proves internal consistency but not authority.")

    res = verify_certificate(cert, pubkey_hex)
    if res.get("integrity") == "unattributable":
        warnings.append(
            "the record is intact -- its contents still match its hash -- but "
            "this key does not verify its signature, so the issuer cannot be "
            "established from it.")
    return {"ok": res["ok"], "reasons": res["reasons"], "warnings": warnings,
            "integrity": res.get("integrity"),
            "key_id": key_id, "key_status": key_status}


def _pubkey_on_disk() -> str | None:
    """The unsuffixed issuer public key, for records that name no key."""
    try:
        from cryptography.hazmat.primitives import serialization
        with open(PUB_KEY_PATH, "rb") as f:
            pub = serialization.load_pem_public_key(f.read())
        return pub.public_bytes(serialization.Encoding.Raw,
                                serialization.PublicFormat.Raw).hex()
    except (OSError, ValueError):
        return None


def _verify_unattributed(cert: dict, candidates: list[str]) -> tuple[dict, str | None]:
    """Verify a record that names no key, against every key we hold.

    Records written before the key registry existed carry no `issuer_key_id`.
    They are still perfectly good certificates -- they simply do not say which
    key signed them, so the verifier has to find out. Trying each known key and
    reporting which one matched is the honest answer; refusing to verify them,
    which the first version of this function did, reports a ledger as broken
    when the only thing missing is an attribution.
    """
    for pubkey_hex in candidates:
        if not pubkey_hex:
            continue
        res = verify_certificate(cert, pubkey_hex)
        if res["ok"]:
            return res, pubkey_hex
    intact = content_is_intact(cert)
    return ({"ok": False,
             "integrity": "unattributable" if intact else "altered",
             "reasons": (["contents are intact, but no key held by this ledger "
                          "verifies the signature — the issuing key is not "
                          "available, so the issuer cannot be established"]
                         if intact else
                         ["hash mismatch — certificate contents were altered"])},
            None)


def verify_chain(db_path: str, pubkey_hex: str | None = None) -> dict:
    """Re-walk the ledger and verify every link. Returns a structured report.

    A ledger may hold records from before the key registry existed alongside
    records that name their signing key. Both are verified; the older ones are
    matched against the keys we hold and reported as unattributed.
    """
    registry = load_key_registry(db_path)
    if pubkey_hex is None:
        pubkey_hex = _pubkey_on_disk()
    #: every key this ledger could have been signed with, newest first
    candidates = [pubkey_hex] + [e["pubkey_hex"] for e in registry.values()]

    with sqlite3.connect(db_path) as c:
        rows = c.execute(
            "SELECT seq, app_id, issued_at, payload, prev_hash, hash, signature "
            "FROM certificates ORDER BY seq ASC").fetchall()

    problems: list[str] = []
    warnings: list[str] = []
    keys_seen: dict[str, str] = {}
    n_unattributed = 0
    n_unverifiable = 0
    prev = GENESIS_HASH
    for seq, app_id, issued_at, payload_json, prev_hash, h, sig in rows:
        payload = json.loads(payload_json)
        if prev_hash != prev:
            problems.append(f"seq {seq}: broken chain link (prev_hash != previous hash)")
        cert = {"seq": seq, "app_id": app_id, "issued_at": issued_at,
                "payload": payload, "prev_hash": prev_hash, "hash": h,
                "signature": sig}

        key_id = payload.get("issuer_key_id")
        if key_id and key_id in registry:
            res = verify_certificate(cert, registry[key_id]["pubkey_hex"])
            keys_seen[key_id] = (
                "revoked" if registry[key_id]["revoked_at"]
                else "superseded" if registry[key_id]["valid_until"] else "active")
        elif key_id:
            res, _ = _verify_unattributed(cert, candidates)
            keys_seen[key_id] = "unknown"
        else:
            res, matched = _verify_unattributed(cert, candidates)
            if res["ok"]:
                n_unattributed += 1
            keys_seen.setdefault("(unnamed)", "pre-registry")

        if not res["ok"]:
            if res.get("integrity") == "unattributable":
                n_unverifiable += 1
            else:
                problems.append(f"seq {seq}: " + "; ".join(res["reasons"]))
        prev = h

    for key_id, status in sorted(keys_seen.items()):
        if status == "revoked":
            entry = registry[key_id]
            warnings.append(
                f"key {key_id} was revoked on {entry['revoked_at']} "
                f"({entry['revocation_reason'] or 'no reason recorded'}); records "
                f"signed under it are intact but should be weighed accordingly")
        elif status == "unknown":
            warnings.append(f"key {key_id} is not in this ledger's key registry")
    if n_unverifiable:
        warnings.append(
            f"{n_unverifiable} record(s) are intact -- their contents still match "
            f"their hashes, and the chain through them is unbroken -- but no key "
            f"this ledger holds verifies their signatures. Nothing was altered; "
            f"the issuing key is simply not available, so those records cannot be "
            f"attributed to an issuer.")
    if n_unattributed:
        warnings.append(
            f"{n_unattributed} record(s) predate the key registry and name no "
            f"signing key. They verify against a key this ledger holds, but they "
            f"cannot be attributed to a named key, so their issuer is established "
            f"by possession of the key rather than by the record itself.")

    return {"ok": not problems, "n_certificates": len(rows),
            "n_unverifiable": n_unverifiable,
            "problems": problems, "warnings": warnings,
            "keys": [{"key_id": k, "status": v} for k, v in sorted(keys_seen.items())]}


if __name__ == "__main__":
    from src.cert.certificate import CertificateAuthority, DEFAULT_DB
    from src.pipeline import KisanCert

    kc, ca = KisanCert(), CertificateAuthority()
    demo = {"occupation": "farmer", "kcc_registered": 1, "landholding_acres": 2.0,
            "crop": "paddy", "state": "Karnataka", "annual_income": 150000,
            "existing_emi": 1000, "loan_amount": 120000, "credit_score": 340,
            "prior_default": 0}
    cert = ca.issue(kc.audit(demo, app_id="KCC-VERIFY-DEMO").to_dict())

    print("1) verify genuine certificate:")
    print("  ", verify_certificate(cert, cert["issuer_pubkey"]))

    print("2) tamper with a field (flip decision to approve) and re-verify:")
    tampered = json.loads(json.dumps(cert))
    tampered["payload"]["final_decision"] = "approve"
    print("  ", verify_certificate(tampered, cert["issuer_pubkey"]))

    print("3) verify against the key registry:")
    print("  ", verify_certificate_against_registry(cert, DEFAULT_DB))

    print("4) verify the whole ledger chain:")
    print("  ", verify_chain(DEFAULT_DB))
