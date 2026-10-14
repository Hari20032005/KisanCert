"""One hostile or malformed request must not be able to hurt the service.

Found by feeding the live API a NUL byte in `farmer_category`. The query travels to SWI-Prolog
as a C string, the NUL ended it, and the quoted atom was left unterminated: a syntax error.
That alone failed one request. The damage was what came next: after any Prolog error the
embedded SWI-Prolog drops into its interactive debugger on the following call and reads the
keyboard. Under a terminal the server then waited for input for ever, holding the engine
lock, so every other caller was stuck behind it. With stdin closed the process exited with
status 4. One request from anyone could freeze or kill the service.

Three defences, each pinned below:
  1. debug_on_error is off, so an error is only an error;
  2. control characters are escaped into the query rather than sent raw;
  3. evaluate() retracts its facts in a `finally`, so a request that fails half-way leaves
     nothing for the next one to read.
"""
import os
import subprocess
import sys

import pytest

from src.pipeline import KisanCert
from src.rules import engine as engine_module
from src.rules.engine import InvalidFactValue

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TENANT = dict(occupation="farmer", farmer_category="tenant_farmer", kcc_registered=1,
              activity="crop_production", crop="paddy", landholding_acres=0.0, state="Bihar",
              annual_income=200000, existing_emi=1000, loan_amount=120000, credit_score=700,
              prior_default=0, collateral_demanded=0, rate_charged=7.0, repaid_on_time=1)
BASELINE = ("mandatory_review", "KCC-MC/4")

AWKWARD = {
    "NUL": "\x00nul", "NUL after a quote": "x'\x00y", "SOH": "a\x01b", "newline": "a\nb",
    "carriage return": "a\rb", "tab": "a\tb", "ESC": "a\x1bb", "DEL": "a\x7fb",
    "C1 control (NEL)": "a\x85b", "line separator": "a\u2028b", "emoji": "a\U0001F600b",
    "Tamil": "தமிழ்", "trailing backslash": "x\\", "quote": "Jammu's",
}
FIELDS = ("state", "crop", "farmer_category", "activity", "occupation")


@pytest.fixture(scope="module")
def kc():
    return KisanCert(reason_classifier=None)


def _audit(kc, app, reason="no_land_title"):
    return kc.audit(app, app_id="x", bank_decision="deny", deny_reason_code=reason,
                    decision_date="2026-09-01")


def _outcome(r):
    return (r.final_decision, r.controlling_clause)


# ---------------------------------------------------------------- the engine survives awkward text
@pytest.mark.parametrize("field", FIELDS)
@pytest.mark.parametrize("label", list(AWKWARD))
def test_awkward_text_neither_breaks_nor_poisons_the_engine(kc, label, field):
    value = AWKWARD[label]
    _audit(kc, dict(TENANT, **{field: value}))          # must not raise
    assert _outcome(_audit(kc, TENANT)) == BASELINE      # and the next request is unaffected


@pytest.mark.parametrize("label", list(AWKWARD))
def test_awkward_text_as_a_reason_does_not_break_the_engine(kc, label):
    _audit(kc, TENANT, reason=AWKWARD[label])
    assert _outcome(_audit(kc, TENANT)) == BASELINE


@pytest.mark.parametrize("field", FIELDS)
def test_text_that_is_not_valid_unicode_is_refused_not_sent(kc, field):
    with pytest.raises(InvalidFactValue):
        _audit(kc, dict(TENANT, **{field: "a\ud800b"}))
    assert _outcome(_audit(kc, TENANT)) == BASELINE


