"""KisanCert — FastAPI backend (Layer 6).

Endpoints:
  GET  /                    -> serves the demo web UI
  POST /api/audit           -> audit an application, issue a certificate
  POST /api/verify          -> verify a certificate object
  GET  /api/ledger/verify   -> verify the whole certificate chain
  GET  /api/instruments     -> the instrument registry, as at a date
  GET  /api/keys            -> the issuing key registry, with status per key
  GET  /api/reason-codes    -> adverse-action reason codes the auditor accepts
  GET  /api/calibration     -> the published marginals the corpus is drawn from
  GET  /api/audit-log       -> who asked the auditor what, and what it answered
  GET  /api/health          -> liveness

The heavy objects (XGBoost model + SWI-Prolog engine + signing key) are created once
at startup and reused.

Access control
--------------
Every endpoint except / and /api/health requires an ``X-API-Key`` header when
keys are configured in the ``KISANCERT_API_KEYS`` environment variable, is rate
limited per caseworker, and is recorded in an append-only audit log. See
src/api/security.py. With no keys configured the service runs open and says so
on startup, which is right for a demo and wrong for a deployment.
"""
from __future__ import annotations

import os
from datetime import date
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.pipeline import KisanCert, REASON_CODE_MAP
from src.rules.engine import InvalidDecisionDate, InvalidFactValue
from src.cert.certificate import CertificateAuthority, DEFAULT_DB
from src.cert.verify import (MalformedCertificate,
                             verify_certificate_against_registry, verify_chain)
from src.api.security import audit_log, caller, startup_banner
from src.api.explanations import LANGUAGES, explain

app = FastAPI(title="KisanCert", version="2.0")


@app.exception_handler(MalformedCertificate)
def _bad_cert(request: Request, exc: MalformedCertificate):
    """Submitting a non-certificate is a bad request, not a failed verification."""
    from fastapi.responses import JSONResponse
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.exception_handler(InvalidDecisionDate)
def _bad_date(request: Request, exc: InvalidDecisionDate):
    """A malformed decision date is the caller's error, not a server fault.

    It has to be a refusal rather than a best guess: the rule base compares
    dates lexically, so a non-ISO date selects the wrong law silently instead
    of failing.
    """
    from fastapi.responses import JSONResponse
    return JSONResponse(status_code=422, content={"detail": str(exc)})

