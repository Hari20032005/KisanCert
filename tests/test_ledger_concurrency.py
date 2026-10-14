"""Concurrent issuance must not fail and must not fork the chain.

issue() reads the last record, derives the next sequence number and previous hash from
it, and inserts. Without a lock, two threads read the same last record and the second
INSERT dies on the primary key (sqlite3.IntegrityError: UNIQUE constraint failed:
certificates.seq): on the live API, 2 of 30 audits returned HTTP 500 under 16 clients.
"""
import sqlite3
from concurrent.futures import ThreadPoolExecutor

import pytest

from src.cert.certificate import CertificateAuthority
from src.cert.verify import verify_chain

AUDIT = {"final_decision": "mandatory_review", "bank_decision": "deny", "controlling_clause": "KCC-MC/4",
         "decision_date": "2026-09-01", "ground": "landholding"}


@pytest.mark.timeout(120)
def test_sixteen_threads_issue_a_contiguous_valid_chain(tmp_path):
    ca = CertificateAuthority(db_path=str(tmp_path / "ledger.db"), key_dir=str(tmp_path / "keys"))

    def issue(i):
        try:
            return ca.issue(dict(AUDIT, app_id=f"CONC-{i}"))["seq"]
        except Exception as exc:                           # noqa: BLE001
            return f"{type(exc).__name__}: {exc}"

    with ThreadPoolExecutor(16) as pool:
        out = list(pool.map(issue, range(160)))

    errors = [o for o in out if not isinstance(o, int)]
    assert errors == [], errors[:3]
    assert sorted(out) == list(range(1, 161))              # every sequence number once, none skipped
    with sqlite3.connect(ca.db_path) as c:
        assert c.execute("SELECT COUNT(*) FROM certificates").fetchone()[0] == 160
    report = verify_chain(ca.db_path)
    assert report["ok"] and report["n_certificates"] == 160, report["problems"][:3]
