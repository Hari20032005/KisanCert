# KisanCert — Neuro-Symbolic Entitlement-Compliance Auditor for Agricultural Credit

**Course:** SWE3004 — Software Design and Development Project (VIT)
**Student:** Hariharan S · 22MIS0340
**Domain:** Artificial Intelligence — Machine Learning (Neuro-Symbolic AI / RegTech)

> Private repository. The project is intended for a patent filing, so keep it private
> until the provisional application is on file.

## The problem

Farmers who qualify for priority-sector credit get refused because a lender's scoring
model reads a thin credit file as high risk. The rules do not allow that. Loans up to
₹2,00,000 are collateral-free, the KCC scheme covers tenant farmers, oral lessees and
share croppers, so lack of land title is not a lawful ground either, and Karnataka and
Maharashtra have both told banks in writing to stop using credit scores for farm loans.
The gap is enforcement, not the rule.

Existing software does not close it. A KCC scoring model predicts default probability;
SHAP reports which input moved it. Neither asks whether the refusal is lawful, names the
provision that settles it, or stops the refusal before it reaches the farmer.

## What it does

Given an application and a lender's decision, KisanCert:

1. takes the **ground** the lender recorded for a refusal (**L1**);
2. evaluates the case against RBI KCC / PSL / MISS rules encoded as Prolog predicates,
   each resolving to a **citable circular** that was **in force on the decision date**
   (**L2**);
3. binds the decision to the controlling provision (**L3**);
4. **blocks** an impermissible refusal before issuance and escalates it (**L3 gate**);
5. issues a **hash-chained, Ed25519-signed compliance certificate** (**L4**) that a holder
   of the issuer's public key can verify offline with the Python verifier (**L5**);
6. serves the whole thing over an API and browser UI, with authentication, rate
   limiting and a per-caseworker audit log (**L6**).

It also catches breaches that survive an approval — collateral demanded below the
₹2,00,000 ceiling, or interest charged above the 7% concessional rate.

### Three properties that took work to get right

**The ground comes from the lender, not from a model.** The engine's primary input is the
lender's own recorded adverse-action reason code. Reading the ground off the risk model's
largest SHAP contribution is a *fallback*, it is marked `ground_inferred` on the
certificate, and the evaluation below measures exactly what it costs.

**The law is applied as it stood on the decision date.** Instruments carry a validity
window, so a ₹1,80,000 collateral demand is lawful when judged as at June 2024 (the
ceiling was ₹1,60,000) and a breach when judged as at September 2026 (₹2,00,000). The
same machinery hands KCC decisions over to the RBI (Kisan Credit Card) Directions, 2026
on 1 January 2027 without any code change.

**An assessment can be re-checked years later and give the same answer.** The registry is
data, not program: a new circular is asserted into it and takes effect at its own
effective date, with no rule rewritten and no model retrained. Because the version
actually applied is bound into the signed payload, re-running an audit after the law has
moved on reproduces the certificate byte for byte. Part F of the harness adds an
instrument at run time and checks exactly that.

## The data

Three real datasets, each doing a job the others cannot, and one thing that does not
exist anywhere. Provenance for every figure is in [`data/real/SOURCES.md`](data/real/SOURCES.md);
`src/data/extract_real.py` rebuilds every table from the published PDFs, so the numbers
can be checked against the source documents rather than taken on trust.

| Source | Size | What it supplies |
|---|---|---|
| **NSS 77th round** — Situation Assessment of Agricultural Households, 2019 (NSO, MoSPI, Report No. 587) | **58,035 households** | State, landholding, farmer category, loan amount, income, tenancy — and the exclusion gradient below |
| **Agriculture Census 2015-16** (DAC&FW, All India Report) | **146.45 million holdings** | Independent cross-check on the landholding distribution at the 2-hectare PSL boundary |
| **UCI Statlog German Credit** (Hofmann, DOI 10.24432/C5NC77) | **1,000 credit files, real outcomes** | Benchmarks the risk model against repayment outcomes this project did not generate |

### The finding the whole system rests on

NSS 77 Statement 5.8, where agricultural households' outstanding credit actually comes
from, by size of holding:

| Size class (ha) | Institutional | Moneylenders | Mean outstanding loan |
|---|---:|---:|---:|
| **< 0.01** | **28.0%** | **56.0%** | ₹26,883 |
| 0.01 – 0.40 | 62.5% | 21.1% | ₹33,220 |
| 0.40 – 1.00 | 64.0% | 22.9% | ₹51,933 |
| 1.01 – 2.00 | 70.8% | 20.3% | ₹94,498 |
| 2.01 – 4.00 | 73.0% | 19.9% | ₹1,75,009 |
| **4.01 – 10.00** | **80.5%** | **14.4%** | ₹3,26,766 |
| All sizes | 69.6% | 20.5% | ₹74,121 |

