# KisanCert — Project Status

**SWE3004 Software Design and Development Project · Hariharan S · 22MIS0340**
**Guide:** Dr. Priya V · **Status as at:** 5 October 2026

---

## 1. Where the project stands

Every one of the six layers proposed at Review 1 is implemented, integrated and under
test. The system runs end to end: an application, a lender's decision and the date it was
taken go in; a lawful outcome bound to a citable provision comes out, with a signed
certificate written to an append-only ledger that any party can verify without the
lender's model or data.

Since Review 2 the work has gone in four directions.

1. **Real data.** The evaluation population is no longer invented. It is drawn from the
   NSS 77th round (58,035 households) and cross-checked against the Agriculture Census
   2015-16 (146.45 million holdings), and the risk model is benchmarked on real repayment
   outcomes.
2. **Seven more defects, each found by a different kind of evidence.** Defect 11 came out
   of boundary-testing the instrument registry; 12 out of giving the corpus real decision
   dates; 13 out of auditing what happens downstream when the registry grows; 14 out of
   running the browser interface against a real ledger; and 15 to 17 out of an
   adversarial pass over the inputs. **Defect 16 is the one that mattered most:** a
   decision date written `01/09/2026`, the ordinary Indian format, silently produced
   "no instrument in force" and left a protected tenant farmer refused.
3. **Everything declared partial at Review 2 is now complete** — key rotation and
   revocation, API hardening, and supersession chains for every rule family.
4. **A new property: reproducibility.** An assessment re-run after the law has moved on
   reproduces its certificate byte for byte.
5. **A free-text reason classifier, and a negative result worth more than the feature.**
   The lender-adapter extension point is now partly built (see section 5). Real refusal
   text was harvested to test it — 35 phrasings from SLBC agendas, RBI working-group and
   Ombudsman reports, fetched and machine-checked verbatim — and the result was that the
   safe confidence floor had to rise from 0.93 to 0.99, leaving the classifier accurate in
   its ranking (31/35) but silent on 16 of 17 real cases. The floor was not lowered to
   improve the number. A third known gap, `kcc_registered`, was also found by reading the
   code and is recorded rather than patched.

| Evidence | Review 1 | Review 2 | Now |
|---|---:|---:|---:|
| Automated tests | 28 | 63 | **586** |
| Independent golden cases | 12 | 22 | **22** |
| Instruments encoded | 5 | 10 | **14** |
| Rule families with a supersession chain | 0 | 5 of 7 | **7 of 7** |
| Temporal assertions | 0 | 8 | **66** |
| Evaluation tracks | 3 | 4 | **6** |
| Real households behind the corpus | 0 | 0 | **58,035** |
| Risk-model AUC on real outcomes | — | — | **0.82** |

---

## 2. The data question, answered

This was the weakest part of the project and it is now the strongest.

### Three real sources

| Source | Size | Supplies |
|---|---|---|
| **NSS 77th round**, Situation Assessment of Agricultural Households 2019 (NSO, MoSPI, Report No. 587) | **58,035 households** | State, landholding, farmer category, loan amount, income, tenancy |
| **Agriculture Census 2015-16** (DAC&FW, All India Report) | **146.45 m holdings** | Independent cross-check at the 2-hectare PSL boundary |
| **UCI Statlog German Credit** (DOI 10.24432/C5NC77) | **1,000 real outcomes** | Risk-model benchmark |

`src/data/extract_real.py` rebuilds all nine tables from the published PDFs and asserts
each against the figure the report prints (₹74,121 mean outstanding loan, 69.6%
institutional share, 86.08% small and marginal, 9,30,935 hundred agricultural
households). Nothing is transcribed by hand.

### The finding that justifies the project

NSS 77 Statement 5.8 — where agricultural households' credit actually comes from:

| Size class (ha) | Institutional | Moneylenders |
|---|---:|---:|
| **< 0.01** | **28.0%** | **56.0%** |
| 1.01 – 2.00 | 70.8% | 20.3% |
| **4.01 – 10.00** | **80.5%** | **14.4%** |

A **52-point spread in access to formal credit**, rising monotonically across every
class up to ten hectares, running in the opposite direction to the 10%-of-ANBC sub-target the Priority Sector Directions set
for small and marginal farmers. The households the regulation names most explicitly —
landless cultivators covered by KCC Master Circular para 4 — are the ones the formal
system reaches least.

### What no dataset has, and what was done about it

