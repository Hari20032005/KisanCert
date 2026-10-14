import sys, time, threading, faulthandler, collections, os
faulthandler.dump_traceback_later(60, exit=True)
sys.path.insert(0, "/Users/hariharansundaramoorthy/Documents/my projects/kisancert")
from src.rules.engine import EntitlementEngine   # sets LIBSWIPL_PATH env
from pyswip import Prolog
p = Prolog()
p.assertz("dummy(1)")
errs = collections.Counter(); ok = [0]
def work():
    for _ in range(2000):
        try:
            assert list(p.query("dummy(X)")) == [{"X": 1}]; ok[0] += 1
        except Exception as e:
            errs[type(e).__name__ + ": " + str(e)[:50]] += 1
ts = [threading.Thread(target=work) for _ in range(8)]
t0 = time.time(); [t.start() for t in ts]; [t.join() for t in ts]
print("ok", ok[0], "of 16000; errors:", dict(errs), f"{time.time()-t0:.2f}s")
