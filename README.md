# KisanCert — Neuro-Symbolic Entitlement-Compliance Auditor for Agricultural Credit

**Course:** SWE3004 — Software Design and Development Project (VIT)
**Student:** Hariharan S · 22MIS0340
**Domain:** Artificial Intelligence — Machine Learning (Neuro-Symbolic AI / RegTech)

> Private repository. This project describes an invention intended for a patent filing;
> keep it private until the provisional application is filed.

## The problem

Indian banks routinely deny Kisan Credit Card (KCC) / priority-sector farm loans using
CIBIL credit scores, even though such farmers are legally entitled under RBI PSL / KCC /
MISS norms — a documented national problem (Karnataka ordered banks to stop using credit
scores for farm loans; ~154k KCC rejections reported). Existing AI credit systems only
produce **statistical** explanations (e.g. SHAP: "credit_score contributed −0.29"). A
statistic cannot name the governing rule, cannot be independently audited, and cannot
*stop* an unlawful denial.

## What KisanCert does

Given a farmer's application and the bank's (neural) decision, KisanCert:

1. predicts default risk with a neural model (**Layer 1**);
2. evaluates the case against RBI KCC/PSL/MISS rules encoded as executable Prolog
   predicates (**Layer 2**);
3. binds the decision to the **specific controlling statutory clause** (**Layer 3**);
4. **blocks** an unlawful denial of an entitled farmer before it is issued, escalating
   it to mandatory human review (**Layer 3 gate**);
5. issues a **cryptographically verifiable compliance certificate** the farmer can use to
   appeal (**Layer 4**), and can re-verify any certificate / the whole ledger (**Layer 5**);
6. serves it all through a FastAPI backend + web UI (**Layer 6**).

The symbolic entitlement engine and the certificate are the contribution; the neural
model is deliberately secondary (it simulates the bank's risk engine).

## Architecture

```
Farmer application + bank decision
  → [L1] XGBoost risk model  (+ native SHAP top-driver)
  → [L2] SWI-Prolog entitlement engine  (KCC/PSL/MISS rules → controlling clause)
  → [L3] Binding + constraint-gate  (block unlawful denial → mandatory review)
  → [L4] Certificate  (SHA-256 hash-chain + Ed25519 signature, SQLite ledger)
  → [L5] Verify  (re-walk chain, detect any tamper)
  → [L6] FastAPI + web UI
```

## Results (`python3 -m eval.evaluate`, 1000 sampled applications)

| Metric | Result |
|---|---|
| Rule fidelity — PSL entitlement | 100.0% (1000/1000) |
| Rule fidelity — collateral-free | 100.0% (1000/1000) |
| Farmer-protection rate (entitled thin-file not left denied) | 100.0% (200/200) |
| Lawful-denial preservation (genuine denials upheld) | 100.0% (518/518) |
| Gate effectiveness (unlawful denials blocked) | 100.0% (82/82) |
| Certificate tamper-detection | 100.0% (100/100) |

These are **deterministic by design**: unlike a statistical classifier, regulatory
compliance is exact — the Prolog engine reproduces the regulation, so entitlement and
gating are correct by construction. The value is the *auditable, verifiable certificate*,
not a probabilistic score. The neural model (XGBoost) reports AUC ≈ 0.71 on the noisy
synthetic default target; it only supplies the bank-style decision + SHAP driver.

## Data

No public loan-level KCC dataset exists, so `src/data/augment.py` generates a
rule-consistent synthetic dataset and records the **ground-truth** controlling clause and
lawful decision for every row — which is what makes the fidelity/gating metrics above
measurable. The pipeline is dataset-agnostic and can be pointed at UCI German Credit /
Home Credit once agri attributes are joined.

Regulatory constants encoded (verified current, 2025): KCC collateral-free limit
₹2,00,000 (eff. 1 Jan 2025); MISS subvented crop-loan limit ₹5,00,000; effective farmer
rate 4% (7% − 3% prompt-repayment incentive).

## Run it

```bash
# 1. install
python3 -m pip install -r requirements.txt          # Python deps
brew install swi-prolog libomp                       # SWI-Prolog + OpenMP (macOS)

# 2. build data + model
python3 -m src.data.augment -n 5000                  # -> data/synth/kcc_applications.csv
python3 -m src.model.train                           # -> models/risk_xgb.json

# 3. evaluate + test
python3 -m eval.evaluate
python3 -m pytest

# 4. run the web app
python3 -m uvicorn src.api.main:app --port 8077
#   open http://127.0.0.1:8077  → try the "Entitled farmer, thin file" preset
```

## API

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/audit` | audit an application, issue a certificate |
| POST | `/api/verify` | verify a certificate object |
| GET | `/api/ledger/verify` | verify the whole certificate chain |
| GET | `/api/health` | liveness |

## Layout

```
src/data/augment.py     synthetic agri-credit dataset + ground truth
src/model/train.py      XGBoost risk model + native SHAP driver
src/rules/kcc_psl.pl    RBI KCC/PSL/MISS rules (Prolog)
src/rules/engine.py     pyswip wrapper + inference trace
src/gate/gating.py      constraint gate (block unlawful denials)
src/pipeline.py         end-to-end audit orchestrator
src/cert/certificate.py hash-chained, Ed25519-signed certificate + SQLite ledger
src/cert/verify.py      per-certificate + whole-chain verification
src/api/main.py         FastAPI backend
src/api/static/         web UI
eval/evaluate.py        metrics harness
tests/                  pytest suite
```

## Novelty (patent hook)

Verified against prior art: existing AI-credit explanation patents/products (Zest AI,
Block, Capital One, Equifax) explain decisions only via statistical attributions. None
anchors a decision to a named statutory clause, uses a symbolic rule engine, or issues a
verifiable compliance certificate for **farmer entitlement**. Protectable: (1) the
decision-to-statute binding, (2) the verifiable compliance certificate as a concrete
technical artifact (Section 3(k)-friendly), (3) constraint-gated inference that blocks
unlawful denials before issuance, (4) statutory conflict resolution.
