import json, subprocess, os, re, collections
from concurrent.futures import ThreadPoolExecutor
SP = os.path.dirname(os.path.abspath(__file__))
PROJ = "/Users/hariharansundaramoorthy/Documents/my projects/kisancert"
t = [m for m in json.load(open(f"{SP}/mutants/triage.json")) if m["triage"] != "no_difference_in_6000"]
def one(m):
    try:
        r = subprocess.run(["swipl", "-q", "-l", m["path"], "-s", f"{SP}/exhaustive_kcc.plt", "-g", "run_grid(B),format('BAD=~w~n',[B]),halt", "-t", "halt(1)"],
                           capture_output=True, text=True, timeout=300, cwd=PROJ)
        mm = re.search(r"BAD=(\d+)", r.stdout)
        m["enum_bad"] = int(mm.group(1)) if mm else None
        m["enum_first"] = (re.search(r"VIOLATION: (.*)", r.stdout) or [None, ""])[1][:120] if mm and int(mm.group(1)) else ""
    except subprocess.TimeoutExpired:
        m["enum_bad"] = "timeout"
    return m
with ThreadPoolExecutor(4) as ex: out = list(ex.map(one, t))
json.dump(out, open(f"{SP}/mutants/enum.json", "w"), indent=1)
c = collections.Counter((m["op"], "killed_by_enum" if m["enum_bad"] not in (0, None) else "not_killed") for m in out)
print(c)