def test_the_escaper_keeps_the_value_intact(kc):
    """What goes into the rule base is what came in, for any text that can be sent at all."""
    pytest.importorskip("hypothesis")
    from hypothesis import given, settings, strategies as st
    eng = kc.engine

    @settings(max_examples=300, deadline=None, database=None, derandomize=True)
    @given(st.text(alphabet=st.characters(blacklist_categories=("Cs",), blacklist_characters="\x00"), max_size=30))
    def round_trip(text):
        with engine_module._PROLOG_LOCK:
            list(eng.prolog.query(f"assertz(zz_probe({eng._atom(text)}))"))
            try:
                got = [str(r["X"]) for r in eng.prolog.query("zz_probe(X)")]
            finally:
                list(eng.prolog.query("retractall(zz_probe(_))"))
        assert got == [text]

    round_trip()


# ---------------------------------------------------------------- an error is only an error
def test_a_prolog_error_does_not_leave_the_process_in_the_debugger():
    """Run in a child with stdin closed: before the fix the child exited with status 4."""
    code = (
        "from src.pipeline import KisanCert\n"
        "kc = KisanCert(reason_classifier=None)\n"
        "T = %r\n"
        "def go():\n"
        "    r = kc.audit(T, app_id='x', bank_decision='deny', deny_reason_code='no_land_title', decision_date='2026-09-01')\n"
        "    return (r.final_decision, r.controlling_clause)\n"
        "assert go() == ('mandatory_review', 'KCC-MC/4')\n"
        "try:\n"
        "    kc.engine.prolog.assertz('foo(')\n"          # a genuine Prolog syntax error
        "except Exception as e:\n"
        "    print('error raised:', type(e).__name__)\n"
        "print('after the error:', go())\n"
        % (TENANT,))
    proc = subprocess.run([sys.executable, "-c", code], cwd=ROOT, stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, timeout=120,
                          env=dict(os.environ, PYTHONPATH=ROOT))
    assert proc.returncode == 0, (proc.returncode, proc.stdout[-300:], proc.stderr[-300:])
    assert "error raised: PrologError" in proc.stdout
    assert "after the error: ('mandatory_review', 'KCC-MC/4')" in proc.stdout


def test_the_flag_is_off_in_the_engine_that_serves_requests(kc):
    with engine_module._PROLOG_LOCK:
        rows = list(kc.engine.prolog.query("current_prolog_flag(debug_on_error, V)"))
    assert [str(r["V"]) for r in rows] == ["false"]


# ---------------------------------------------------------------- nothing outlives a failed request
def test_a_request_that_fails_halfway_leaves_no_facts_behind(kc, monkeypatch):
    real, calls = engine_module.EntitlementEngine._atom, {"n": 0}

    def flaky(value):
        calls["n"] += 1
        if calls["n"] == 6:                      # part-way through asserting this request's facts
            raise RuntimeError("simulated failure")
        return real(value)

    monkeypatch.setattr(engine_module.EntitlementEngine, "_atom", staticmethod(flaky))
    with pytest.raises(RuntimeError):
        _audit(kc, TENANT)
    monkeypatch.undo()
    with engine_module._PROLOG_LOCK:
        left = [p for p in engine_module._FACT_PREDS
                if list(kc.engine.prolog.query(f"{p}(app, _)"))]
    assert left == []
    assert _outcome(_audit(kc, TENANT)) == BASELINE


# ---------------------------------------------------------------- over HTTP
# Note: the TestClient runs a sync endpoint on a worker thread, so Prolog is entered from threads that are
# still attached when the interpreter exits. SWI-Prolog then prints "Failed to stop Prolog threads. Not
# reclaiming memory." on stderr. It is harmless (the exit status is 0) and the real server does the same.
@pytest.fixture
def api(kc, tmp_path, monkeypatch):
    """The real routes, over this test's own engine, ledger and audit log."""
    from fastapi.testclient import TestClient
    import src.api.main as main
    import src.api.security as sec
    from src.cert.certificate import CertificateAuthority
    monkeypatch.setattr(main, "_kc", kc)
    monkeypatch.setattr(main, "_ca", CertificateAuthority(db_path=str(tmp_path / "l.db"), key_dir=str(tmp_path / "k")))
    monkeypatch.setattr(main, "DEFAULT_DB", str(tmp_path / "l.db"))
    monkeypatch.setattr(sec, "_audit", sec.AuditLog(str(tmp_path / "a.db")))
    monkeypatch.setattr(sec, "_limiter", sec.RateLimiter(per_minute=10 ** 6, burst=10 ** 6))
    monkeypatch.delenv(sec.ENV_VAR, raising=False)
    return TestClient(main.app)