A household possessing under a hundredth of a hectare — a landless cultivator, the
category KCC Master Circular para 4 covers by name — takes 28% of its credit from
institutions and 50.3% from professional moneylenders alone. A household with four to ten
hectares takes 80.5% from institutions. A **52-point spread**, rising monotonically across every class up to ten hectares,
running in the opposite direction to the 10%-of-ANBC sub-target the Priority Sector
Directions set for small and marginal farmers.

[`docs/PROBLEM_RESEARCH.md`](docs/PROBLEM_RESEARCH.md) sets this out in full, and
[`docs/EXPLAINED_FROM_SCRATCH.md`](docs/EXPLAINED_FROM_SCRATCH.md) explains the whole
project from zero — start there if you have never seen it.

### What no dataset has

No public dataset anywhere records, at loan level, an Indian lender's **decision** on an
agricultural credit application together with the **adverse-action reason code** recorded
for a refusal. That record is exactly what this system audits. It sits inside lenders'
origination systems and is not published.

So the evaluation corpus is generated — but calibrated, not invented. State, landholding,
farmer category, loan amount, income and activity are all drawn from the tables above.
Three fields are modelled, and marked as modelled everywhere they appear:

| Field | How it is constrained |
|---|---|
| `credit_score` | Latent. Its mean per size class is **fitted so that the share of applicants who obtain credit reproduces the institutional share NSS Statement 5.8 measured for that class.** The score is invented; the access rate it produces is real. |
| `bank_decision` | Follows from the score and the prudential test, under the same calibration. |
| `deny_reason_code` | Category mix set by hand. No published distribution exists for Indian agricultural credit. |

Part E of the harness reports how close the result is. Currently: within **0.94 points**
on access, **0.57 points** on the size-class distribution, and 87.95% small-and-marginal
against the Agriculture Census figure of 86.07% — which comes from a separate enumeration
of 146 million holdings, not from the survey the corpus was drawn from.

## Instruments encoded

Every clause identifier resolves to a real instrument, with the paragraph number wherever
that number has been checked against the published text.

| Tag | Instrument | In force | Weight |
|---|---|---|---|
| COLL-10 | Credit Flow to Agriculture – Waiver of Margin/Security Requirements, RPCD.PLFS.BC.No.85/05.04.02/2009-10 (₹1,00,000) | 2010-06-18 → 2019-02-07 | binding |
| PSL-16 | Master Direction – PSL Targets and Classification, RBI/FIDD/2016-17/33, FIDD.CO.Plan.1/04.09.01/2016-17 | 2016-07-07 → 2020-09-04 | binding |
| KCC-MC | Master Circular – KCC Scheme, RBI/2018-19/10, FIDD.CO.FSD.BC.No.6/05.05.010/2018-19 (para 4 eligibility, para 12 security). The earlier 2017 Master Circular, RBI/2017-18/4, has the same para 4 and is **not encoded**: the registry holds no KCC rule before this date | 2018-07-04 → 2027-01-01 | binding |
| KCC-D26 | RBI [Commercial Banks – Kisan Credit Card (KCC) Scheme] Directions, 2026, RBI/FIDD/2026-27/402, FIDD.CO.FSD.BC.No.04/05.05.010/2026-27, issued 19-06-2026 (commercial banks only; RRBs, SFBs and rural co-operatives have separate Directions, not encoded) | 2027-01-01 → | binding |
| COLL-19 | Collateral free agricultural loans, RBI/2018-19/118, FIDD.CO.FSD.BC.No.13/05.05.010/2018-19 (₹1,60,000) | 2019-02-07 → 2025-01-01 | binding |
| COLL-24 | Collateral free agricultural loans, RBI/2024-2025/96, FIDD.CO.FSD.BC.No.10/05.05.010/2024-25 (₹2,00,000) | 2025-01-01 → | binding |
| PSL-20 | PSL Directions, 2020, FIDD.CO.Plan.BC.5/04.09.01/2020-21 | 2020-09-04 → 2025-04-01 | binding |
| PSL-25 | RBI (PSL – Targets and Classification) Directions, 2025, RBI/FIDD/2024-25/128, FIDD.CO.PSD.BC.13/04.09.001/2024-25 (para 9.1(A)(v), para 9.4) | 2025-04-01 → | binding |
| MISS-2425 | Modified Interest Subvention Scheme FY 2024-25, RBI/2024-25/59, FIDD.CO.FSD.BC.No.8/05.02.001/2024-25 | 2024-04-01 → 2025-04-01 | binding |
| MISS-2526 | Modified Interest Subvention Scheme FY 2025-26, RBI/2025-26/193, FIDD.CO.FSD.BC.No.10/05.02.001/2025-26 (₹3,00,000 ceiling, 7% rate, 3% PRI → 4% effective; allied ₹2,00,000) | 2025-04-01 → | binding |
| KA-ADV | Karnataka Finance Department letter to SLBC on non-use of credit scores. **Date approximate**: the earliest report found is dated 26 Dec 2020, so 2020-01-01 is probably about a year early | c. 2020 → | state advisory |
| MH-ADV | Maharashtra direction to banks on CIBIL scores for crop loans (reported by All India Radio, 25 Jun 2024) | 2024-06-25 → | state advisory |
| LENDER | Lender credit policy — recorded so prudential refusals cite a named basis, not a statute | — | lender policy |
| REGISTRY | Not an instrument. Marks a decision whose governing rule family had nothing in force on its date, so the record says so instead of borrowing a provision | — | none |

