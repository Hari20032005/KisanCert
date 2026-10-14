import sys, time, threading, faulthandler, collections
faulthandler.dump_traceback_later(60, exit=True)
sys.path.insert(0, "/Users/hariharansundaramoorthy/Documents/my projects/kisancert")
from src.rules.engine import EntitlementEngine
from pyswip import Prolog
from concurrent.futures import ThreadPoolExecutor
eng = EntitlementEngine()
app = dict(occupation="farmer", farmer_category="owner_cultivator", kcc_registered=1, activity="crop_production", crop="paddy",
           landholding_acres=2.0, loan_amount=150000, credit_score=700, prior_default=0, dti=0.2, collateral_demanded=0, rate_charged=7.0, repaid_on_time=1, state="Karnataka")
seen = collections.Counter()
orig = Prolog._QueryWrapper.__init__
def spy(self):
    seen["constructed"] += 1
    if Prolog._queryIsOpen: seen["flag_true_at_construct"] += 1
    orig(self)
Prolog._QueryWrapper.__init__ = spy
errs = collections.Counter()
def job(i):
    try: eng.evaluate(app, "approve", None, decision_date="2026-09-01")
    except Exception as e: errs[type(e).__name__] += 1
with ThreadPoolExecutor(2) as ex: list(ex.map(job, range(200)))
print(dict(seen), dict(errs), "threads that held engines:", threading.active_count())