No public dataset records an Indian lender's **decision** together with the
**adverse-action reason code** for a refusal. That is the input this system audits.

So three fields are modelled, and the modelling is constrained rather than free:
`credit_score` is latent, and **its distribution per size class is fitted so that the
share of applicants obtaining credit reproduces the institutional share NSS Statement 5.8
measured for that class.** Part E of the harness reports the result — largest deviation
**0.94 points** on access, **0.57 points** on the size-class distribution, and 87.95%
small-and-marginal against the Agriculture Census figure of 86.07% derived from a
completely separate enumeration.

**Expect the question "is this real data or synthetic?"** The answer: the population is
real and every marginal traces to a named statement in a named government report; the
lender's decision layer is modelled because it does not exist in public anywhere, and its
one free parameter is fitted to a real measured quantity. That is not the same thing as a
synthetic corpus, and Part E is there so the claim can be checked rather than believed.

---

## 3. Requirement completion

### Functional requirements

| # | Requirement | State | Evidence |
|---|---|---|---|
| FR1 | Accept an application, the lender's decision, and the ground given for a refusal | **Done** | `KisanCert.audit(...)`; `POST /api/audit` |
| FR2 | Derive KCC eligibility, PSL entitlement, collateral-free status, subvention eligibility, effective rate | **Done** | `kcc_psl.pl`; B1 agreement 100% on all four flags |
| FR3 | Identify the controlling provision and return its citation, date and legal weight | **Done** | B1 clause binding 100% (1000/1000); golden 22/22 |
| FR4 | Detect every breach that holds, including breaches alongside an approval | **Done** | `violation/3`; golden G02, G05, G17 |
| FR5 | Block a refusal on an impermissible ground, substitute the lawful outcome, escalate | **Done** | `apply_gate`; gate effectiveness 100% (56/56) |
| FR6 | Issue a hash-chained, digitally signed certificate for every audited decision | **Done** | SHA-256 chain + Ed25519; tamper detection 100% (100/100) |
| FR7 | Verify a certificate and re-walk the ledger, reporting the first broken link | **Done** | `verify_certificate`, `verify_chain`, now key-registry aware |
| FR8 | Expose audit, verify and ledger-verify over an interface usable by a caseworker | **Done** | FastAPI + browser form + 6 further endpoints |

### Non-functional requirements

| # | Requirement | State | Evidence |
|---|---|---|---|
| NFR1 | Correctness — identical facts always yield the same controlling provision | **Done** | Deterministic derivation; Part F proves it byte-for-byte |
| NFR2 | Auditability — verification needs neither the lender's model nor its data | **Done** | `verify.py` takes a certificate and a 32-byte key |
| NFR3 | Integrity — any alteration to a stored certificate is detectable | **Done** | 100% detection across six mutated fields |
| NFR4 | Traceability — every clause emitted resolves to a named instrument | **Done** | `test_every_clause_has_a_real_citation` walks all clause ids |
| NFR5 | Performance — a single audit completes well within interactive time | **Done** | **5.4 ms** (p95 6.0 ms), warm engine, 200 runs |
| NFR6 | Maintainability — regulatory constants declared in one place | **Done** | Constants and registry at the top of `kcc_psl.pl`; registry now extensible at run time |
| NFR7 | Portability — open-source components on a standard workstation | **Done** | SWI-Prolog, XGBoost, FastAPI, `cryptography`, poppler |

**All 8 functional and all 7 non-functional requirements from the Review-1 proposal are
implemented and evidenced.**

---

## 4. Defects 11 to 19, found since Review 2

Each was found by a different kind of evidence rather than by a failing test, which is
the pattern the earlier ten followed. All seven are now covered by regression tests.
Defects 15 to 17 came out of an adversarial pass over the inputs. Defects 18 and 19 came
out of downloading the circulars and reading each encoded rule against the paragraph it
cites — the check the project claims for itself, carried out independently. Of 25 encoded
items, **23 matched the published text exactly and 2 did not**. The rule-by-rule table is
in [RULE_PROVENANCE.md](RULE_PROVENANCE.md).

### Defect 11 — the registry's own date boundary

`controlling_clause/3` placed its cut on `psl_entitled/1` **before** attempting the
clause lookup. Where no priority-sector instrument was in force on the decision date the
lookup failed with the cut already taken, the predicate failed outright, and the wrapper
silently substituted `("deny", "RETAIL/creditworthiness")`.