BODY = dict(TENANT, bank_decision="deny", deny_reason_code="no_land_title", decision_date="2026-09-01")


def _served(response):
    assert response.status_code == 200, response.text
    a = response.json()["audit"]
    return (a["final_decision"], a["controlling_clause"])


@pytest.mark.parametrize("field", ("state", "crop", "farmer_category", "deny_reason_code"))
def test_the_api_serves_a_nul_byte_and_the_next_request_normally(api, field):
    api.post("/api/audit", json=dict(BODY, **{field: "\x00nul"}))      # whatever it answers, it must answer
    assert _served(api.post("/api/audit", json=BODY)) == BASELINE


def test_the_api_refuses_unencodable_text_with_422(api):
    r = api.post("/api/audit", content=b'{"state": "a\\ud800b"}', headers={"content-type": "application/json"})
    assert r.status_code == 422
    assert _served(api.post("/api/audit", json=BODY)) == BASELINE


@pytest.mark.parametrize("field", ("state", "deny_reason_code", "decision_date", "app_id"))
def test_the_api_refuses_overlong_text_with_422(api, field):
    assert api.post("/api/audit", json=dict(BODY, **{field: "A" * 1001})).status_code == 422


@pytest.mark.parametrize("field", ("state", "deny_reason_code", "app_id"))
def test_the_api_accepts_text_at_exactly_the_limit(api, field):
    assert api.post("/api/audit", json=dict(BODY, **{field: "A" * 1000})).status_code == 200


# ---------------------------------------------------------------- numbers no loan could carry
@pytest.mark.parametrize("field,value", [
    ("landholding_acres", 1e308), ("landholding_acres", -1), ("loan_amount", 10 ** 400),
    ("loan_amount", -1), ("loan_amount", 10 ** 13), ("annual_income", -5), ("existing_emi", 10 ** 13),
    ("credit_score", -5), ("credit_score", 10 ** 9), ("rate_charged", 1e308), ("rate_charged", -1),
    ("kcc_registered", 7), ("prior_default", 2), ("collateral_demanded", -1), ("repaid_on_time", 9)])
def test_the_api_refuses_a_number_no_loan_could_carry_with_422(api, field, value):
    assert api.post("/api/audit", json=dict(BODY, **{field: value})).status_code == 422
    assert _served(api.post("/api/audit", json=BODY)) == BASELINE


@pytest.mark.parametrize("raw", [b'{"loan_amount": NaN}', b'{"rate_charged": Infinity}', b'{"landholding_acres": -Infinity}',
                                 b'{"loan_amount": ' + b"9" * 400 + b"}", b"{{{", b"", b"[1,2,3]", b"null"])
def test_the_api_answers_a_malformed_body_with_422_never_500(api, raw):
    r = api.post("/api/audit", content=raw, headers={"content-type": "application/json"})
    assert r.status_code == 422, (r.status_code, r.text[:120])
    assert _served(api.post("/api/audit", json=BODY)) == BASELINE


def test_the_values_the_demo_and_the_corpus_use_are_all_accepted(api):
    """The bounds must not reject anything real: the console's presets and the extremes the corpus holds."""
    for body in (BODY, dict(BODY, loan_amount=4_000_000, annual_income=9_999_999, landholding_acres=250.0, credit_score=900,
                            rate_charged=11.5, kcc_registered=0, prior_default=1, collateral_demanded=1, repaid_on_time=0),
                 dict(BODY, loan_amount=0, annual_income=0, existing_emi=0, credit_score=0, landholding_acres=0)):
        assert api.post("/api/audit", json=body).status_code == 200, body
