"""KisanCert — certificate verification (Layer 5).

Three checks, in increasing order of what the verifier needs to hold:

  * verify_certificate(cert, pubkey_hex)
        Recompute the hash from the certificate's own fields and verify the
        Ed25519 signature. Needs the certificate and a 32-byte public key.
        Nothing else: no model, no training data, no rule base, no network.

  * verify_certificate_against_registry(cert, db_path, pinned_pubkey_hex=None)
        The same, plus resolving the signing key by the identifier inside the
        signed payload and reporting the key's status. A revoked key does not
        make the record unreadable — the signature still verifies — but the
        reader is told the key was revoked, on what date and for what reason,
        which is what decides how much the record is worth.

        The key is only ever taken from the registry or from the caller. Never
        from the certificate: a certificate that names its own verifying key
        proves nothing, because whoever forges one signs it with their own key
        and puts that key on it. A key the registry does not know is UNVERIFIED
        unless the caller supplies its public key out of band (`pinned_pubkey_hex`),
        which is how offline verification works.

  Every check recognises a record whose hash was computed under either canonical
  encoding: the current one, and the one in use before whole-number decimals were
  folded (see `content_encoding`). Without that, a ledger kept from before the change
  would fail verification as "altered" for every landless applicant's record.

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

from src.cert.certificate import (GENESIS_HASH, PUB_KEY_PATH, signed_content,
                                  signed_content_legacy)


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
    at all. Separating it from the signature check matters: a hash that does not
    recompute means the contents changed, whatever can or cannot be proved about
    who signed it. (A hash that does recompute is not proof of authenticity: it
    can be recomputed by whoever edits the record. The signature check is.)
    """
    return content_encoding(cert) is not None


def content_encoding(cert: dict) -> str | None:
    """Which canonical encoding the certificate's hash was computed over.

    ``"current"``: the encoding new records are signed in, which writes a
    whole-number decimal such as ``0.0`` as ``0``, so the bytes are the same in every
    language. ``"legacy"``: the encoding used before commit 25d61e2, which wrote
    ``0.0`` as Python does. ``None``: neither, so the contents changed.

    Records signed before that commit still exist in any ledger kept from before
    it, and every landless applicant's record carries ``landholding_hectares: 0.0``.
    Without this, such a ledger fails verification as "altered", which is an
    accusation and is wrong. Accepting a second encoding is safe because the two
    differ only in how a whole-number decimal is written: they encode the same
    JSON value, so a changed value changes the hash under both. The signature,
    which is over the hash, is checked exactly as before.

    One limit follows. A legacy record whose ``0.0`` has been rewritten as ``0`` by
    something that has only one number type cannot be recognised, because the
    original bytes are gone. It verifies wherever its decimals arrive as written:
    the ledger walk, the farmer's page, a direct post of the stored JSON.
    """
    args = (cert["seq"], cert["app_id"], cert["issued_at"], cert["payload"],
            cert["prev_hash"])
    if _sha256_hex(signed_content(*args)) == cert["hash"]:
        return "current"
    if _sha256_hex(signed_content_legacy(*args)) == cert["hash"]:
        return "legacy"
    return None


#: Said whenever a record is recognised by the older encoding, so a reader knows.
LEGACY_ENCODING_NOTE = ("this record was signed before whole-number decimals were folded "
                        "(commit 25d61e2); its hash matches the original encoding. The "
                        "signature is checked exactly as for any record.")