A binding direction outranks a state advisory, which outranks the lender's own policy, and
the certificate records which applied. The MISS FY 2025-26 ceiling stays at ₹3,00,000: the
Union Budget 2025-26 announced ₹5,00,000, but the Cabinet approval of 28 May 2025
continued the scheme at ₹3,00,000.

## Results

Six tracks, and they do not carry equal weight.

**A. Independent golden cases** — 22 cases hand-written from the instrument text,
independent of the data generator, so the engine can genuinely fail them.

```
passed 22/22
```

**B. Calibrated corpus** (5,000 applications, 1,000 sampled), run twice over the same
rows. Each row carries the date its own decision was taken, drawn across 2019 to 2027, so
the corpus exercises supersession rather than judging everything under one day's law.

```
B1  Deployment path: lender's decision + recorded reason code
  PSL entitlement agreement ......... 100.0%  (1000/1000)
  Collateral-free agreement ......... 100.0%  (1000/1000)
  Subvention agreement .............. 100.0%  (1000/1000)
  Small/marginal agreement .......... 100.0%  (1000/1000)
  Clause binding accuracy ........... 100.0%  (1000/1000)
  Farmer-protection rate ............ 100.0%  (56/56)
  Lawful-refusal preservation ....... 100.0%  (279/279)
  Gate effectiveness ................ 100.0%  (56/56)
  Approvals never worsened .......... 100.0%  (665/665)

B2  Fallback path: no decision, no reason code (ground inferred)
  Inferred ground matches record ....  74.0%  (248/335)
  Clause binding accuracy ...........  94.5%  (945/1000)
  Farmer-protection rate ............  98.2%  (55/56)
```

**C. Certificate integrity** — `Tamper detection 100.0% (100/100)` under field mutation: no
false negatives for post-issue field edits by a party without the signing key. That follows
from SHA-256 and Ed25519 by construction, so it is a regression check, not a finding. It
does not test truncation of the ledger, re-issue by the key holder, or checking in another
programming language (see the limits below).

**D. Law in force on the decision date** — `53/53` governing-clause assertions at every
registry boundary, plus `13/13` outcome cases where the same facts are judged on
different dates.

**E. Corpus calibration** — how closely the generated population matches the published
marginals. Largest deviation: **0.94 points** on access to formal credit, **0.57 points**
on the size-class distribution.

**F. Reproducibility after the law has moved on** — `5/5`. An assessment is made, a new
instrument effective *after* that decision date is added to the registry at run time, and
the assessment is made again. The certificate payload is byte-identical.

Plus **717 tests passing** (718 collected; one is opt-in), an audit in **5.4 ms** (p95 6.0 ms, 200 runs, warm engine), and two AUC figures:

```
Risk model, UCI German Credit (real outcomes, one split) ... AUC 0.82   (about 0.78 over 100 splits)
Risk model, in-domain corpus (modelled label)  ............. AUC 0.65
```

### What the numbers mean, honestly

**B1 is a consistency check, not external validation.** The corpus labels come from a
Python mirror of the same reading of the same circulars that the Prolog rule base
encodes. Two implementations agreeing is worth something — it caught defect 12 below —
but it is not evidence that the reading is right. **The 22 golden cases are the
meaningful test**, because they are written by hand from the instrument text and can
genuinely disagree with the engine.

**B2 flatters the fallback.** In this corpus the recorded reason code is a function of
the same features the risk model sees, so the model can learn it. A real lender's
adverse-action code comes from its own policy and would agree less often. Read 74.0% as
an *upper bound* — and even there, the inferred ground is wrong in one refusal in four.

The fallback used to be unable to reach the ground the project protects most. It names
the model's largest SHAP feature, and the model's column is `landholding_acres` while
the rule base tests `landholding`, so a tenant farmer refused with no reason recorded,
whose largest driver was landholding, reached the rules as a ground none of them tests
and the refusal stood. The two names are now aligned (`MODEL_FEATURE_TO_GROUND` in
`src/pipeline.py`, covered by `tests/test_ground_vocabulary.py`). Nothing the evaluation
reports changes: B2 is identical to the digit, and the deployment path never uses the
fallback. Measured on the 5,000-row corpus with the model `src.model.train` produces: of
118 refusals recorded as `landholding` the fallback named it for none before and for 8
now (`credit_score` 75, `farmer_category` 25, other features 10). Over all 1,713
refusals it matches the recorded ground 77.8% of the time, against 66.6% for always
guessing `credit_score`. It is still a last resort and still marked inferred, and it can
only escalate a refusal, as an inferred `credit_score` ground already did; the lender's
recorded code and the text classifier below remain the paths that protect. The exact
counts move with the XGBoost build.

