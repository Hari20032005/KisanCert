import sys, os, time, faulthandler, threading
PROJ = "/Users/hariharansundaramoorthy/Documents/my projects/kisancert"
sys.path.insert(0, PROJ)
nthreads = int(sys.argv[1]); ncalls = int(sys.argv[2]); deadline = int(sys.argv[3])
faulthandler.dump_traceback_later(deadline, exit=True, file=open(f"{os.path.dirname(__file__)}/scale_dump_{nthreads}.txt","w"))
from concurrent.futures import ThreadPoolExecutor
from src.rules.engine import EntitlementEngine, _FACT_PREDS
eng = EntitlementEngine()
def _app(**over):
    base = dict(occupation="farmer", farmer_category="owner_cultivator",
                kcc_registered=1, activity="crop_production", crop="paddy",
                landholding_acres=2.0, loan_amount=150000, credit_score=700,
                prior_default=0, dti=0.2, collateral_demanded=0,
                rate_charged=7.0, repaid_on_time=1, state="Karnataka")
    base.update(over); return base
A = (_app(), "approve", None, "2026-09-01")
B = (_app(prior_default=1, credit_score=500), "deny", "credit_score", "2026-09-01")
def sig(r): return (r.lawful_decision, r.controlling_clause, tuple(v.clause for v in r.violations))
base = {0: sig(eng.evaluate(*A[:3], decision_date=A[3])), 1: sig(eng.evaluate(*B[:3], decision_date=B[3]))}
done = [0]
# instrument: count duplicate facts right after assert
maxdup = [0]
orig = eng._assert_app
def counting_assert(*a, **k):
    orig(*a, **k)
    from pyswip import Prolog
    # raw low-level count without opening a pyswip query: use engine.prolog but tolerate nesting errors
    try:
        n = len(list(eng.prolog.query("credit_score(app,_)")))
        if n > maxdup[0]: maxdup[0] = n
    except Exception: pass
eng._assert_app = counting_assert
def job(i):
    a = (A, B)[i % 2]
    r = eng.evaluate(a[0], a[1], a[2], decision_date=a[3]); done[0] += 1
    return i % 2, sig(r)
stop = False
def prog():
    while not stop:
        time.sleep(5); print(f"  [{nthreads}t] done={done[0]}/{ncalls} maxdup_credit_score={maxdup[0]}", flush=True)
threading.Thread(target=prog, daemon=True).start()
t0 = time.time(); res = []; errs = {}
with ThreadPoolExecutor(nthreads) as ex:
    futs = [ex.submit(job, i) for i in range(ncalls)]
    for f in futs:
        try: res.append(f.result())
        except Exception as e:
            k = type(e).__name__ + ":" + str(e)[:50]; errs[k] = errs.get(k, 0) + 1
stop = True
bad = sum(1 for k, s in res if s != base[k])
left = {p: len(list(eng.prolog.query(f"{p}(_,_)"))) for p in _FACT_PREDS}
left = {k: v for k, v in left.items() if v}
print(f"RESULT threads={nthreads} calls={ncalls} ok={len(res)} wrong={bad} errors={errs} maxdup_credit_score={maxdup[0]} leftover_facts={left} time={time.time()-t0:.2f}s", flush=True)