Two wrong outputs followed. A priority-sector-entitled farmer's certificate **cited the
lender's own credit policy** at `lender_policy` weight while recording `psl_entitled:
true` on the same certificate. And where the lender had **approved**, the record reported
the lawful decision as **deny**.

Fixed three ways: the cut moved after the lookup; COLL-10 (RPCD.PLFS.BC.No.85/05.04.02/
2009-10) and PSL-16 (RBI/FIDD/2016-17/33) registered so the pre-2020 period is citable;
an explicit `REGISTRY/no-instrument-in-force` clause carrying `weight: none` where the
registry genuinely holds nothing. The engine now raises `EntitlementDerivationError`
instead of defaulting, so a gap can never reach a certificate disguised as a conclusion.
**36 new assertions across 10 registry boundaries.**

### Defect 12 — a direction applied before it was issued

Giving the corpus real decision dates immediately produced 13 disagreements per 1,000
rows between the Prolog engine and the Python labeller. All 13 had one cause: the
labeller had **no validity window on the state advisories at all**, so it was applying the
Maharashtra credit-score direction of **June 2024** to refusals dated **2020 and 2021**.

The Prolog engine, which does test `in_force/2`, had it right. This is the failure the
project exists to catch — law applied on a date it did not govern — occurring inside the
project's own evaluation code. State advisories now carry windows like every other
instrument.

**This is the most useful thing the two-implementation check has done, and it is the
answer to "why is B1 100%?"** It is 100% because the two implementations agree — and
until this week they did not.

### Defect 13 — clause detail did not follow the registry

Every certificate carries the predicate that was tested, the value observed, the
threshold and the margin. `clause_detail` chose those by matching whole clause
identifiers against a hardcoded list, so **every instrument added to the registry fell
through to a credit-score predicate**. Three consequences, all on the face of a
certificate:

- a pre-2019 collateral demand quoted a **₹1,60,000 threshold when the ceiling in force
  was ₹1,00,000**;
- a PSL-16 entitlement was described as *"credit_score < 600 (lender credit policy)"*;
- so was `REGISTRY/no-instrument-in-force`, which is the one clause that exists precisely
  to say that nothing governed the decision.

Dispatch now keys on the clause *family* — the part of the identifier after the
instrument tag — so a new version of a rule inherits its family's detail. Where a family
genuinely has no predicate-level detail, the certificate says so instead of substituting
one. The collateral ceilings are declared once in `pipeline.py` and bound to the rule
base by a test, so the two cannot drift. 7 new tests, one of which walks every registered
clause and fails if any of them claims a credit-score test that was not applied.

The shape of this defect is the same as 11: **a silent fallback**. Both are now a raise
or an explicit marker.

### Defect 14 — an isolated authority overwrote the shared signing key

Found by running the browser interface: the ledger reported **CHAIN BROKEN**.

`CertificateAuthority._new_key` wrote the unsuffixed key pair to the module-level
`KEY_DIR` constant rather than to the instance's own `key_dir`. Constructing an authority
against a temporary directory — which the key-rotation tests do — and rotating its key
therefore **overwrote the project's signing key**, and the certificates already in the
project ledger could no longer be verified, because the key that signed them no longer
existed.

Two fixes, and the second matters more than the first:

1. Key paths now derive from `self.key_dir`. A test constructs an isolated authority,
   rotates and revokes, and fails if a single byte of the shared key directory changed.
2. **The verifier was reporting the wrong thing.** Those records were *intact* — their
   contents still matched their hashes and the chain through them was unbroken. What was
   missing was the key. Saying "invalid signature — not issued by the trusted authority"
   told a reader the record had been tampered with, when the only thing lost was an
   attribution. `verify_certificate` now returns an `integrity` verdict of **intact**,
   **altered** or **unattributable**, and `verify_chain` counts unattributable records
   separately from problems rather than declaring the ledger broken.

The distinction is the project's own thesis applied to itself: *"this record was edited"*
and *"I cannot prove who issued this record"* are different statements, and a compliance
system that confuses them is making an accusation it cannot support.

---

### Defects 15, 16 and 17 — the adversarial pass

The system had never been tested against inputs designed to break it. Three defects came
out of an afternoon of doing so, and the middle one is the most serious found in the
project's life.

**15 — Prolog terms were built as text with no escaping.** Facts *and* queries were
assembled by f-string interpolation with only `'{v}'` quoting. A state recorded as
`Jammu's` left an unterminated quoted atom that the reader could not recover from; a
decision date carrying a closing bracket turned `active_clause/3` into a conjunction
calling `active_clause/2`. Thirty-six crafted payloads were tried across five fields and
the deny ground. **None forged an outcome and none left a fact behind** — the reader
rejected them all, so this was never a route to a false legal conclusion. It was
nonetheless a system that could be broken by an apostrophe in a place name. Every value
now passes through `_atom`, which escapes the backslash before the quote so that a
trailing backslash cannot escape the closing delimiter.