**The German Credit AUC is the one figure here measured against real repayment outcomes,
and it is not evidence about Indian farm lending.** The 0.82 is a single 75/25 split
(seed 42, 250 test rows) of 1,000 credit files from a German bank of the 1970s. Over 100
random 75/25 splits the mean is about 0.78 (SD about 0.03) and the seed-42 split sits at
roughly the 90th percentile or above, so 0.82 is a favourable draw; the 95% bootstrap interval on that one split is
about 0.76 to 0.88. The in-domain 0.65 is measured against a label this project generated,
and it sits near the ceiling that label's own noise sets (the generator's true logit
scores 0.684 on this corpus), so it says nothing about the world. The risk model is
deliberately ordinary either way: it stands in for the lender's engine, nothing is claimed
for it, and in particular it is not claimed to predict farm-loan repayment in India. Its
`farmer_category` input represents a lender whose engine may use tenancy, as a test
scenario, not as a recommendation.

**One ground is accepted but never tested — a third known gap.** `KNOWN_GROUNDS`
contains `kcc_registered`, but no entry of `REASON_CODE_MAP` reaches it and no violation
rule tests it: `kcc_registered/2` occurs once in the rule base, as a precondition of MISS
interest subvention, which the rule base itself notes is *not* a precondition of priority
sector entitlement. The consequence is measurable. A PSL-entitled owner-cultivator with
1.5 acres and a clean record, refused solely for not holding a KCC, comes back
`final_decision: deny`, `unlawful_denial: False`, **no violations** — the gate never
fires. Under PSL-25 that refusal looks unlawful, because priority-sector entitlement does
not require KCC registration. No rule has been written for it, because there is no
instrument text in hand that settles it, and inventing one is the error that defects 18
and 19 were about. It is recorded here and pinned by a test instead. This sits alongside
the two gaps in `eval/real_cases.py` (no Tamil Nadu standing direction; a cooperative's
no-objection demand is not a *reason* at all).

The certificate is tamper-evident against parties who cannot re-sign the chain: editing a
field breaks its hash, and a hash an editor recomputes carries no valid signature unless
they hold the issuing key. It does not attest that the facts entered were true. It assumes
the issuing key is held honestly, and the key registry records rotation and revocation so
a reader can at least see whether it was. Truncating the ledger, or re-issuing a record
under the same sequence number, is detectable only through third-party copies or an
externally anchored head; neither exists yet, so if the lender runs the instance, the
lender is the adversary this does not defend against. The ledger is hash-chained, signed
and append-only by convention, in the spirit of git and of the signed-checkpoint idea
behind Certificate Transparency; unlike Certificate Transparency it has no Merkle
inclusion or consistency proofs, no independent monitors and no witnesses.

**The verifier never takes its key from the certificate.** An earlier build verified a
certificate against the `issuer_pubkey` printed on it whenever the registry did not know
its key id, so an outsider could sign with their own key, print that key, and be told
`intact`. The key now comes only from the registry or from a public key the reader pins
out of band (`?pinned_pubkey=` on `/api/verify`). An unknown key is **UNVERIFIED**, and
`unattributable` means exactly that: the hash matches the contents, but a hash can be
recomputed by anyone, so the record is not shown to be unaltered and its issuer is not
established. A genuine record with a missing key and a forgery look the same here.

Offline verification today means a Python caller holding the certificate and the pinned
32-byte public key; the console verifies on the server. Checking in another language
would need a standard canonical JSON (RFC 8785), which is planned and would change the
signed bytes. The signature is a cryptographic one, designed to support admissibility of
an electronic record under section 63 of the Bharatiya Sakshya Adhiniyam; it is not
claimed to be a statutory electronic signature under section 3A of the Information
Technology Act, it makes no claim of non-repudiation, and none of this has been reviewed
by counsel.

**Records signed before 25d61e2 still verify.** That commit made the canonical JSON fold a
whole-number decimal (`0.0` becomes `0`) so the console's Verify stopped calling untouched
certificates altered. It also changed the bytes hashed for every landless applicant's
record, where `landholding_hectares` is `0.0`, so a ledger written before it failed
`verify_chain` with "hash mismatch" on those records. The verifier now accepts a record
whose hash matches either encoding (`content_encoding` in `src/cert/verify.py`), reports
how many records used the original one (`n_legacy_encoding`), and warns on each. The two
encodings differ only in how a whole-number decimal is written, so a changed value still
changes the hash under both, and the signature is checked as before; new records are
signed in the folded form only. One limit remains: a legacy record whose `0.0` has been
rewritten as `0` by something with a single number type has lost its original bytes and
cannot verify. It verifies wherever its decimals arrive as written, which covers the
ledger walk, the farmer's page and a direct post of the stored JSON.
(`tests/test_legacy_encoding.py`)