@app.exception_handler(RequestValidationError)
def _bad_request(request: Request, exc: RequestValidationError):
    """Say where and why a request body was refused, and never echo it back.

    FastAPI's own handler returns the offending input inside the 422. For a JSON string
    holding an unpaired surrogate (a lone \\ud800 escape) that input cannot be encoded, so the
    handler itself raised and the caller got a 500 for a request that was simply invalid.
    The location and the message are enough to fix a request; the value is not needed.
    """
    from fastapi.responses import JSONResponse
    detail = [{"loc": list(e.get("loc", ())), "msg": str(e.get("msg", "")), "type": str(e.get("type", ""))}
              for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": detail})


@app.exception_handler(InvalidFactValue)
def _bad_fact(request: Request, exc: InvalidFactValue):
    """A value the rule base cannot carry is the caller's error, not a server fault."""
    from fastapi.responses import JSONResponse
    return JSONResponse(status_code=422, content={"detail": str(exc)})


_kc: Optional[KisanCert] = None
_ca: Optional[CertificateAuthority] = None
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")


@app.on_event("startup")
def _startup() -> None:
    global _kc, _ca
    _kc = KisanCert()
    _ca = CertificateAuthority()
    audit_log()
    print(startup_banner())


#: Longest text a field may carry. Every categorical field is a short word and the free-text
#: reason is a phrase; nothing legitimate approaches this, and an unbounded string is
#: asserted into the rule base and classified, for no benefit to anyone.
MAX_TEXT = 1000

#: Numeric bounds. They are generous (a thousand billion rupees, a million acres) and exist only so
#: that a value no loan could carry gets a 422 instead of reaching arithmetic that cannot hold it:
#: 1e308 acres made XGBoost raise, and a 400-digit loan amount overflowed a float, each a 500.
#: The four yes/no facts are 0 or 1, as the rule base reads them. A credit score is 0-1000.
MAX_RUPEES = 10 ** 12
MAX_ACRES = 1_000_000.0


class Application(BaseModel):
    app_id: str = Field(default="app", max_length=MAX_TEXT)
    occupation: str = Field(default="farmer", max_length=MAX_TEXT)
    farmer_category: str = Field(default="owner_cultivator", max_length=MAX_TEXT)
    kcc_registered: int = Field(default=1, ge=0, le=1)
    activity: str = Field(default="crop_production", max_length=MAX_TEXT)
    crop: str = Field(default="paddy", max_length=MAX_TEXT)
    landholding_acres: float = Field(default=2.0, ge=0, le=MAX_ACRES, allow_inf_nan=False)
    state: str = Field(default="Karnataka", max_length=MAX_TEXT)
    annual_income: int = Field(default=180000, ge=0, le=MAX_RUPEES)
    existing_emi: int = Field(default=1500, ge=0, le=MAX_RUPEES)
    loan_amount: int = Field(default=150000, ge=0, le=MAX_RUPEES)
    credit_score: int = Field(default=600, ge=0, le=1000)
    prior_default: int = Field(default=0, ge=0, le=1)
    collateral_demanded: int = Field(default=0, ge=0, le=1)
    rate_charged: float = Field(default=7.0, ge=0, le=100, allow_inf_nan=False)
    repaid_on_time: int = Field(default=1, ge=0, le=1)

    # What the lender actually did. Where these are omitted the bundled risk
    # model stands in for the lender's engine and the ground is inferred from
    # its attributions, which the result marks as ground_inferred.
    bank_decision: Optional[str] = Field(
        default=None, max_length=MAX_TEXT, description="approve | deny. The lender's own decision.")
    deny_reason_code: Optional[str] = Field(
        default=None, max_length=MAX_TEXT, description="The lender's recorded adverse-action reason code.")
    decision_date: Optional[str] = Field(
        default=None, max_length=MAX_TEXT, description="ISO date the decision was taken. Defaults to today.")


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/audit")
def audit(a: Application, request: Request, who: str = Depends(caller)) -> dict:
    app_dict = a.model_dump()
    app_id = app_dict.pop("app_id")
    bank_decision = app_dict.pop("bank_decision")
    deny_reason_code = app_dict.pop("deny_reason_code")
    decision_date = app_dict.pop("decision_date")

    result = _kc.audit(app_dict, app_id=app_id,
                       bank_decision=bank_decision,
                       deny_reason_code=deny_reason_code,
                       decision_date=decision_date)
    cert = _ca.issue(result.to_dict())

    audit_log().record(
        caseworker=who,
        client=request.client.host if request.client else None,
        endpoint="/api/audit", app_id=app_id,
        decision_date=result.decision_date,
        final_decision=result.final_decision,
        controlling_clause=result.controlling_clause,
        gated=result.gated, certificate_seq=cert["seq"])

    return {"audit": result.to_dict(), "certificate": cert}


@app.post("/api/verify")
def verify(cert: dict,
           pinned_pubkey: Optional[str] = Query(
               default=None, description="A 32-byte Ed25519 public key (64 hex characters) "
               "you obtained out of band. Used only when this ledger's key registry "
               "does not know the certificate's signing key."),
           who: str = Depends(caller)) -> dict:
    """Verify a certificate against this ledger's key registry.

    The signing key is resolved from the registry by the id inside the signed
    payload. The public key printed on the certificate is never trusted: a forger
    puts their own key there. A certificate whose key the registry does not know
    comes back ok=False (UNVERIFIED) unless the caller pins a key with
    `pinned_pubkey`, which is how a certificate issued elsewhere is checked.
    """
    try:
        return verify_certificate_against_registry(cert, DEFAULT_DB,
                                                   pinned_pubkey_hex=pinned_pubkey)
    except MalformedCertificate:
        raise
    except ValueError as exc:             # a malformed pinned key
        raise HTTPException(status_code=422, detail=str(exc)) from None


@app.get("/api/ledger/verify")
def ledger_verify(who: str = Depends(caller)) -> dict:
    return verify_chain(DEFAULT_DB)


@app.get("/api/keys")
def keys(who: str = Depends(caller)) -> dict:
    """The issuing key registry: identifier, window and status for each key.

    Public keys only. A reader can check any certificate against this list
    without holding anything else the system has.
    """
    return {"keys": _ca.key_registry(), "active_key_id": _ca.key_id}


@app.get("/api/calibration")
def calibration(who: str = Depends(caller)) -> dict:
    """The published marginals the evaluation corpus is drawn from.

    Exposed so a reviewer can check the corpus against the source tables
    without reading the code.
    """
    from src.data import real_sources as rs
    return {
        "sources": {
            "S1": ("NSS Report No. 587, Situation Assessment of Agricultural "
                   "Households and Land and Livestock Holdings of Households in "
                   "Rural India, 2019. National Statistical Office, MoSPI. "
                   "NSS 77th round, 58,035 households."),
            "S2": ("Agriculture Census 2015-16 (Phase-I), All India Report on "
                   "Number and Area of Operational Holdings. DAC&FW. "
                   "146.45 million operational holdings."),
            "S3": ("UCI Statlog (German Credit Data), 1,000 real credit files "
                   "with observed outcomes. DOI 10.24432/C5NC77."),
        },
        "size_classes": rs.SIZE_CLASS_NAMES,
        "institutional_share_by_size_class": rs.institutional_share_by_size_class(),
        "moneylender_share_by_size_class": rs.moneylender_share_by_size_class(),
        "indebtedness_by_size_class": rs.indebtedness_by_size_class(),
        "monthly_income_by_size_class": rs.monthly_income_by_size_class(),
        "farmer_category_shares": rs.farmer_category_shares(),
        "agcensus_small_marginal_share": rs.agcensus_small_marginal_share(),
        "n_states": len(rs.state_weights()),
    }


@app.get("/api/audit-log")
def api_audit_log(limit: int = Query(default=50, le=500),
                  who: str = Depends(caller)) -> dict:
    """Who asked the auditor what, and what it answered."""
    return {"entries": audit_log().recent(limit)}


@app.get("/api/instruments")
def instruments(on_date: Optional[str] = Query(
        default=None, description="ISO date. Defaults to today."),
        who: str = Depends(caller)) -> dict:
    """The instrument registry, showing which instruments governed on a date."""
    as_at = on_date or date.today().isoformat()
    return {"as_at": as_at,
            "instruments": _kc.engine.instruments_in_force(as_at),
            "governing_clauses": _kc.engine.governing_clauses(as_at)}


@app.get("/api/reason-codes")
def reason_codes(who: str = Depends(caller)) -> dict:
    """Adverse-action reason codes the auditor maps onto testable grounds."""
    return {"codes": REASON_CODE_MAP,
            "note": ("A code outside this map is carried through unchanged and "
                     "simply matches no violation rule.")}


# ---------------------------------------------------------------------------
# The farmer-facing side
#
# The console above is for a caseworker and is dense on purpose. This is for the
# other reader: the person the certificate is about, who will carry it to a
# grievance forum. Plain language, their own language, one printable page.
# ---------------------------------------------------------------------------
@app.get("/api/certificate/{seq}")
def certificate(seq: int, lang: str = Query(default="en"),
                who: str = Depends(caller)) -> dict:
    """One certificate, with a plain-language rendering in `lang`."""
    cert = _ca.get(seq)
    if cert is None:
        raise HTTPException(status_code=404, detail=f"no certificate numbered {seq}")
    verification = verify_certificate_against_registry(cert, DEFAULT_DB)
    return {
        "certificate": cert,
        "verification": {"ok": verification["ok"],
                         "integrity": verification.get("integrity"),
                         "key_status": verification.get("key_status")},
        "plain": explain(cert["payload"], lang),
        "languages": LANGUAGES,
    }


@app.get("/api/qr/{seq}")
def qr(seq: int, request: Request, who: str = Depends(caller)) -> dict:
    """An SVG QR code pointing at this certificate's page.

    `qrcode` is an optional dependency. Without it the caller is given the URL
    to print as text, which a grievance officer can still type in — a missing
    convenience, not a missing function.
    """
    base = str(request.base_url).rstrip("/")
    url = f"{base}/certificate/{seq}"
    try:
        import qrcode
        import qrcode.image.svg
        img = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage,
                          box_size=10, border=2)
        import io
        buf = io.BytesIO()
        img.save(buf)
        return {"url": url, "svg": buf.getvalue().decode()}
    except ImportError:
        return {"url": url, "svg": None,
                "note": "install the optional 'qrcode' package to render a QR "
                        "code; the URL above works either way"}


@app.get("/certificate/{seq}")
def certificate_page(seq: int) -> FileResponse:
    """The farmer-facing certificate page. The page itself needs no key.

    The data it reads (/api/certificate/N and /api/qr/N) is keyed like every other endpoint, and the
    page sends no key. So with KISANCERT_API_KEYS configured the page loads but has nothing to show;
    in the open demo configuration it works. Making a certificate readable by its holder without
    exposing every certificate (the numbers are sequential, so guessable) needs an unguessable
    per-certificate link, which is not built. See README, "Two interfaces, two readers".
    """
    return FileResponse(os.path.join(STATIC_DIR, "farmer.html"))


@app.get("/")
def index() -> FileResponse:
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


if os.path.isdir(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
