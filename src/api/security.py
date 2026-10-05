"""KisanCert — API access control, rate limiting and a per-caseworker audit log.

Three things a deployment needs that a demo does not.

Authentication
    Callers present an API key in the ``X-API-Key`` header. Keys are read from
    the ``KISANCERT_API_KEYS`` environment variable and are never written to a
    file in this repository. The format is ``caseworker_id:secret``, comma
    separated, so a request can be attributed to a person rather than to "the
    API". With the variable unset the service runs open and says so loudly on
    startup, which is the only sensible default for a demo but must never be
    the deployed state.

Rate limiting
    A per-caseworker token bucket. It exists to stop one client exhausting the
    single SWI-Prolog engine, which is a shared, serial resource.

Audit log
    Every audit request is recorded against the caseworker who made it, with
    the application id and the outcome. A system whose purpose is to make
    lending decisions accountable cannot itself be unaccountable.
"""
from __future__ import annotations

import os
import sqlite3
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

from fastapi import Header, HTTPException, Request

ENV_VAR = "KISANCERT_API_KEYS"
AUDIT_DB = os.environ.get("KISANCERT_AUDIT_DB", "data/api_audit.db")

#: Requests per minute per caseworker, and the burst the bucket allows.
RATE_PER_MINUTE = int(os.environ.get("KISANCERT_RATE_PER_MINUTE", "60"))
BURST = int(os.environ.get("KISANCERT_RATE_BURST", "20"))


def load_api_keys() -> dict[str, str]:
    """secret -> caseworker id, from the environment. Never from a file."""
    raw = os.environ.get(ENV_VAR, "").strip()
    if not raw:
        return {}
    keys: dict[str, str] = {}
    for item in raw.split(","):
        item = item.strip()
        if not item:
            continue
        caseworker, _, secret = item.partition(":")
        if not secret:
            caseworker, secret = "unnamed", caseworker
        keys[secret] = caseworker
    return keys


@dataclass
class TokenBucket:
    capacity: int
    refill_per_second: float
    tokens: float = field(default=0.0)
    updated: float = field(default_factory=time.monotonic)

    def take(self) -> bool:
        now = time.monotonic()
        self.tokens = min(self.capacity,
                          self.tokens + (now - self.updated) * self.refill_per_second)
        self.updated = now
        if self.tokens < 1.0:
            return False
        self.tokens -= 1.0
        return True


class RateLimiter:
    def __init__(self, per_minute: int = RATE_PER_MINUTE, burst: int = BURST):
        self._buckets: dict[str, TokenBucket] = {}
        self._lock = threading.Lock()
        self._per_second = per_minute / 60.0
        self._burst = burst

    def allow(self, who: str) -> bool:
        with self._lock:
            bucket = self._buckets.get(who)
            if bucket is None:
                bucket = TokenBucket(self._burst, self._per_second, float(self._burst))
                self._buckets[who] = bucket
            return bucket.take()


class AuditLog:
    """Append-only record of who asked the auditor what, and what it answered."""

    def __init__(self, db_path: str = AUDIT_DB):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
        with sqlite3.connect(self.db_path) as c:
            c.execute("""
                CREATE TABLE IF NOT EXISTS api_audit (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    at TEXT NOT NULL,
                    caseworker TEXT NOT NULL,
                    client TEXT,
                    endpoint TEXT NOT NULL,
                    app_id TEXT,
                    decision_date TEXT,
                    final_decision TEXT,
                    controlling_clause TEXT,
                    gated INTEGER,
                    certificate_seq INTEGER
                )""")

    def record(self, caseworker: str, client: Optional[str], endpoint: str,
               app_id: str | None = None, decision_date: str | None = None,
               final_decision: str | None = None, controlling_clause: str | None = None,
               gated: bool | None = None, certificate_seq: int | None = None) -> None:
        with sqlite3.connect(self.db_path) as c:
            c.execute(
                "INSERT INTO api_audit (at, caseworker, client, endpoint, app_id, "
                "decision_date, final_decision, controlling_clause, gated, "
                "certificate_seq) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (datetime.now(timezone.utc).isoformat(), caseworker, client, endpoint,
                 app_id, decision_date, final_decision, controlling_clause,
                 None if gated is None else int(gated), certificate_seq))

    def recent(self, limit: int = 50) -> list[dict]:
        with sqlite3.connect(self.db_path) as c:
            c.row_factory = sqlite3.Row
            rows = c.execute(
                "SELECT * FROM api_audit ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]


_limiter = RateLimiter()
_audit: Optional[AuditLog] = None


def audit_log() -> AuditLog:
    global _audit
    if _audit is None:
        _audit = AuditLog()
    return _audit


def auth_enabled() -> bool:
    return bool(load_api_keys())


async def caller(request: Request,
                 x_api_key: Optional[str] = Header(default=None)) -> str:
    """FastAPI dependency: authenticate, rate limit, return the caseworker id."""
    keys = load_api_keys()
    if keys:
        if not x_api_key or x_api_key not in keys:
            raise HTTPException(
                status_code=401,
                detail=f"a valid X-API-Key header is required; keys are "
                       f"configured in the {ENV_VAR} environment variable")
        who = keys[x_api_key]
    else:
        who = "anonymous"

    if not _limiter.allow(who):
        raise HTTPException(
            status_code=429,
            detail=f"rate limit exceeded for {who}: {RATE_PER_MINUTE} requests "
                   f"per minute, burst {BURST}")
    request.state.caseworker = who
    return who


def startup_banner() -> str:
    if auth_enabled():
        n = len(load_api_keys())
        return (f"KisanCert API: authentication ON ({n} key(s) from ${ENV_VAR}), "
                f"rate limit {RATE_PER_MINUTE}/min per caseworker, "
                f"audit log at {AUDIT_DB}")
    return ("KisanCert API: authentication OFF -- no keys in $" + ENV_VAR + ". "
            "Every request is attributed to 'anonymous'. Acceptable for a local "
            "demo; never deploy in this state. Set keys with, for example:\n"
            "  export " + ENV_VAR + "='priya:$(openssl rand -hex 24)'")