## Two interfaces, two readers

The **caseworker console** at `/` is dense on purpose: clause identifiers, the instrument
registry, the ledger, the audit log. Its user is a grievance-desk officer or a lender,
because the system's inputs — the lender's decision, its recorded adverse-action code,
the decision date — are things only they hold.

The **farmer certificate** at `/certificate/<n>` is for the other reader: the person the
certificate is about, who will carry it to a grievance forum. One printable page, large
type for a phone held outdoors, the bank's stated reason in plain words, what the rule
says, where to take it, and a QR code an officer can scan to verify it.

**A known gap in the authenticated configuration.** The page itself is public, but it reads its data from
`/api/certificate/N` and `/api/qr/N`, which are keyed like every other endpoint, and the page sends no key.
So with `KISANCERT_API_KEYS` set the page loads and has nothing to show; in the open demo configuration it
works. Making the endpoints public would let anyone read every certificate by counting 1, 2, 3, so the right
design is an unguessable per-certificate link (for example a token derived from the certificate's hash in
the URL the QR code carries). That is not built, and `tests/test_farmer_page_needs_a_key.py` pins today's
behaviour so the gap cannot move unnoticed.

Available in **English, हिन्दी, ಕನ್ನಡ, मराठी and தமிழ்** — the three States with
documented credit-score incidents, plus Hindi. **The citation is never translated.**
Clause identifiers and circular numbers stay in English exactly as the Reserve Bank
published them, because a translated circular number is worse than useless to the officer
who has to look it up. Every non-English rendering carries a visible caution that the
translation has not been checked by a native speaker; English is authoritative.

## Run it

**The fastest way to understand the system is the notebook.** `KisanCert_Walkthrough.ipynb`
runs the project from the data up to a signed certificate, one cell at a time, using the
real code rather than a simplified copy. Open it and run top to bottom:

```bash
python3 -m ipykernel install --user --name kisancert --display-name "KisanCert (Python 3.10)"
jupyter lab KisanCert_Walkthrough.ipynb
```

Select the **KisanCert (Python 3.10)** kernel. Section 12 is a playground: change the
application, the decision, the reason or the date, and re-run.



Everything below is wrapped in `./demo.sh` — run `./demo.sh check` before a review, and
see [`docs/DEMO_SCRIPT.md`](docs/DEMO_SCRIPT.md) for a twelve-minute walkthrough.

```bash
python3 -m pip install -r requirements.txt
brew install swi-prolog libomp poppler      # macOS; poppler supplies pdftotext

# On a fresh clone, `./demo.sh setup` runs the three generator steps below that are
# missing (corpus, risk model, reason classifier) and nothing else.
python3 -m src.data.fetch_real           # the two source PDFs (~72 MB)
python3 -m src.data.extract_real         # rebuild every real table from them
python3 -m src.data.augment -n 5000      # calibrated corpus + ground truth
python3 -m src.model.train               # German Credit benchmark + in-domain model
python3 -m eval.evaluate                 # all six parts
python3 -m src.model.train_reason_classifier   # optional: free-text refusal reasons
python3 -m pytest                        # 718 collected, about 80 s; set KISANCERT_SKIP_EXHAUSTIVE=1 to skip the 20 s Prolog grid

python3 -m uvicorn src.api.main:app --port 8077
# http://127.0.0.1:8077
#   "Tenant farmer + collateral"    -> refusal blocked, cites KCC-MC para 4
#   "Same facts, judged in 2024"    -> same collateral demand, no breach
```

`fetch_real` and `extract_real` only need running once; the extracted tables are
committed, so the corpus and the evaluation work without the download.

To run the API the way a deployment would, with authentication, rate limiting and a
per-caseworker audit log:

```bash
export KISANCERT_API_KEYS="priya:$(openssl rand -hex 24)"
python3 -m uvicorn src.api.main:app --port 8077
```

With no keys configured the service runs open and says so on startup. Keys are read from
the environment and are never written to a file in this repository.

Useful endpoints beyond the form:

```bash
curl "localhost:8077/api/instruments?on_date=2024-06-01"   # registry as at a date
curl  localhost:8077/api/keys                              # issuing keys and their status
curl  localhost:8077/api/calibration                       # the published marginals
curl  localhost:8077/api/ledger/verify                     # re-walk the whole chain
curl -X POST -H 'Content-Type: application/json' -d @cert.json \
      "localhost:8077/api/verify?pinned_pubkey=<64 hex characters>"   # a certificate from another ledger
curl  localhost:8077/api/audit-log                         # who asked what, and the answer
```

## Layout

