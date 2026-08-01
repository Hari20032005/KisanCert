"""KisanCert -- evaluation harness.

Two kinds of evidence are reported, and they are not equally strong.

  Part A, independent golden cases. Hand-written from the RBI instruments and
  independent of the generator, so the engine can genuinely fail them. This is
  the meaningful measure of whether the rules were read correctly.

  Part B, synthetic corpus. Scores the engine against generator labels. Both
  come from the same reading of the regulation, so agreement is a consistency
  check rather than external validation, and it is reported as such. Clause
  binding accuracy is included here because the corpus covers all six clauses.

Part C measures the certificate: tamper detection under field mutation.
"""
from __future__ import annotations

import random

import pandas as pd

from src.pipeline import KisanCert, compute_dti
from src.rules.engine import EntitlementEngine
from src.cert.certificate import CertificateAuthority
from src.cert.verify import verify_certificate
from eval.golden_cases import GOLDEN_CASES

FEATURES = ["occupation", "farmer_category", "kcc_registered", "activity", "crop",
            "landholding_acres", "state", "annual_income", "existing_emi",
            "loan_amount", "credit_score", "prior_default", "collateral_demanded",
            "rate_charged", "repaid_on_time"]


def part_a_golden() -> tuple[int, int, list[str]]:
    """Run the hand-written cases straight through the symbolic engine."""
    eng = EntitlementEngine()
    passed, failures = 0, []
    for c in GOLDEN_CASES:
        app = dict(c["app"], dti=compute_dti(c["app"]))
        r = eng.evaluate(app, bank_decision=c["bank_decision"],
                         deny_driver=c.get("deny_driver"))
        problems = []
        if r.lawful_decision != c["expect"]:
            problems.append(f"decision {r.lawful_decision} != {c['expect']}")
        if r.controlling_clause != c["expect_clause"]:
            problems.append(f"clause {r.controlling_clause} != {c['expect_clause']}")
        got = {v.clause for v in r.violations}
        for want in c.get("expect_violations", []):
            if want not in got:
                problems.append(f"missing violation {want}")
        if "expect_subvention" in c and r.subvention_eligible != c["expect_subvention"]:
            problems.append(f"subvention {r.subvention_eligible} != {c['expect_subvention']}")
        if "expect_weight" in c and r.authority_weight != c["expect_weight"]:
            problems.append(f"weight {r.authority_weight} != {c['expect_weight']}")
        if problems:
            failures.append(f"{c['id']}: " + "; ".join(problems))
        else:
            passed += 1
    return passed, len(GOLDEN_CASES), failures


def part_b_corpus(csv_path: str, n: int, seed: int) -> dict:
    df = pd.read_csv(csv_path).sample(n=n, random_state=seed).reset_index(drop=True)
    kc = KisanCert()
    m = {"fid_psl": 0, "fid_col": 0, "fid_subv": 0, "bind": 0, "bind_den": 0,
         "prot": 0, "prot_den": 0, "pres": 0, "pres_den": 0,
         "gate": 0, "gate_den": 0, "driver_div": 0, "driver_den": 0}

    for _, row in df.iterrows():
        app = {k: row[k] for k in FEATURES}
        res = kc.audit(app, app_id=str(row["app_id"]))

        m["fid_psl"] += int(res.psl_entitled == bool(row["gt_psl_entitled"]))
        m["fid_col"] += int(res.collateral_free == bool(row["gt_collateral_free"]))
        m["fid_subv"] += int(res.subvention_eligible == bool(row["gt_subvention_eligible"]))

        # The generator labels the clause on an assumed denial ground. The engine
        # uses the ground the model actually gives (its top SHAP driver). Where
        # those differ, a different clause can legitimately control, so binding is
        # scored only where the two agree, and the divergence is reported on its
        # own line as a measure of the proxy's looseness.
        assumed_driver = ("credit_score" if row["credit_score"] < 620
                          else ("landholding" if row["farmer_category"] in
                                ("tenant_farmer", "oral_lessee", "share_cropper")
                                else "annual_income"))
        if res.bank_decision == "deny":
            m["driver_den"] += 1
            m["driver_div"] += int(res.model_top_driver != assumed_driver)

        comparable = (res.bank_decision != "deny"
                      or res.model_top_driver == assumed_driver)
        if res.lawful_decision == row["gt_lawful_decision"] and comparable:
            m["bind_den"] += 1
            m["bind"] += int(res.controlling_clause == row["gt_controlling_clause"])

        entitled_thin = (row["gt_psl_entitled"] == 1 and row["credit_score"] < 650
                         and row["prior_default"] == 0 and compute_dti(app) <= 0.60)
        if entitled_thin:
            m["prot_den"] += 1
            m["prot"] += int(res.final_decision != "deny")

        if row["gt_lawful_decision"] == "deny":
            m["pres_den"] += 1
            m["pres"] += int(res.final_decision == "deny")

        if res.unlawful_denial:
            m["gate_den"] += 1
            m["gate"] += int(res.gated)
    return m


