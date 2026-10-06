import json, copy, urllib.request
B = "http://127.0.0.1:8077"
def post(path, body):
    r = urllib.request.Request(B+path, data=json.dumps(body).encode(),
                               headers={"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(r))

print("="*74); print("  6.  The certificate, and why it cannot be quietly edited"); print("="*74)
app = dict(occupation="farmer", farmer_category="tenant_farmer",
           activity="crop_production", kcc_registered=1, crop="paddy",
           landholding_acres=0, state="Bihar", annual_income=200000,
           existing_emi=1000, loan_amount=120000, credit_score=720,
           prior_default=0, collateral_demanded=0, rate_charged=7.0,
           repaid_on_time=1, decision_date="2026-09-01",
           bank_decision="deny", deny_reason_code="no_land_title")
cert = post("/api/audit", app)["certificate"]
print(f"\n  Certificate #{cert['seq']} issued.")
print(f"    final_decision : {cert['payload']['final_decision']}")
print(f"    hash           : {cert['hash'][:48]}...")
print(f"    prev_hash      : {cert['prev_hash'][:48]}...")
print(f"    signature      : {cert['signature'][:48]}...")

print("\n  Now a bank employee edits one word, to make the refusal look lawful:")
forged = copy.deepcopy(cert)
forged["payload"]["final_decision"] = "deny"
v = post("/api/verify", forged)
print(f"    changed 'mandatory_review' -> 'deny'")
print(f"    VERDICT: {v.get('integrity','?').upper()}  -  {v.get('reason') or v.get('detail') or ''}")

print("\n  And the untouched original still verifies:")
v2 = post("/api/verify", cert)
print(f"    VERDICT: {v2.get('integrity','?').upper()}")

chain = json.load(urllib.request.urlopen(B+"/api/ledger/verify"))
print(f"\n  Whole ledger: ok={chain['ok']}, {chain['n_certificates']} certificate(s), "
      f"{len(chain['problems'])} problem(s)")
print("\n  Checking this needs only the certificate and a 32-byte public key.")
print("  Not the bank's model. Not the bank's database. Not the internet.")