```
data/real/              real tables extracted from the published PDFs + SOURCES.md
src/data/fetch_real.py  downloads the NSS 77 and Agriculture Census reports
src/data/extract_real.py  rebuilds every real table from those PDFs
src/data/real_sources.py  the empirical distributions the corpus is drawn from
src/data/augment.py     calibrated corpus + dated ground-truth labels + reason codes
src/rules/kcc_psl.pl    RBI rules + temporal instrument registry (Prolog)
src/rules/engine.py     pyswip wrapper, citations, violations, trace
src/gate/gating.py      constraint gate (one-directional)
src/pipeline.py         end-to-end audit orchestrator, ground resolution
src/model/train.py      XGBoost risk model + UCI German Credit benchmark
src/model/reason_classifier.py  free-text refusal reason -> ground, with abstention
src/model/train_reason_classifier.py  its held-out evaluation and committed summary
src/cert/certificate.py hash-chained, Ed25519-signed ledger + dated key registry
src/cert/verify.py      per-certificate and whole-chain verification
src/api/                FastAPI backend + browser UI
src/api/security.py     API keys from the environment, rate limit, audit log
src/api/explanations.py plain-language certificate text in 5 languages
src/api/static/farmer.html  the farmer-facing certificate page
eval/golden_cases.py    22 independent hand-written cases
eval/real_cases.py      8 fact patterns reconstructed from reported incidents
eval/reason_classifier_summary.json  the classifier's evaluation, with its limits
data/reasons/           refusal phrasings, one provenance tier per row
eval/evaluate.py        six-part evaluation harness
tests/                  718 pytest cases: the core suite, the classifier, concurrency,
                        verifier trust, Hypothesis properties, boundary mutants, and
                        tests/prolog/ (an exhaustive plunit grid over the rule base)
```

## Free-text refusal reasons

`REASON_CODE_MAP` matches exact strings, so `no_land_title` is tested and
`patta not available` is not: the text passes through, no rule matches, and the farmer
loses a protection without anyone being told. `src/model/reason_classifier.py` reads a
ground from the words (TF-IDF over character n-grams, logistic regression) and plugs into
one place, `resolve_ground()`, strictly after the exact-code lookup.

* It proposes a ground; the Prolog and the gate decide lawfulness, and neither was touched.
  It can only widen what the existing rules can see, never create a refusal.
* It returns only `landholding` and `credit_score`, the two grounds any violation rule
  tests. Everything else, including procedural barriers such as a no-objection
  certificate, is `other`, and for `other` it **abstains** and behaviour is exactly what
  it was before.
* A result is acted on only above a confidence floor (0.99) chosen from held-out data. It
  is recorded as `ground_source: classified_from_text`, `ground_inferred: true`, with the
  probability in `ground_support_note`. No payload field was added; every existing
  certificate hash is unchanged.
* Opt-in: it is used only if `models/reason_classifier.joblib` exists.

**Read the limits before relying on it.** The training data is 274 rows. 35 were fetched
with `curl` from named institutional and press sources — SLBC agendas and minutes, a state
SLBC rejection-reason table, RBI working-group and Ombudsman findings, quoted farmer
speech — and machine-checked to appear verbatim in the saved page. 12 older rows name a
source whose page was never opened. 223 were written by the author, and scores on those
measure self-consistency.

On the 35 fetched rows the correct ground ranks first **31/35 = 88.6%** (95% CI
0.74–0.955) with **zero unsafe decisions**. But adding them pushed the derived floor from
0.93 to 0.99, because nothing lower stays clean on every held-out view once real text is
in — and at 0.99 the classifier acts on only **1 of 17** actionable real phrasings. It is
safe and nearly silent. Ranking the right ground and being confident enough to say so are
different things, and only the first is demonstrated.

Two gaps matter. There is still **no text a bank wrote to an applicant** — a rejection
letter is not public, and a bankers' committee minute is a different register. And the
**regional land-record vocabulary is still author-written**: every fetched page was
searched for `patta`, `adangal`, `pahani`, `7/12`, `khatauni` and the rest, and those
terms appear in land-administration contexts, not as a recorded ground of refusal. That
vocabulary is the part of the classifier that matters most and the part with the least
real evidence behind it.

The numbers, per stratum, and what they do not support, are in
[`eval/reason_classifier_summary.json`](eval/reason_classifier_summary.json) and
[`data/reasons/README.md`](data/reasons/README.md).

## Corrections made after the Review-1 build

Each was found by checking the encoded rule against the published instrument text, and
each is now covered by a regression test.

