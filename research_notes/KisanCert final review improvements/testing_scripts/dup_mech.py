import sys, time, faulthandler
sys.path.insert(0, "/Users/hariharansundaramoorthy/Documents/my projects/kisancert")
faulthandler.dump_traceback_later(60, exit=True)
from src.rules.engine import EntitlementEngine
eng = EntitlementEngine()
app = dict(occupation="farmer", farmer_category="owner_cultivator", kcc_registered=1, activity="crop_production", crop="paddy",
           landholding_acres=2.0, loan_amount=150000, credit_score=700, prior_default=0, dti=0.2, collateral_demanded=0, rate_charged=7.0, repaid_on_time=1, state="Karnataka")
for k in (1, 2, 3, 4, 5):
    eng._retract_all()
    for _ in range(k): eng._assert_app(app, "approve", None, "2026-09-01")
    t0 = time.time()
    n_cc = len(list(eng.prolog.query("controlling_clause(app,D,C)")))
    n_v = len(list(eng.prolog.query("violation(app,C,D)")))
    n_b = len(list(eng.prolog.query("because(app,R)")))
    print(f"copies={k}: controlling_clause sols={n_cc} violation sols={n_v} because sols={n_b} time={time.time()-t0:.3f}s", flush=True)
