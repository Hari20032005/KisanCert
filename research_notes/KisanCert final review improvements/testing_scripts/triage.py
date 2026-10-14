import json, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
SP = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(f"{SP}/mutants/results.json"))
orig = json.load(open(f"{SP}/sigs/orig.json"))
surv = [m for m in res if m["status"] == "SURVIVED"]
def one(m):
    out = f"{SP}/sigs/m{m['id']:04d}.json"
    try:
        subprocess.run(["python3", "-I", f"{SP}/diffsig.py", m["path"], out, "6000", "7"], capture_output=True, timeout=200)
        s = json.load(open(out))
    except Exception as e:
        m["triage"] = "timeout_or_crash"; m["ndiff"] = None; return m
    diff = [i for i, (a, b) in enumerate(zip(orig, s)) if a[0] != b[0]]
    ccdiff = [i for i in diff if orig[i][1] != s[i][1]]
    dec = [i for i in diff if orig[i][3] != s[i][3] or orig[i][2] != s[i][2]]
    m["ndiff"] = len(diff); m["n_ncc_diff"] = len(ccdiff); m["n_decision_or_clause_diff"] = len(dec)
    m["triage"] = ("DISTINGUISHABLE_decision" if dec else "DISTINGUISHABLE_other_output" if diff else "no_difference_in_6000")
    return m
with ThreadPoolExecutor(4) as ex: out = list(ex.map(one, surv))
json.dump(out, open(f"{SP}/mutants/triage.json", "w"), indent=1)
import collections
print(collections.Counter(m["triage"] for m in out))
for op in sorted({m["op"] for m in out}):
    print(op, dict(collections.Counter(m["triage"] for m in out if m["op"] == op)))
