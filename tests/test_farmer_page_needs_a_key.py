"""A known gap, pinned: with API keys configured the farmer page cannot read its own data.

The page /certificate/N is public and sends no key. The two endpoints it reads are keyed like every
other. Making them public would let anyone read every certificate by counting, so the intended fix is
an unguessable per-certificate link, not an open endpoint. Until that is built this documents what
happens. If you build it, change these tests and the README paragraph together.
"""
import pytest

from src.pipeline import KisanCert

KEY = "test-key-for-the-farmer-page-gap"


@pytest.fixture
def api(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    import src.api.main as main
    import src.api.security as sec
    from src.cert.certificate import CertificateAuthority
    ca = CertificateAuthority(db_path=str(tmp_path / "l.db"), key_dir=str(tmp_path / "k"))
    ca.issue(KisanCert(reason_classifier=None).audit(
        dict(occupation="farmer", farmer_category="tenant_farmer", kcc_registered=1, activity="crop_production",
             crop="paddy", landholding_acres=0.0, state="Bihar", annual_income=200000, existing_emi=1000,
             loan_amount=120000, credit_score=700, prior_default=0, collateral_demanded=0, rate_charged=7.0,
             repaid_on_time=1), app_id="T", bank_decision="deny", deny_reason_code="no_land_title",
        decision_date="2026-09-01").to_dict())
    monkeypatch.setattr(main, "_ca", ca)
    monkeypatch.setattr(main, "DEFAULT_DB", str(tmp_path / "l.db"))
    monkeypatch.setattr(sec, "_audit", sec.AuditLog(str(tmp_path / "a.db")))
    monkeypatch.setattr(sec, "_limiter", sec.RateLimiter(per_minute=10 ** 6, burst=10 ** 6))
    monkeypatch.setenv(sec.ENV_VAR, f"priya:{KEY}")
    return TestClient(main.app)


def test_the_page_is_public_but_the_data_it_reads_is_not(api):
    assert api.get("/certificate/1").status_code == 200                     # the page
    assert api.get("/api/certificate/1").status_code == 401                 # its data, no key
    assert api.get("/api/qr/1").status_code == 401
    assert api.get("/api/certificate/1", headers={"X-API-Key": KEY}).status_code == 200


def test_a_wrong_key_reads_nothing(api):
    assert api.get("/api/certificate/1", headers={"X-API-Key": "nope"}).status_code == 401
