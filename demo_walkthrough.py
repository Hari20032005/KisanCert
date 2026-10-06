# -*- coding: utf-8 -*-
"""A live walk through the five ideas the project rests on."""
import json, urllib.request, urllib.error

def audit(**kw):
    base = dict(occupation="farmer", farmer_category="owner_cultivator",
                activity="crop_production", kcc_registered=1, crop="paddy",
                landholding_acres=1.5, state="Bihar", annual_income=200000,
                existing_emi=1000, loan_amount=120000, credit_score=720,
                prior_default=0, collateral_demanded=0, rate_charged=7.0,
                repaid_on_time=1, decision_date="2026-09-01")
    base.update(kw)
    r = urllib.request.Request("http://127.0.0.1:8077/api/audit",
        data=json.dumps(base).encode(), headers={"Content-Type":"application/json"})
    try:
        return json.load(urllib.request.urlopen(r)), None
    except urllib.error.HTTPError as e:
        return None, json.loads(e.read().decode()).get("detail","")

def head(n, t):
    print(f"\n{'='*74}\n  {n}.  {t}\n{'='*74}")

def show(label, a, extra=()):
    v = [x["clause"] if isinstance(x, dict) else x for x in (a["violations"] or [])]
    print(f"  {label}")
    print(f"      bank said        : {a['bank_decision']}")
    print(f"      LAWFUL OUTCOME   : {a['final_decision'].upper()}")
    print(f"      settled by       : {a['controlling_clause']}")
    if v: print(f"      breaches found   : {', '.join(v)}")
    for k in extra:
        print(f"      {k:17}: {a.get(k)}")

# 1 ---------------------------------------------------------------------
head(1, "The case the whole project exists for")
print("  A tenant farmer in Bihar. No land in his own name. Asks for Rs 1,20,000.")
print("  The bank refuses and writes the reason: 'no_land_title'.")
r,_ = audit(farmer_category="tenant_farmer", landholding_acres=0,
            bank_decision="deny", deny_reason_code="no_land_title")
show("", r["audit"], ["ground", "ground_source"])
print("\n  Why: the KCC Master Circular covers tenant farmers BY NAME at para 4.")
print("  Lacking land title is therefore not a lawful ground. The refusal is")
print("  stopped before it reaches the farmer and sent to a human instead.")

# 2 ---------------------------------------------------------------------
head(2, "The gate only ever works in the farmer's favour")
print("  Same farmer, but this time the bank APPROVED while breaking two rules")
print("  (took collateral below the ceiling, charged 9.5% not 7%).")
r,_ = audit(farmer_category="tenant_farmer", landholding_acres=0,
            bank_decision="approve", collateral_demanded=1, rate_charged=9.5)
show("", r["audit"])
print("\n  The approval STANDS. The breaches are recorded on the certificate,")
print("  but the auditor has no path that turns an approval into a refusal.")
print("  Measured over the whole corpus: 665 of 665 approvals never worsened.")

# 3 ---------------------------------------------------------------------
head(3, "The same facts, judged under two different laws")
print("  A Rs 1,80,000 loan where the bank took security.")
print("  The collateral-free ceiling was Rs 1,60,000 until 1 Jan 2025,")
print("  and Rs 2,00,000 after it.")
for d, note in [("2024-06-01", "ceiling Rs 1,60,000 -> loan is ABOVE it"),
                ("2026-09-01", "ceiling Rs 2,00,000 -> loan is BELOW it")]:
    r,_ = audit(loan_amount=180000, collateral_demanded=1,
                bank_decision="approve", decision_date=d)
    a = r["audit"]
    v = [x["clause"] if isinstance(x,dict) else x for x in (a["violations"] or [])]
    print(f"\n    judged on {d}   ({note})")
    print(f"      breaches : {', '.join(v) if v else 'none - lawful'}")
print("\n  Identical conduct. Opposite answers. Every rule carries the dates it")
print("  was in force, so a decision is judged by the law of its own day.")

# 4 ---------------------------------------------------------------------
head(4, "What the auditor refuses to guess")
for code, why in [
    ("NOC not provided from cooperative society",
     "a procedural demand - no rule speaks to it"),
    ("patta not available",
     "real land vocabulary, but below the classifier's 0.99 confidence floor")]:
    r,_ = audit(farmer_category="tenant_farmer", landholding_acres=0,
                bank_decision="deny", deny_reason_code=code)
    a = r["audit"]
    print(f"\n    reason: \"{code}\"")
    print(f"      outcome : {a['final_decision']}   (ground_source: {a['ground_source']})")
print("\n  It stays silent rather than inventing a protection. Saying nothing is")
print("  safer than confidently applying the wrong rule.")

# 5 ---------------------------------------------------------------------
head(5, "Bad input is refused, not guessed at")
for d in ["2026-09-01", "01/09/2026"]:
    r, err = audit(farmer_category="tenant_farmer", landholding_acres=0,
                   bank_decision="deny", deny_reason_code="no_land_title",
                   decision_date=d)
    if err:
        print(f"    {d:12} -> REFUSED: {err[:64]}...")
    else:
        print(f"    {d:12} -> {r['audit']['final_decision']}")
print("\n  This was defect 16. '01/09/2026' once sorted BEFORE every rule in the")
print("  registry, so no law was in force and the tenant farmer was left")
print("  refused - silently, with no error. Now it raises.")