| # | Was | Now | Instrument |
|---|---|---|---|
| 1 | Small/marginal ceiling compared acres against `2.0` as though acres were hectares, excluding every farmer between 2 and 4.94 acres | 2 hectares, converted from acres | PSL-25 para 9.4 |
| 2 | Priority-sector entitlement capped at the ₹3,00,000 MISS ceiling | No cap; the ₹3,00,000 is the *subvention* ceiling, a separate test | PSL-25 para 9.1(A) |
| 3 | Entitlement required a registered KCC | Farm credit to an individual farmer qualifies; MISS remains KCC-linked | PSL-25 para 9.1(A)(v) |
| 4 | Collateral-free status tested loan size alone, so non-farmers were reported protected | Requires agricultural eligibility | COLL-24 |
| 5 | The gate set the outcome to the lawful outcome unconditionally, so an approval could be converted into a refusal | The gate can stop a refusal, never create one | design |
| 6 | Any refusal of an entitled farmer was treated as unlawful | Only refusals resting on a ground the rules disallow | design |
| 7 | State credit-score advisory applied nationwide | Applies only in Karnataka and Maharashtra | KA-ADV, MH-ADV |
| 8 | Prudential refusals cited `PSL-25/repayment-capacity`, a provision that does not exist | Cites the lender's credit policy at `lender_policy` weight | — |
| 9 | Clause ids were invented (`KCC-MC/eligibility/3.1`) | Real paragraph numbers where verified; `KCC-D26/eligibility` says so where not | KCC-MC para 4 |
| 10 | Instruments were scheme names with no validity window | Full circular numbers with effective-from/until | all |
| 11 | The cut in `controlling_clause/3` fired before the clause lookup, so a decision dated before any priority-sector instrument existed failed the derivation silently and fell back on the lender's own credit policy — on a certificate recording the same applicant as entitled, and reporting a lawful `deny` where the lender had approved | Cut moved after the lookup; COLL-10 and PSL-16 registered so the pre-2020 period is citable; an explicit `REGISTRY/no-instrument-in-force` clause where the registry genuinely has nothing; the engine now raises instead of defaulting | COLL-10, PSL-16 |
| 12 | The corpus labeller applied the Maharashtra credit-score direction of June 2024 to refusals dated 2020 and 2021 — it had no validity window on the state advisories at all | State advisories carry windows like every other instrument. Found by giving the corpus real decision dates: the Prolog engine, which does test `in_force/2`, disagreed with the labeller on 13 of 1,000 rows | KA-ADV, MH-ADV |
| 13 | `clause_detail` matched whole clause ids against a hardcoded list, so every instrument added to the registry fell through to a credit-score predicate: a pre-2019 collateral demand quoted a ₹1,60,000 threshold when the ceiling was ₹1,00,000, and a PSL-16 entitlement was described on the certificate as "credit_score < 600 (lender credit policy)" | Dispatch keys on the clause family, so a new version inherits its family's detail; where a family has no predicate-level detail the certificate says so. Ceilings declared once and bound to the rule base by a test | COLL-10, PSL-16 |
| 18 | **PSL-25 para 9.4(iii) as published covers landless categories only "whose share of landholding is within the limits prescribed for SMFs". The qualifier was dropped**, so a share cropper operating 20 hectares was classified small-and-marginal. Found by re-reading the encoded rule against the downloaded circular | The 2-hectare ceiling now applies to the landless route too. The landless tenant on 0 ha is unaffected — still SMF, still protected | PSL-25 para 9.4(iii) |
| 19 | The MISS ₹2,00,000 allied sub-limit was applied to `animal_husbandry` and `fisheries` only. The circular reads "animal husbandry, dairy, fisheries, bee keeping **etc.**" — an open list — so a bee-keeper recorded as `allied` got the ₹3,00,000 crop ceiling | Sub-limit applies to every allied activity in the vocabulary | MISS-2526 |
| 15 | Prolog facts *and queries* were built by f-string interpolation with only `'{v}'` quoting. A state recorded as "Jammu's" left an unterminated quoted atom the reader could not recover from; a decision date carrying a bracket turned `active_clause/3` into a conjunction. Found by fuzzing the string fields | Every value reaching a term goes through `_atom`, which escapes backslash then quote. 36 injection tests across five fields plus the deny ground. **No attempt ever forged an outcome or left a fact behind** — the reader rejected them all — but a legal-record system must not break on an apostrophe in a place name | design |
| 16 | A malformed decision date **silently selected the wrong law**. Dates are compared lexically, so `01/09/2026` — the ordinary Indian format — sorted before every instrument: nothing in force, no protection, and a tenant farmer refused on absence of title was **left refused**. `garbage` sorted after everything and was judged under the 2027 Directions. Neither errored | `InvalidDecisionDate` raised at the one boundary every derivation passes through, and at the two registry lookups the API exposes; 422 at the API. 26 tests | design |
| 17 | Submitting a non-certificate to `/api/verify` raised `KeyError` and returned 500 — "this cannot be checked" reported as a server fault | `require_certificate_shape` raises `MalformedCertificate` → 422. "Cannot be checked" and "fails verification" are different answers | design |
| 14 | `_new_key` wrote to the module-level key directory rather than the instance's, so an isolated authority rotating its key overwrote the project's signing key — and `verify_chain` then reported the intact records it had signed as "invalid signature", which reads as tampering | Key paths derive from `self.key_dir`, with a test that fails if an isolated authority touches the shared directory. The verifier now distinguishes **intact**, **altered** and **unattributable**: a missing key is not evidence that anyone edited the record | design |