**16 — a malformed decision date silently selected the wrong law.** Every temporal
comparison in the rule base is a lexical comparison between date strings, which is exactly
right for ISO 8601 and silently wrong for anything else:

| Decision date | What happened | Consequence |
|---|---|---|
| `2026-09-01` | correct | refusal blocked, cites KCC-MC/4 |
| **`01/09/2026`** | sorts **before every instrument** | **no instrument in force — the tenant farmer is left refused** |
| `garbage` | sorts **after every instrument** | judged under the 2027 Directions |
| `9999-99-99` | sorts after everything | judged under the 2027 Directions |

Neither errored. Each produced a confident, plausible-looking answer on a certificate
that recorded the malformed string as `law_as_at`. `01/09/2026` is the ordinary way a date
is written in India, so this is not an exotic input — it is the one a caseworker would
most plausibly type. It defeated the protection the system exists to provide, on the
project's own flagship case, and it did so quietly.

The date is now validated at the single boundary every derivation passes through, and at
the two registry lookups the API exposes directly. Anything that is not an ISO calendar
date is refused with `InvalidDecisionDate` and a 422, never interpreted. 26 tests.

**17 — a non-certificate produced a 500.** Submitting an object with no payload to
`/api/verify` raised `KeyError`. "This object cannot be checked" and "this certificate
fails verification" are different answers, and only the second is about the record;
reporting the first as a server fault confuses them. `require_certificate_shape` now
raises `MalformedCertificate` → 422.

The pattern across 11, 13, 16 and 17 is one thing: **a silent fallback where there should
have been a refusal.** Each produced an answer rather than an error, and three of the four
put something wrong on a certificate. They are all now raises.

---

## 5. Everything Review 2 listed as remaining

| Review-2 item | State now |
|---|---|
| **Key management** — rotation and revocation not built | **Done.** Dated key registry with the same shape as the instrument registry: identifier, validity window, status. `key_id` sits inside the signed payload, so a certificate cannot be re-attributed. `rotate_key()` supersedes; `revoke_key()` records the date and reason. A revoked key does not invalidate a record — the signature still verifies and the verifier *reports* the revocation, which is what a grievance officer needs. 8 tests. |
| **API hardening** — no authentication, rate limiting or per-user log | **Done.** API keys from `$KISANCERT_API_KEYS` (never from a file), per-caseworker token-bucket rate limiting, and an append-only audit log recording who asked what and what the auditor answered. 6 tests, including one that fails if a literal key is ever committed — and one that checks that guard actually catches a key. |
| **More instruments** — MISS has no supersession chain | **Done.** MISS FY 2024-25 (RBI/2024-25/59) registered alongside FY 2025-26, plus COLL-10 and PSL-16 from defect 11. **All 7 rule families now have at least two versions**, tested. 14 instruments. |
| **A lender adapter** | **Partly built, and honestly reported.** `REASON_CODE_MAP` matched exact strings only, so free text — which is what a bank actually writes — fell through untestable and the farmer silently lost protection. A TF-IDF character n-gram classifier now reads a ground from free text, wired into `resolve_ground` strictly *after* the exact-code lookup, so a recorded code always wins, and recorded as `ground_source: classified_from_text` with `ground_inferred: true`. Verified effect: "Applicant could not furnish land ownership documents" now triggers KCC-MC/4 where it previously passed through. **But:** 35 refusal phrasings were then fetched from SLBC agendas and RBI reports and machine-checked verbatim, and they pushed the safe confidence floor from 0.93 to 0.99 — at which the classifier acts on only 1 of 17 real actionable phrasings. It is safe and nearly silent, and the committed summary says so. A real integration still needs one bank's code set. |
| **Anonymised real decision records** | Still the binding constraint, and still a data-access problem. The population is now real; the decision layer is not. TRL 5 needs records through a lead bank or NABARD. |

---

## 6. Test and evaluation summary

