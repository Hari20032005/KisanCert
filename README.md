# KisanCert — Neuro-Symbolic Entitlement-Compliance Auditor for Agricultural Credit

**Course:** SWE3004 — Software Design and Development Project (VIT)
**Student:** Hariharan S · 22MIS0340
**Domain:** Artificial Intelligence — Machine Learning (Neuro-Symbolic AI / RegTech)

> Private repository. The project is intended for a patent filing, so keep it private
> until the provisional application is on file.

## The problem

Farmers who qualify for priority-sector credit get refused because a lender's scoring
model reads a thin credit file as high risk. The rules do not allow that. A registered
KCC holder within the MISS ceiling holds an entitlement, loans up to ₹2,00,000 are
collateral-free, and the KCC Master Circular covers tenant farmers and share croppers,
so lack of land title is not a lawful ground either. Karnataka told banks in writing to
stop using credit scores for farm loans. The gap is enforcement, not the rule.

Existing software does not close it. A KCC scoring model predicts default probability;
SHAP reports which input moved it. Neither asks whether the refusal is lawful, names the
provision that settles it, or stops the refusal before it reaches the farmer.

## What it does

Given an application and a lender's decision, KisanCert:

1. predicts default risk and extracts the leading ground for refusal (**L1**);
2. evaluates the case against RBI KCC / PSL / MISS rules encoded as Prolog predicates,
   each resolving to a **citable circular** (**L2**);
3. binds the decision to the controlling provision (**L3**);
4. **blocks** an impermissible refusal before issuance and escalates it (**L3 gate**);
5. issues a **hash-chained, Ed25519-signed compliance certificate** (**L4**) that anyone
   can verify offline (**L5**);
6. serves the whole thing over an API and browser UI (**L6**).

It also catches breaches that survive an approval — collateral demanded below the
₹2,00,000 ceiling, or interest charged above the 7% concessional rate.

## Instruments encoded

| Tag | Instrument | Weight |
|---|---|---|
| KCC-MC | Master Circular – KCC Scheme, FIDD.CO.FSD.BC.No.6/05.05.010/2018-19 | binding |
| COLL-24 | Collateral free agricultural loans, RBI/2024-2025/96, FIDD.CO.FSD.BC.No.10/05.05.010/2024-25 (₹2,00,000 ceiling, eff. 01-01-2025) | binding |
| PSL-25 | RBI (Priority Sector Lending – Targets and Classification) Directions, 2025 | binding |
| MISS-25 | Modified Interest Subvention Scheme FY 2025-26 (₹3,00,000 ceiling, 7% rate, 3% PRI → 4% effective; allied activities ₹2,00,000) | binding |
| KA-ADV | Karnataka advisory on not using credit scores for farm loans | state advisory |

A binding direction outranks a state advisory, and the certificate records which applied.

## Results

Two tracks, and they do not carry equal weight.

**Independent golden cases** — 12 cases hand-written from the instrument text, independent
of the data generator, so the engine can genuinely fail them:

```
passed 12/12
```

**Synthetic corpus** (1000 applications) — a consistency check between two implementations
of the same reading, not external validation:

```
PSL entitlement agreement ....... 100.0%  (1000/1000)
Collateral-free agreement ....... 100.0%  (1000/1000)
Subvention agreement ............ 100.0%  (1000/1000)
Clause binding accuracy ......... 100.0%  (400/400)
Model/assumed driver divergence .  81.7%  (402/492)
Farmer-protection rate .......... 100.0%  (240/240)
Lawful-denial preservation ...... 100.0%  (479/479)
Gate effectiveness .............. 100.0%  (128/128)
Certificate tamper detection .... 100.0%  (100/100)
```

Plus 28/28 tests passing and a held-out AUC of 0.70 on the neural model.

### Two honest caveats

The exact figures are **deterministic, not fitted**. Compliance is not a prediction: where
the facts are right, the encoded provision decides the matter. The contribution is a
citable, verifiable record, not a better accuracy number.

The **81.7% divergence figure is a finding against the prototype**, reported deliberately.
Taking the model's leading SHAP contribution as the lender's legal ground for refusal is a
convenience, and it disagrees with a plain reading of the file most of the time. That
proxy is too loose to rest a legal conclusion on. In deployment the lender's own recorded
reason code should feed the same predicate — the engine accepts it unchanged. The
certificate also proves only that a record has not been altered since issue; it does not
attest that the facts entered were true, and it assumes the issuing key is held honestly.

## Run it

```bash
python3 -m pip install -r requirements.txt
brew install swi-prolog libomp          # macOS

python3 -m src.data.augment -n 5000     # synthetic corpus + ground truth
python3 -m src.model.train              # XGBoost risk model
python3 -m eval.evaluate                # golden cases + corpus + tamper
python3 -m pytest                       # 28 tests

python3 -m uvicorn src.api.main:app --port 8077
# http://127.0.0.1:8077  → try "Tenant farmer + collateral"
```

## Layout

```
src/data/augment.py     synthetic corpus + ground-truth labels
src/model/train.py      XGBoost risk model, native SHAP driver
src/rules/kcc_psl.pl    RBI rules + instrument registry (Prolog)
src/rules/engine.py     pyswip wrapper, citations, violations, trace
src/gate/gating.py      constraint gate
src/pipeline.py         end-to-end audit orchestrator
src/cert/certificate.py hash-chained, Ed25519-signed ledger
src/cert/verify.py      per-certificate and whole-chain verification
src/api/                FastAPI backend + browser UI
eval/golden_cases.py    independent hand-written cases
eval/evaluate.py        three-part evaluation harness
tests/                  pytest suite
```

## Novelty

Prior art splits three ways. Law-as-logic systems (Sergot et al., *The British Nationality
Act as a logic program*, CACM 1986, DOI 10.1145/5689.5920; OpenFisca) reason about a person
from facts a person supplies. Credit scoring for KCC (Panja & Chowdhury 2026) predicts risk.
Adverse-action patents (US 11,922,495 B1 Block; US 12,050,975 B2 Capital One) explain a
model's decision through SHAP and partial-dependence attributions.

None of them takes the ground on which an automated lending decision was made, tests it
against the governing provision, stops the decision when the ground is impermissible, and
issues a signed certificate the farmer can carry to a grievance forum. That combination is
what the filing claims.
