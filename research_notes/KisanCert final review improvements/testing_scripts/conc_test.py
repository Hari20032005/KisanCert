import sys, os, time, faulthandler, threading
PROJ = "/Users/hariharansundaramoorthy/Documents/my projects/kisancert"
sys.path.insert(0, PROJ)
mode = sys.argv[1]          # raw | lock | onethread | main
nthreads = int(sys.argv[2]) if len(sys.argv) > 2 else 16
ncalls = int(sys.argv[3]) if len(sys.argv) > 3 else 300
faulthandler.dump_traceback_later(25, exit=True)
from concurrent.futures import ThreadPoolExecutor
from src.rules.engine import EntitlementEngine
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
print("baseline", base, flush=True)
L = threading.Lock()
def job(i):
    a = (A, B)[i % 2]
    if mode == "lock":
        with L: r = eng.evaluate(a[0], a[1], a[2], decision_date=a[3])
    else:
        r = eng.evaluate(a[0], a[1], a[2], decision_date=a[3])
    return i % 2, sig(r)
t0 = time.time(); bad = 0; errs = {}
if mode == "main":
    res = [job(i) for i in range(ncalls)]
elif mode == "onethread":
    with ThreadPoolExecutor(1) as ex: res = list(ex.map(job, range(ncalls)))
else:
    res = []
    with ThreadPoolExecutor(nthreads) as ex:
        futs = [ex.submit(job, i) for i in range(ncalls)]
        for f in futs:
            try: res.append(f.result())
            except Exception as e:
                errs[type(e).__name__ + ":" + str(e)[:60]] = errs.get(type(e).__name__ + ":" + str(e)[:60], 0) + 1
for k, s in res:
    if s != base[k]: bad += 1
print(f"mode={mode} threads={nthreads} calls={ncalls} ok={len(res)} mismatches={bad} errors={errs} time={time.time()-t0:.2f}s", flush=True)
