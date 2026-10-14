import sys, time, re, threading, faulthandler, collections
faulthandler.dump_traceback_later(80, exit=True)
sys.path.insert(0, "/Users/hariharansundaramoorthy/Documents/my projects/kisancert")
from src.rules import engine as E
src = open(E.RULES_PATH).read()
facts = "|".join(E._FACT_PREDS)
new, n = re.subn(rf":- dynamic\(({facts})/2\)\.", r":- thread_local(\1/2).", src)
print("predicates switched to thread_local:", n)
open("/private/tmp/claude-501/-Users-hariharansundaramoorthy-Documents-my-projects-kisancert/0154fc3f-f477-445b-b45f-53877f5d31dc/scratchpad/kcc_psl_tl.pl", "w").write(new)
from pyswip import Prolog
GUARD = sys.argv[1] == "noguard"
if GUARD: Prolog._QueryWrapper.__init__ = lambda self: None     # defeat pyswip's global nested-query flag (hack, test only)
from concurrent.futures import ThreadPoolExecutor
eng = E.EntitlementEngine("/private/tmp/claude-501/-Users-hariharansundaramoorthy-Documents-my-projects-kisancert/0154fc3f-f477-445b-b45f-53877f5d31dc/scratchpad/kcc_psl_tl.pl")
def mk(**o):
    b = dict(occupation="farmer", farmer_category="owner_cultivator", kcc_registered=1, activity="crop_production", crop="paddy",
             landholding_acres=2.0, loan_amount=150000, credit_score=700, prior_default=0, dti=0.2, collateral_demanded=0, rate_charged=7.0, repaid_on_time=1, state="Karnataka"); b.update(o); return b
cases = [(mk(), "approve", None, "2026-09-01"), (mk(prior_default=1, credit_score=500), "deny", "credit_score", "2026-09-01")]
sig = lambda r: (r.lawful_decision, r.controlling_clause, tuple(v.clause for v in r.violations), tuple(r.trace))
base = [sig(eng.evaluate(c[0], c[1], c[2], decision_date=c[3])) for c in cases]
errs = collections.Counter()
def job(i):
    c = cases[i % 2]
    try: return sig(eng.evaluate(c[0], c[1], c[2], decision_date=c[3])) == base[i % 2]
    except Exception as e: errs[type(e).__name__ + ":" + str(e)[:40]] += 1; return None
t0 = time.time()
with ThreadPoolExecutor(16) as ex: res = list(ex.map(job, range(300)))
print(f"thread_local guard_defeated={GUARD}: correct={sum(1 for r in res if r is True)} wrong={sum(1 for r in res if r is False)} exceptions={dict(errs)} time={time.time()-t0:.2f}s")
