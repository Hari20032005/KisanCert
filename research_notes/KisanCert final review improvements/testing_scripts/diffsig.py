"""Equivalent-mutant triage by differential sampling.
usage: python3 diffsig.py <rules.pl> <out.json> [n] [seed]
Evaluates n boundary-biased random inputs on the given rule base and writes one hash per input,
plus the number of controlling_clause/3 solutions. Run once on the original, once per mutant, then compare."""
import sys, json, random, hashlib, dataclasses, re, faulthandler
from datetime import date, timedelta
PROJ = "/private/tmp/claude-501/-Users-hariharansundaramoorthy-Documents-my-projects-kisancert/0154fc3f-f477-445b-b45f-53877f5d31dc/scratchpad/mut_repo"
sys.path.insert(0, PROJ)
faulthandler.dump_traceback_later(170, exit=True)
import src.rules.engine as E
rules, out = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 4000
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 7
E.EntitlementEngine.__init__.__defaults__ = (rules,)
eng = E.EntitlementEngine()

# boundary dates come from the ORIGINAL registry text so every mutant is probed at the same dates
orig_text = open(PROJ + "/src/rules/kcc_psl.pl").read()
bd = sorted({date.fromisoformat(d) for d in re.findall(r"'(\d{4}-\d{2}-\d{2})'", orig_text) if d > "2000"})
DATES = []
for b in bd:
    for k in (-1, 0, 1):
        DATES.append(b + timedelta(days=k))

rnd = random.Random(seed)
CATS = ["owner_cultivator", "tenant_farmer", "oral_lessee", "share_cropper", "shg_member", "jlg_member", "other"]
ACTS = ["crop_production", "animal_husbandry", "fisheries", "allied", "non_farm"]
GROUNDS = ["credit_score", "landholding", "annual_income", "existing_emi", "prior_default", "loan_amount", "kcc_registered", "gibberish"]
ACRES = [0.0, 0.5, 2.47, 2.4710, 2.4711, 2.4712, 4.94, 4.9421, 4.9422, 5.5, 10.0, 30.0]
LOANS = [0, 50_000, 99_999, 100_000, 100_001, 159_999, 160_000, 160_001, 199_999, 200_000, 200_001, 249_999, 250_000, 250_001,
         299_999, 300_000, 300_001, 450_000, 1_000_000, 5_000_000]
SCORES = [300, 450, 599, 600, 601, 650, 720, 800]
DTIS = [0.0, 0.2, 0.59, 0.6, 0.6001, 0.61, 1.0]
RATES = [4.0, 6.9, 7.0, 7.1, 9.0, 12.0]

def sample():
    bank = rnd.choice(["approve", "deny"])
    app = dict(occupation="farmer" if rnd.random() < .85 else "salaried",
               farmer_category=rnd.choice(CATS), kcc_registered=rnd.randint(0, 1), crop=rnd.choice(["paddy", "wheat", "none"]),
               activity=rnd.choice(ACTS), landholding_acres=rnd.choice(ACRES) if rnd.random() < .8 else rnd.uniform(0, 40),
               loan_amount=rnd.choice(LOANS) if rnd.random() < .8 else rnd.randint(0, 6_000_000),
               credit_score=rnd.choice(SCORES) if rnd.random() < .7 else rnd.randint(300, 900),
               prior_default=1 if rnd.random() < .03 else 0,
               dti=(round(rnd.uniform(0, .59), 3) if rnd.random() < .7 else rnd.choice(DTIS) if rnd.random() < .7 else round(rnd.uniform(0, 2), 3)),
               collateral_demanded=rnd.randint(0, 1), rate_charged=rnd.choice(RATES), repaid_on_time=rnd.randint(0, 1),
               state=rnd.choice(["Karnataka", "Maharashtra", "Bihar", "Punjab"]))
    d = rnd.choice(DATES) if rnd.random() < .7 else date(2012, 1, 1) + timedelta(days=rnd.randint(0, 365 * 20))
    return app, bank, (rnd.choice(GROUNDS) if bank == "deny" else None), d.isoformat()

sigs = []
for i in range(n):
    app, bank, ground, on = sample()
    try:
        r = eng.evaluate(app, bank, ground, decision_date=on)
        d = dataclasses.asdict(r)
        eng._assert_app(app, bank, ground, on)
        ncc = len(list(eng.prolog.query("controlling_clause(app, D, C)")))
        eng._retract_all()
        sigs.append([hashlib.md5(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()[:10], ncc, r.controlling_clause, r.lawful_decision])
    except Exception as e:
        eng._retract_all()
        sigs.append(["EXC:" + type(e).__name__, -1, "", ""])
json.dump(sigs, open(out, "w"))
print("done", n)