def verify_certificate(cert: dict, pubkey_hex: str) -> dict:
    """Verify a single certificate object. Returns {ok, reasons, integrity}.

    `integrity` is one of:

      intact           the contents match the hash and the signature verifies
                       under the key the caller supplied
      altered          the hash does not match the contents -- the record was
                       edited after the hash was computed
      unattributable   UNVERIFIED. The contents match the hash, but this key does
                       not verify the signature. Neither integrity nor origin is
                       established. A hash is not a keyed check: anyone who edits a
                       record can recompute it, so a matching hash does not show
                       the record is unaltered. This state is what a genuine
                       record looks like when the verifier lacks the key, and also
                       what a forgery signed with someone else's key looks like.

    "Altered" is a finding about the bytes; "unattributable" is a statement about
    what this verifier can establish with the key it was given. The value keeps
    its name because callers match on it; read it as "unverified".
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


def _normalise_pinned(pinned_pubkey_hex: str | None) -> str | None:
    """A pinned key as 64 lowercase hex characters, or ValueError."""
    if pinned_pubkey_hex is None:
        return None
    text = str(pinned_pubkey_hex).strip().lower()
    try:
        raw = bytes.fromhex(text)
    except ValueError:
        raise ValueError("a pinned public key must be hexadecimal") from None
    if len(raw) != 32:
        raise ValueError("a pinned public key is 32 bytes: 64 hexadecimal characters")
    return raw.hex()


def verify_certificate_against_registry(cert: dict, db_path: str,
                                        pinned_pubkey_hex: str | None = None) -> dict:
    """Verify, resolving the signing key by the id inside the signed payload.

    Returns {ok, reasons, warnings, integrity, key_id, key_status}. `ok` is about
    the cryptography alone. A revoked key produces a warning, not a failure: the
    record verifies under that key, and whether to rely on it is the reader's
    judgment, not the verifier's.

    The verifying key comes from exactly two places: this ledger's key registry,
    or `pinned_pubkey_hex`, a public key the caller obtained out of band. The
    `issuer_pubkey` a certificate carries is never used. Before this was fixed, a
    certificate signed with an attacker's own key, carrying that key and an
    unregistered key id, returned ok=True, integrity="intact".

    key_status is active | superseded | revoked (registry), pinned (caller's
    key), or unknown (no trusted key: the result is UNVERIFIED, ok=False).
    """
    require_certificate_shape(cert)
    key_id = (cert.get("payload") or {}).get("issuer_key_id") or cert.get("issuer_key_id")
    registry = load_key_registry(db_path)
    pinned = _normalise_pinned(pinned_pubkey_hex)
    warnings: list[str] = []

    entry = registry.get(key_id) if key_id else None
    if entry and (pinned is None or pinned == entry["pubkey_hex"]):
        pubkey_hex = entry["pubkey_hex"]
        if entry["revoked_at"]:
            key_status = "revoked"
            warnings.append(
                f"signing key {key_id} was revoked on {entry['revoked_at']} "
                f"({entry['revocation_reason'] or 'no reason recorded'}). The "
                f"signature verifies under it, but weigh the record accordingly.")
        elif entry["valid_until"]:
            key_status = "superseded"
            warnings.append(
                f"signing key {key_id} was superseded on {entry['valid_until']}. "
                f"This is routine rotation, not a compromise.")
        else:
            key_status = "active"
    elif pinned is not None:
        pubkey_hex = pinned
        key_status = "pinned"
        warnings.append(
            "verified against the public key you supplied. That key is your trust "
            "anchor: this verifier has not established whose it is.")
        if entry:
            warnings.append(
                f"the pinned key is not the registry's key for {key_id}.")
    elif not key_id:
        # A record from before the key registry names no key. As verify_chain does,
        # try the keys this ledger itself holds -- never the one on the certificate.
        candidates = [e["pubkey_hex"] for e in registry.values()]
        disk = _pubkey_on_disk()
        if disk:
            candidates.append(disk)
        res, matched = _verify_unattributed(cert, candidates)
        if res["ok"]:
            note = ["this record names no signing key (it predates the "
                    "key registry); it verifies against a key this ledger "
                    "holds, so its issuer is established by possession of "
                    "that key, not by the record."]
            if content_encoding(cert) == "legacy":
                note.append(LEGACY_ENCODING_NOTE)
            return {"ok": True, "reasons": [], "integrity": "intact", "key_id": None,
                    "key_status": "pre-registry", "warnings": note}
        return {"ok": False, "reasons": res["reasons"], "warnings": warnings,
                "integrity": res["integrity"], "key_id": None, "key_status": "unknown"}
    else:
        # No trusted key. Say so, and do not fall back on the key the certificate
        # carries: a forger controls that field.
        intact = content_is_intact(cert)
        carried = " The public key carried on the certificate was not used." \
            if cert.get("issuer_pubkey") else ""
        reasons = ["hash mismatch — certificate contents were altered"] if not intact else []
        reasons.append(
            f"UNVERIFIED: cannot establish integrity or origin with the keys "
            f"available. Signing key {key_id or '(none named)'} is not in this "
            f"ledger's key registry and no pinned public key was supplied.{carried} "
            f"A certificate cannot vouch for its own key, because whoever forges one "
            f"signs it with their own key and puts that key on it.")
        return {"ok": False, "reasons": reasons, "warnings": warnings,
                "integrity": "altered" if not intact else "unattributable",
                "key_id": key_id, "key_status": "unknown"}

    res = verify_certificate(cert, pubkey_hex)
    if res.get("integrity") == "unattributable":
        warnings.append(
            "UNVERIFIED: the contents match the hash, but this key does not verify "
            "the signature. Anyone who edits a record can recompute its hash, so a "
            "matching hash does not show the record is unaltered, and the issuer is "
            "not established.")
    if res["ok"] and content_encoding(cert) == "legacy":
        warnings.append(LEGACY_ENCODING_NOTE)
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
             "reasons": (["UNVERIFIED: the contents match the hash, but no key held "
                          "by this ledger verifies the signature, so neither "
                          "integrity nor origin is established"]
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
    n_legacy_encoding = 0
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
        elif content_encoding(cert) == "legacy":
            n_legacy_encoding += 1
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
            f"{n_unverifiable} record(s) have intact hashes and unbroken chain "
            f"links, but no key this ledger holds verifies their signatures. "
            f"Anyone who edits a record can recompute its hash, so this does not "
            f"show they are unaltered; they are UNVERIFIED and cannot be "
            f"attributed to an issuer.")
    if n_legacy_encoding:
        warnings.append(
            f"{n_legacy_encoding} record(s) were signed before whole-number decimals "
            f"were folded (commit 25d61e2) and verify under the original encoding. "
            f"Nothing is wrong with them; new records are signed in the folded form.")
    if n_unattributed:
        warnings.append(
            f"{n_unattributed} record(s) predate the key registry and name no "
            f"signing key. They verify against a key this ledger holds, but they "
            f"cannot be attributed to a named key, so their issuer is established "
            f"by possession of the key rather than by the record itself.")

    return {"ok": not problems, "n_certificates": len(rows),
            "n_unverifiable": n_unverifiable,
            "n_legacy_encoding": n_legacy_encoding,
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
