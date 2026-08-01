"""KisanCert — FastAPI backend (Layer 6).

Endpoints:
  GET  /                    -> serves the demo web UI
  POST /api/audit           -> audit an application, issue a certificate
  POST /api/verify          -> verify a certificate object
  GET  /api/ledger/verify   -> verify the whole certificate chain
  GET  /api/health          -> liveness

The heavy objects (XGBoost model + SWI-Prolog engine + signing key) are created once
at startup and reused.
"""
from __future__ import annotations

import os
from typing import Optional

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.pipeline import KisanCert
from src.cert.certificate import CertificateAuthority, DEFAULT_DB
from src.cert.verify import verify_certificate, verify_chain

app = FastAPI(title="KisanCert", version="1.0")

_kc: Optional[KisanCert] = None
_ca: Optional[CertificateAuthority] = None
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")


@app.on_event("startup")
def _startup() -> None:
    global _kc, _ca
    _kc = KisanCert()
    _ca = CertificateAuthority()


class Application(BaseModel):
    app_id: str = Field(default="app")
    occupation: str = "farmer"
    farmer_category: str = "owner_cultivator"
    kcc_registered: int = 1
    activity: str = "crop_production"
    crop: str = "paddy"
    landholding_acres: float = 2.0
    state: str = "Karnataka"
    annual_income: int = 180000
    existing_emi: int = 1500
    loan_amount: int = 150000
    credit_score: int = 600
    prior_default: int = 0
    collateral_demanded: int = 0
    rate_charged: float = 7.0
    repaid_on_time: int = 1


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/audit")
def audit(a: Application) -> dict:
    app_dict = a.model_dump()
    app_id = app_dict.pop("app_id")
    result = _kc.audit(app_dict, app_id=app_id)
    cert = _ca.issue(result.to_dict())
    return {"audit": result.to_dict(), "certificate": cert}


@app.post("/api/verify")
def verify(cert: dict) -> dict:
    pubkey = cert.get("issuer_pubkey") or _ca.public_key_hex()
    return verify_certificate(cert, pubkey)


@app.get("/api/ledger/verify")
def ledger_verify() -> dict:
    return verify_chain(DEFAULT_DB)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


if os.path.isdir(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
