import sys, time, threading, functools, faulthandler, collections
faulthandler.dump_traceback_later(90, exit=True)
sys.path.insert(0, "/Users/hariharansundaramoorthy/Documents/my projects/kisancert")
from src.rules import engine as E
# ---- the proposed minimal patch (applied as a monkeypatch for the test) ----
_LOCK = threading.RLock()
def _locked(fn):
    @functools.wraps(fn)
    def w(*a, **k):
        with _LOCK: return fn(*a, **k)
    return w
for name in ("evaluate", "citation_for", "governing_clauses", "instruments_in_force"):
    setattr(E.EntitlementEngine, name, _locked(getattr(E.EntitlementEngine, name)))
# -----------------------------------------------------------------------------
from concurrent.futures import ThreadPoolExecutor
eng = E.EntitlementEngine()
def mk(**o):
    b = dict(occupation="farmer", farmer_category="owner_cultivator", kcc_registered=1, activity="crop_production", crop="paddy",
             landholding_acres=2.0, loan_amount=150000, credit_score=700, prior_default=0, dti=0.2, collateral_demanded=0, rate_charged=7.0, repaid_on_time=1, state="Karnataka"); b.update(o); return b
cases = [(mk(), "approve", None, "2026-09-01"), (mk(prior_default=1, credit_score=500), "deny", "credit_score", "2026-09-01"),
         (mk(farmer_category="tenant_farmer", landholding_acres=0.0), "deny", "landholding", "2026-09-01"),
         (mk(collateral_demanded=1), "approve", None, "2024-06-01")]
sig = lambda r: (r.lawful_decision, r.controlling_clause, tuple(v.clause for v in r.violations), tuple(r.trace))
base = [sig(eng.evaluate(c[0], c[1], c[2], decision_date=c[3])) for c in cases]
gc0 = eng.governing_clauses("2026-09-01")
def job(i):
    if i % 5 == 4: return ("gc", eng.governing_clauses("2026-09-01") == gc0)
    c = cases[i % 4]; return ("ev", sig(eng.evaluate(c[0], c[1], c[2], decision_date=c[3])) == base[i % 4])
for n in (16, 32):
    t0 = time.time()
    with ThreadPoolExecutor(n) as ex: res = list(ex.map(job, range(1000)))
    print(f"locked: threads={n} calls=1000 all_equal_to_sequential={all(r[1] for r in res)} time={time.time()-t0:.2f}s", flush=True)