```
pytest ............................. 586 passed
Golden cases (independent) ......... 22/22
Corpus B1 (deployment path) ........ 100% on all nine measures, n=1000
Corpus B2 (fallback path) .......... 94.5% binding, 74.0% ground match
Certificate tamper detection ....... 100% (100/100)
Temporal: governing clause ......... 53/53 at every registry boundary
Temporal: outcome by date .......... 13/13
Corpus calibration vs NSS 77 ....... max deviation 0.94 points (access)
Corpus vs Agriculture Census ....... 87.95% SMF vs 86.07% published
Reproducibility after new law ...... 5/5, payload byte-identical
Risk model, real outcomes .......... AUC 0.82  (UCI German Credit)
Risk model, in-domain .............. AUC 0.65  (modelled label)
Audit latency ...................... 5.4 ms (p95 6.0 ms)
```

**Read these in order of weight.** The 22 golden cases and the 66 temporal assertions are
hand-written from instrument text and can genuinely fail. Part E is an external check on
the corpus. The German Credit AUC is the only model figure measured on outcomes this
project did not generate. B1 is a consistency check between two implementations of one
reading — worth something, since it caught defect 12, but not evidence that the reading
is right.

---

## 7. Completion assessment

| Scope area | Weight | Done | Notes |
|---|---:|---:|---|
| L1 risk model | 10% | 100% | Deliberately ordinary; now benchmarked on real outcomes |
| L2 symbolic engine + instrument registry | 25% | 100% | 14 instruments, 7 of 7 families chained, runtime-extensible |
| L3 binding and gate | 15% | 100% | One-directional gate, over-protection removed |
| L4 certificate ledger | 15% | 100% | Dated key registry, rotation and revocation |
| L5 verification | 10% | 100% | Per-certificate, whole-chain and key-registry aware, offline |
| L6 API and interface | 10% | 100% | Auth, rate limiting, per-caseworker audit log |
| Evaluation harness | 15% | 100% | Six parts; corpus calibrated to 58,035 real households |

**All 15 requirements from the Review-1 proposal are implemented and evidenced. The
software scope is complete.**

Field validation against live lender decision records is **outside the deliverable scope
of this project** and always was: no such dataset is public, and obtaining one requires an
institutional arrangement with a lead bank or NABARD. It is the defined step from TRL 4 to
TRL 5 and belongs on the roadmap, not in the completion denominator.

### What a deployment would still need

1. **A lender adapter** mapping one bank's adverse-action code set onto `REASON_CODE_MAP`.
2. **Anonymised live decision records** for field validation — the TRL 5 step.
3. **Instruments beyond the fourteen encoded** — MISS is notified yearly, and state
   advisories beyond Karnataka and Maharashtra would widen coverage. Both are registry
   entries, not code.

---

## 8. Demonstration script

```bash
python3 -m pytest                  # 586 passed
python3 -m src.data.real_sources   # the real tables, on one screen
python3 -m eval.evaluate           # all six parts
export KISANCERT_API_KEYS="priya:$(openssl rand -hex 24)"
python3 -m uvicorn src.api.main:app --port 8077
```

1. **`python3 -m src.data.real_sources`** — open with the data. The access gradient (28%
   to 80.5%) is the problem statement in one table, from a survey of 58,035 households.
2. **Part E of the harness** — the corpus reproduces that survey to within 0.94 points,
   and lands within 2 points of the Agriculture Census on a boundary the Census measured
   independently.
3. **"Tenant farmer + collateral"** in the browser — refusal blocked and escalated, citing
   KCC Master Circular para 4, with a collateral breach recorded alongside. Point out
   `ground_source: recorded_reason_code`.
4. Clear the reason code and re-run — the ground is now inferred and an amber warning
   appears. The B1/B2 gap in one click.
5. **"Same facts, judged in 2024"** — the identical collateral demand raises no breach.
6. **Part F** — add an instrument at run time, re-run an earlier audit, payload hash
   unchanged. This is the claim that a compliance record can be re-checked years later.
7. **Verify certificate**, then **Tamper test**. Then `curl localhost:8077/api/keys` to
   show rotation and revocation status.

Expect **"why is B1 exactly 100%?"** The answer is §4: it is 100% because two
implementations of the same reading agree, and until defect 12 was fixed they did not.
The golden cases and the temporal assertions are where the engine can actually fail.

Expect **"is the dataset real?"** The answer is §2: the population is real and every
marginal traces to a named statement in a named government report; the decision layer is
modelled because it exists nowhere in public, and its free parameter is fitted to a real
measured quantity, with Part E reporting how well.
