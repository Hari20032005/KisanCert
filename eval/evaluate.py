"""KisanCert — evaluation harness (Layer: metrics).

Reports the metrics that matter for an entitlement-compliance auditor:
  1. Rule-encoding fidelity  — does the Prolog engine reproduce the regulation?
     (engine psl_entitled / collateral_free vs synthetic ground truth)
  2. Farmer-protection rate   — % of entitled thin-file farmers the system does NOT
     leave unlawfully denied (the core social goal).
  3. Lawful-denial preservation — % of genuinely bad applications still denied
     (the system must not over-protect).
  4. Gate effectiveness       — % of detected unlawful denials actually blocked.
  5. Certificate tamper-detection — % of mutated certificates rejected by verify.
"""
from __future__ import annotations

import random

import pandas as pd

from src.pipeline import KisanCert, compute_dti
from src.cert.certificate import CertificateAuthority
from src.cert.verify import verify_certificate

FEATURES = ["occupation", "kcc_registered", "landholding_acres", "crop", "state",
            "annual_income", "existing_emi", "loan_amount", "credit_score", "prior_default"]


def run(csv_path: str = "data/synth/kcc_applications.csv", n: int = 1000, seed: int = 7) -> None:
    df = pd.read_csv(csv_path).sample(n=n, random_state=seed).reset_index(drop=True)
    kc = KisanCert()

    fid_psl = fid_col = 0
    prot_num = prot_den = 0
    pres_num = pres_den = 0
    gate_num = gate_den = 0

    for _, row in df.iterrows():
        app = {k: row[k] for k in FEATURES}
        res = kc.audit(app, app_id=str(row["app_id"]))

        # 1. fidelity
        fid_psl += int(res.psl_entitled == bool(row["gt_psl_entitled"]))
        fid_col += int(res.collateral_free == bool(row["gt_collateral_free"]))

        # 2. protection: entitled thin-file, no genuine default -> must not end as 'deny'
        entitled_thin = (row["gt_psl_entitled"] == 1 and row["credit_score"] < 650
                         and row["prior_default"] == 0 and compute_dti(app) <= 0.60)
        if entitled_thin:
            prot_den += 1
            prot_num += int(res.final_decision != "deny")

        # 3. preservation: genuinely bad (lawful deny) -> should remain 'deny'
        if row["gt_lawful_decision"] == "deny":
            pres_den += 1
            pres_num += int(res.final_decision == "deny")

        # 4. gate effectiveness: every detected unlawful denial must be gated
        if res.unlawful_denial:
            gate_den += 1
            gate_num += int(res.gated)

    # 5. tamper detection on a fresh sample of certificates
    ca = CertificateAuthority(db_path="data/eval_ledger.db")
    rng = random.Random(seed)
    tamper_total = tamper_caught = 0
    for _, row in df.head(100).iterrows():
        app = {k: row[k] for k in FEATURES}
        cert = ca.issue(kc.audit(app, app_id=str(row["app_id"])).to_dict())
        field = rng.choice(["final_decision", "controlling_clause", "observed"])
        cert["payload"][field] = "TAMPERED" if field != "observed" else -99999
        tamper_total += 1
        tamper_caught += int(not verify_certificate(cert, cert["issuer_pubkey"])["ok"])

    def pct(a, b):
        return f"{100*a/b:.1f}%" if b else "n/a"

    print("=" * 60)
    print(f"KisanCert evaluation on {n} sampled applications")
    print("=" * 60)
    print(f"1. Rule fidelity — PSL entitlement ....... {pct(fid_psl, n)}  ({fid_psl}/{n})")
    print(f"   Rule fidelity — collateral-free ....... {pct(fid_col, n)}  ({fid_col}/{n})")
    print(f"2. Farmer-protection rate ............... {pct(prot_num, prot_den)}  ({prot_num}/{prot_den} entitled thin-file)")
    print(f"3. Lawful-denial preservation ........... {pct(pres_num, pres_den)}  ({pres_num}/{pres_den} genuine denials)")
    print(f"4. Gate effectiveness ................... {pct(gate_num, gate_den)}  ({gate_num}/{gate_den} unlawful denials blocked)")
    print(f"5. Certificate tamper-detection ......... {pct(tamper_caught, tamper_total)}  ({tamper_caught}/{tamper_total} mutations caught)")
    print("=" * 60)

    import os
    if os.path.exists("data/eval_ledger.db"):
        os.remove("data/eval_ledger.db")


if __name__ == "__main__":
    run()