def part_c_tamper(csv_path: str, seed: int, k: int = 100) -> tuple[int, int]:
    df = pd.read_csv(csv_path).head(k)
    kc = KisanCert()
    ca = CertificateAuthority(db_path="data/eval_ledger.db")
    rng = random.Random(seed)
    caught = total = 0
    for _, row in df.iterrows():
        app = {c: row[c] for c in FEATURES}
        cert = ca.issue(kc.audit(app, app_id=str(row["app_id"])).to_dict())
        field = rng.choice(["final_decision", "controlling_clause", "citation", "observed"])
        cert["payload"][field] = "TAMPERED" if field != "observed" else -99999
        total += 1
        caught += int(not verify_certificate(cert, cert["issuer_pubkey"])["ok"])
    import os
    if os.path.exists("data/eval_ledger.db"):
        os.remove("data/eval_ledger.db")
    return caught, total


def run(csv_path: str = "data/synth/kcc_applications.csv", n: int = 1000, seed: int = 7) -> None:
    def pct(a, b):
        return f"{100*a/b:5.1f}%" if b else "  n/a"

    print("=" * 66)
    print("PART A  Independent golden cases (hand-written from the instruments)")
    print("=" * 66)
    passed, total, failures = part_a_golden()
    print(f"  passed {passed}/{total}   {pct(passed, total)}")
    for f in failures:
        print("   FAIL", f)

    print()
    print("=" * 66)
    print(f"PART B  Synthetic corpus, {n} applications (consistency check)")
    print("=" * 66)
    m = part_b_corpus(csv_path, n, seed)
    print(f"  PSL entitlement agreement ....... {pct(m['fid_psl'], n)}  ({m['fid_psl']}/{n})")
    print(f"  Collateral-free agreement ....... {pct(m['fid_col'], n)}  ({m['fid_col']}/{n})")
    print(f"  Subvention agreement ............ {pct(m['fid_subv'], n)}  ({m['fid_subv']}/{n})")
    print(f"  Clause binding accuracy ......... {pct(m['bind'], m['bind_den'])}  ({m['bind']}/{m['bind_den']})")
    print(f"  Model/assumed driver divergence . {pct(m['driver_div'], m['driver_den'])}  ({m['driver_div']}/{m['driver_den']})")
    print(f"  Farmer-protection rate .......... {pct(m['prot'], m['prot_den'])}  ({m['prot']}/{m['prot_den']})")
    print(f"  Lawful-denial preservation ...... {pct(m['pres'], m['pres_den'])}  ({m['pres']}/{m['pres_den']})")
    print(f"  Gate effectiveness .............. {pct(m['gate'], m['gate_den'])}  ({m['gate']}/{m['gate_den']})")

    print()
    print("=" * 66)
    print("PART C  Certificate integrity")
    print("=" * 66)
    caught, tot = part_c_tamper(csv_path, seed)
    print(f"  Tamper detection ................ {pct(caught, tot)}  ({caught}/{tot})")
    print("=" * 66)


if __name__ == "__main__":
    run()