### Found by the pre-review audit (14 October 2026)

Six further defects, each reproduced by running the code and fixed with a regression test,
plus three factual corrections. They are listed apart from 1 to 19, which the project found
in its own development.

| | Was | Now | Test |
|---|---|---|---|
| A | The Prolog engine is one shared object and every audit asserts its facts under the name `app`. Under concurrent requests, two threads gave `NestedQueryError` on 299 of 300 audits and four or more never returned (a macOS run saw 25–40% wrong controlling clauses) | One re-entrant lock around every engine call | `tests/test_engine_concurrency.py` |
| B | The verifier fell back on the `issuer_pubkey` printed on the certificate, so a certificate signed with an outsider's own key returned `ok=True, intact` | The key comes only from the key registry or one the reader pins; unknown means UNVERIFIED | `tests/test_verifier_trust.py` |
| C | Concurrent audits collided on the ledger sequence number: 2 of 30 live audits returned HTTP 500 | One lock around read, sign and insert | `tests/test_ledger_concurrency.py` |
| D | Python 3.11 and later accept `20260901` and `2026-W36-2` as dates, so the lexical comparison against the registry was not protected | Exactly `YYYY-MM-DD`, ASCII digits | `tests/test_kisancert.py` |
| E | The fallback ground comes from the risk model's largest SHAP feature, which is named `landholding_acres`; the rule base tests `landholding`. A tenant farmer refused with no reason recorded, whose largest driver was landholding, reached the rules as a ground none tests and the refusal stood: model attribution could never trigger the tenant-farmer rule, while an inferred `credit_score` ground blocked as a recorded one does | `MODEL_FEATURE_TO_GROUND` aligns the two names. Every evaluation figure is unchanged. Of 118 refusals recorded as `landholding` the fallback named it for none before and for 8 now | `tests/test_ground_vocabulary.py` |
| F | A single hostile request could freeze or kill the whole service. A NUL byte in a text field left a Prolog query unterminated; after any Prolog error the embedded SWI-Prolog drops into its interactive debugger on the next call, which under a terminal waits for the keyboard for ever while holding the engine lock (every caller is stuck behind it) and with stdin closed exits the process. Malformed bodies (`NaN`, an unpaired surrogate) and absurd numbers (`1e308` acres, a 400-digit loan amount) gave HTTP 500 | `debug_on_error` off; control characters escaped, not sent raw; facts retracted in a `finally`; an API 422 that never echoes the input; text capped at 1,000 characters and numbers bounded. 87 hostile requests on two stacks now give no 5xx and the next ordinary request is answered exactly as before | `tests/test_bad_input.py` (129 tests) |

Corrected as well: the PSL-25 Master Direction number (`BC.No.13`, not `BC.No.12`), the
Ombudsman scheme named in the redressal channel (the Reserve Bank - Integrated Ombudsman
Scheme, 2026), and the German Credit label in the benchmark file (the published coding is
1 = good, 2 = bad; the loader recodes it). `docs/` carries the same wording changes: the
Review-2 deck and document, the study guide and the explainer were rebuilt, and the IDF was
edited in place.

## Novelty

Prior art splits four ways. Law-as-logic systems (Sergot et al., *The British Nationality
Act as a logic program*, CACM 1986, DOI 10.1145/5689.5920; OpenFisca; TCS US 10,339,537)
reason about a person from facts a person supplies. Credit scoring for KCC (Panja &
Chowdhury 2026) predicts risk. Adverse-action patents (US 11,922,495 B1 Block;
US 12,050,975 B2) explain a model's decision through SHAP and partial-dependence
attributions. And statutory rules engines for lending — closest of all, **US 7,752,124 B2**
(Mavent / ICE Mortgage Technology) — derive rules from statutes with indexed source
references and prevent non-compliant loans from being funded.

Each ingredient has prior art. Temporal evaluation of law is established (Palmirani and
Brighi 2006; Governatori and Rotolo 2010; OpenFisca's dated parameters; Akoma Ntoso). A
one-way intervention is the idea behind shielding and edit automata (Alshiekh et al.;
Ligatti et al.). Signed, offline-checkable records have been proposed more than once
(Kroll et al., among others). The references should be confirmed before print.

To the best of my search, which was about 35 queries, snippet-based and US-centred, so
that "found none" means not found and is not a proof of absence, none of the works I
found combines, for a single lending decision, an audit against the provision **in force
on the date of that decision**, an intervention that can only escalate a refusal and
never create one, and a signed record whose key a third party can pin. That conjunction,
applied per lending decision over RBI agricultural-credit instruments, is what the filing
claims, and expect it to be called an integration of known parts.
