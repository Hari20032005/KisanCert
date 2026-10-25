# KisanCert: final review preparation pack

For Hariharan S (22MIS0340) · guide Dr. Priya V · written the night before the final review.
Everything here was checked against the code, the test results and the report as they stand on 14 October 2026.

## How to use this

| Time | Do this |
|---|---|
| 45 min | Read **Parts 1, 2 and 3**. This is the project. If you read nothing else, read these. |
| 30 min | Skim **Part 4** (how each piece works inside) and **Part 5** (the evidence). |
| 45 min | Say **Part 7** (the speech) out loud twice. Do the demo in **Part 8** once, with the real software. |
| 45 min | Answer the **Part 9** questions out loud, without looking. Start with the "Top 12". |
| Tomorrow morning | **Part 12** (checklist). |

**If you only have one hour:** Part 1, the 5-minute speech in Part 7, the Top 12 questions in Part 9, and the checklist in Part 12.

One rule for the whole review: **say what the system does and where it stops.** The strongest thing about this project is that it
states its own weak points. Examiners who find a weak point you did not mention lose trust. Examiners who hear you mention it first gain it.

---

## Part 1. The project in plain words

### One sentence

> When a bank refuses a farmer a loan, KisanCert checks whether the **reason the bank gave** is a reason the law actually allows,
> using the law as it stood **on the day of the decision**; it **stops** the refusal if the reason is not allowed; and it gives the
> farmer a **signed record** naming the rule that was broken.

### The story to tell (Ramesh)

Ramesh farms two acres in Bihar. The land is not in his name: he is a **tenant farmer**. He applies for a ₹1,20,000 crop loan under the
**Kisan Credit Card (KCC)** scheme. The bank refuses and records the reason as **"no land title"**.

But the Reserve Bank of India's KCC Master Circular, **paragraph 4**, says the scheme covers *"tenant farmers, oral lessees and share croppers"*
by name. So "no land title" is a reason the rule was written to remove. Nobody checks. Ramesh does not know the circular exists. He goes to a moneylender.

### Why it matters (the numbers, from a real government survey)

The NSS 77th round (a Government of India survey of **58,035** rural households) asked where farmers' loans come from:

| Land held | Share from banks and co-operatives | Share from moneylenders |
|---|---:|---:|
| Under 0.01 hectare (landless) | **28.0%** | **56.0%** |
| 4 to 10 hectares | **80.5%** | **14.4%** |

A 52-point gap, and it runs the wrong way: the farmers the law protects most explicitly get the least from banks.
**The rules exist. The gap is that nobody checks whether a refusal obeyed them.** That gap is the project.

### What already exists, and what is missing

| Existing software | What it does | What it misses |
|---|---|---|
| Credit scoring | Predicts the chance of default | Never asks whether the refusal was lawful |
| Explainable AI (SHAP) | Says "your credit score mattered most" | Names a number, not a law. Cannot stop anything |
| Rules-as-code engines | Work out *your* entitlement from facts you give | Do not judge *someone else's* decision |
| Loan compliance checkers (US patent 7,752,124) | Check a loan's terms for the lender | No model decision as input; nothing a farmer can carry |

**The missing capability:** take the reason a lender recorded, test it against the provision in force **on that date**, stop the refusal
before it reaches the farmer, and give the farmer a record a third party can verify.

### What you built (six steps)

1. Read the **reason** the bank gave. (The bank's own recorded code first; a text reader or the risk model only as a labelled fallback.)
2. Test it against **RBI rules written as logic**, each rule carrying the dates it was in force.
3. If the reason is **not allowed**, **block** the refusal and send it to a human. The gate can stop a refusal; it can never create one.
4. Write a **signed, hash-chained certificate**.
5. Let anyone holding the issuer's public key **verify** it, with no access to the bank's model or data.
6. Show it on a **caseworker console** and a **farmer's phone page** in five languages.

### What you did *not* build (say this yourself)

- It has **never seen a real bank's loan file** (validated in the lab, "Technology Readiness Level 4").
- **No bank uses it.**
- The bank's decisions in the test data are **modelled**, because no public dataset of Indian loan decisions with reason codes exists.
- It checks the reason a bank *writes down*. A bank that writes a different reason defeats it.

---

## Part 2. Words you must know

Learn these in plain language. Each one is a likely "what is that?".

| Word | Plain meaning |
|---|---|
| **KCC** (Kisan Credit Card) | The RBI scheme that gives farmers short-term crop credit. |
| **PSL** (Priority Sector Lending) | The RBI rule that banks must lend a share of their credit to priority groups, including small and marginal farmers. |
| **Tenant farmer / oral lessee / share cropper** | Cultivators who farm land they do not own. KCC para 4 names all three as eligible. |
| **Master Circular / Master Direction** | An RBI document gathering the rules on a subject. Each has a reference number and a date. |
| **Instrument** | In this project, one such RBI document, stored with the dates it was in force. |
| **Registry** | The table of instruments. It is *data*, not program code, so adding a new circular needs no code change. |
| **In force** | The dates a rule applied. A decision is judged by the rule in force **on the decision date**. |
| **Ground** | The reason given for a refusal, e.g. "no land title" (`landholding`), "low credit score" (`credit_score`). |
| **Adverse-action reason code** | The short code a bank records for why it refused. |
| **Prolog** | A logic-programming language. You write *facts and rules* ("it is a violation if…") and the engine works out the consequences and can show its reasoning. |
| **Neuro-symbolic** | Combining a learned model ("neuro") with written rules ("symbolic"). Here the rules decide and the model assists. |
| **XGBoost** | A standard machine-learning model for table data. Used as a *stand-in for the bank's own risk engine*. It is not the contribution. |
| **SHAP** | A method that says which input moved a model's prediction most. Used only as a labelled fallback to guess a ground. |
| **TF-IDF + logistic regression** | A simple text classifier. Reads a bank's sentence ("could not furnish land documents") and guesses the ground. |
| **Abstain / confidence floor** | The classifier only acts if it is at least 99% sure; otherwise it says nothing. Safe, but it stays quiet most of the time. |
| **Gate** | The step that blocks an unlawful refusal and sends it to human review. One-directional. |
| **Mandatory review** | The gate's output: not "approve", but "a human must look at this". |
| **Hash (SHA-256)** | A fixed-length fingerprint of data. Change one character and the fingerprint changes completely. |
| **Hash chain** | Each record's fingerprint includes the previous record's, like a register where every page quotes the last page's serial number. Alter a page and every later page stops matching. |
| **Digital signature (Ed25519)** | The issuer signs with a **private key**; anyone with the matching **public key** can check the signature. A hash can be recomputed by anyone; a signature cannot be forged without the private key. |
| **Ledger** | The append-only database (SQLite) holding the chain of certificates. |
| **Certificate** | The signed record for one audited decision: outcome, clause, citation, date of law applied, ground, redressal channel. |
| **Intact / altered / unattributable** | The three verification answers (see Part 4.5). |
| **Golden case** | A test written by hand from the circular text *before* the engine ran, so the engine can genuinely fail it. |
| **Ombudsman (RBI)** | The RBI grievance forum. The certificate *names* it; it does not promise it will overturn anything. |
| **TRL** (Technology Readiness Level) | A 1 to 9 scale of maturity. 4 = validated in a laboratory. 5 = validated in a relevant real setting. You are at **4**. |
| **AUC** | A score from 0.5 (useless) to 1.0 (perfect) for how well a model separates two outcomes. |
| **IDF-B** | The Invention Disclosure Form, the first step towards a patent. |

---

## Part 3. Architecture and flow

### The assembly line

An application and a bank's decision go in one end. A lawful outcome and a signed certificate come out the other.

```
 INPUT: the application facts + what the bank decided + the reason it gave + the decision date
   │
   ▼
 L1  GROUND RESOLUTION        What reason did the bank give?
   │   (src/pipeline.py)      1. the bank's recorded code  (always wins)
   │                          2. else a text classifier reads the bank's own words (only if ≥99% sure)
   │                          3. else, where no reason was recorded at all, the risk model's biggest factor
   │                             (always marked "inferred")
   ▼
 L2  SYMBOLIC ENGINE          Is that reason allowed, under the law in force ON THAT DATE?
   │   + DATED REGISTRY       SWI-Prolog rule base: 14 RBI instruments, each with start and end dates
   │   (src/rules/)           → which clause governs → any violation found
   ▼
 L3  THE GATE                 If the refusal rests on a disallowed ground → block it, send to a human.
   │   (src/gate/)            Can stop a refusal. Can NEVER turn an approval into a refusal.
   ▼
 L4  CERTIFICATE + LEDGER     Write the result into a hash-chained, Ed25519-signed ledger.
   │   (src/cert/)
   ▼
 L5  VERIFICATION             Anyone with the issuer's public key checks it: intact / altered / unattributable.
   │   (src/cert/verify.py)
   ▼
 L6  INTERFACES               FastAPI service + caseworker console + farmer's page (5 languages).
     (src/api/)
```

### One case, step by step (Ramesh)

**Input:** tenant farmer, 0 acres, Bihar, loan ₹1,20,000, bank decision **deny**, reason recorded `no_land_title`, decision date 2026-09-01.

| Step | What happens | Result |
|---|---|---|
| L1 | A recorded reason code exists, so use it. `no_land_title` maps to the ground **landholding**. | `ground = landholding`, source = `recorded_reason_code`, **not inferred** |
| L2 | Which instruments were in force on 2026-09-01? The KCC Master Circular (2018) is; the 2026 Directions start 1 Jan 2027. Is he KCC-eligible? Para 4(ii) lists tenant farmers: **yes**. Priority-sector entitled? **yes** (PSL 2025 para 9.1(A)(v)). Is there a violation? Entitled + landless category + refused + ground was landholding + no genuine repayment problem: **yes**. | controlling clause **KCC-MC/4**, `unlawful_denial = true` |
| L3 | The refusal rests on a ground the rules disallow. | `final_decision = mandatory_review`, `gated = true` ("Refusal blocked … escalated to mandatory human review") |
| L4 | Build the payload, hash it with the previous record's hash, sign the hash. | Certificate #1 written to the ledger |
| L5 | Verify: recompute the hash, check the signature against a key the verifier holds. | **intact** |
| L6 | Ramesh opens the certificate page on his phone, in Hindi. | The bank's reason in words, the rule in plain language, where to take it, a QR code |

**About 5 to 6 milliseconds** for the whole audit.

### The four design rules (these are the project's "ideas")

1. **The reason comes from the bank, not from a model.** The bank's own recorded code is the primary input. Guessing it from the model is a fallback,
   it is marked `ground_inferred` on the certificate, and you *measured* how bad it is: it matches the bank's real reason only **74.0%** of the time (an upper bound).
2. **The law is applied as it stood on the decision date.** Every rule carries a start and end date. The same ₹1,80,000 collateral demand is lawful judged
   in June 2024 (the collateral-free ceiling was ₹1,60,000) and a breach judged in September 2026 (the ceiling is ₹2,00,000).
3. **The gate is one-directional.** It can stop a refusal. It can never create one. An auditor that could leave an applicant worse off than the bank did is not an auditor.
   (An early version could turn an approval into a refusal. That was found and fixed.)
4. **When it cannot establish an answer, it refuses to guess.** A date written 01/09/2026 is rejected, not compared. An unknown signing key gives "unattributable", not "intact".

### Where things are in the code

| To see | Open |
|---|---|
| The RBI rules as logic, and the dated registry | `src/rules/kcc_psl.pl` (648 lines) |
| Python bridge to Prolog | `src/rules/engine.py` |
| The pipeline that runs the six steps | `src/pipeline.py` |
| The gate | `src/gate/gating.py` |
| Certificates, ledger, keys | `src/cert/certificate.py` |
| The verifier | `src/cert/verify.py` |
| The risk model and text classifier | `src/model/` |
| The web service and the two pages | `src/api/main.py`, `src/api/static/` |
| The real data and the generated test population | `src/data/` |
| The evidence | `eval/evaluate.py`, `eval/golden_cases.py`, `eval/real_cases.py` |

---

## Part 4. How each piece works inside

### 4.1 The dated registry: "which law applied that day?"

The registry holds **14 instruments**: for example the KCC Master Circular (4 July 2018), three collateral-free-limit circulars (2010, 2019, 2024),
three Priority Sector Lending directions (2016, 2020, 2025), two interest-subvention schemes (FY 2024-25, 2025-26), two state advisories (Karnataka, Maharashtra),
and the 2026 KCC Directions that take over from 1 January 2027. Each carries: a citation, an issue date, a **start date**, an **end date** (or "open"), a legal
**weight** (binding, state advisory, or lender policy) and a **source status** (verified, or date-approximate).

A rule never names a circular. It names a **clause family** ("the collateral-free ceiling"), and the registry picks the version that governed on the decision date:

> *For a given date, the version whose instrument was in force and took effect most recently governs.*

Because the registry is data, adding a later circular is a new entry, not new code. You tested this: add an instrument, re-run an old audit, and the old certificate comes out **byte for byte identical** (Track F).

**Authority ranking:** a binding RBI direction outranks a state advisory, which outranks the lender's own policy. The weight is recorded on the certificate so a reader can see when an outcome rests only on the weaker footing of an advisory.

### 4.2 The rules: what counts as a violation

Four violation rules (V1 to V4 in `kcc_psl.pl`), each tied to a clause family:

1. **Collateral demanded** on an agricultural loan at or below the collateral-free ceiling in force that day.
2. **Entitled farmer without land title refused on the ground of landholding** (KCC para 4).
3. **Entitled farmer refused on a credit-score ground** where a state advisory (Karnataka or Maharashtra) was in force.
4. **Interest charged above the 7% concessional rate** for a subvention-eligible loan (MISS).

**An important exception, on purpose:** a *genuine* repayment problem (a real prior default, or debt above 60% of income) is a lawful ground. The refusal stands.
Being entitled to be *classified* as priority-sector is not an unconditional right to be lent to. An early version treated every refusal of an entitled farmer as unlawful. That was over-protection, and it was fixed.

### 4.3 The gate

If the bank said **deny** and a violation shows the ground is disallowed → `final_decision = mandatory_review`, `gated = true`.
In every other case the bank's decision stands. **No code path turns an approval into a refusal.**
"Mandatory review" is *not* "approve": the bank may still lawfully refuse on another ground, so the system sends it to a human instead of forcing an outcome.
The output also names the redressal channel (the RBI Ombudsman under the 2026 scheme, plus a forum specific to the clause). It *names* the channel; it never promises the Ombudsman will overturn a refusal.

### 4.4 Ground resolution, the text classifier and the risk model

**Order of preference (strict):**

1. A **recorded code** the exact-string map recognises (16 codes). Always wins.
2. The bank's **free text**, read by a classifier, but **only if it is at least 99% sure**. Marked inferred.
3. If the classifier abstains, the unrecognised code **passes through unchanged**. It never falls through to model guessing, because the bank *did* record a reason.
4. **Model attribution**, only where *no reason was recorded at all*. Marked inferred.

**The risk model (XGBoost).** Predicts probability of default from 12 features. It **stands in for the bank's own risk engine**. It is the thing being audited, **not the contribution**. It is deliberately ordinary:
benchmarked on **real** German Credit data (1,000 real loans) it scores **AUC 0.82 on one split and 0.78 on average over 100 splits**; on this project's own generated data it scores 0.65, which only says it learned the generator.
It refuses (`deny`) when its default probability is at least 0.5.

**SHAP.** Names the model's largest input. Used for exactly one purpose: guessing a ground when *no reason was recorded*. It never justifies a legal conclusion.

**The text classifier.** Character n-grams (TF-IDF) plus logistic regression. Trained on 274 phrasings, of which **35 are real refusal sentences** harvested from State Level Bankers' Committee agendas and RBI reports and machine-checked to appear verbatim in the pages fetched.
Result, said honestly:
- It ranks the correct ground first in **31 of 35** real phrasings (88.6%).
- Adding real text forced the safe confidence floor up from 0.93 to **0.99**.
- At 0.99 it acts on only **1 of 17** actionable real phrasings. **It is safe and nearly silent.** You did not lower the floor to improve that number.
This is your one **negative result**, and it is a strength to report, not a flaw to hide.

### 4.5 The certificate, the ledger and verification

**Making a certificate.** The payload holds: the final decision, the controlling clause, its full citation and date, the legal weight, the ground and where it came from, any breaches, the date of law applied, the redressal channel.
Then:

```
h(n) = SHA-256( canonical JSON of {record number, application id, time, payload, h(n-1)} )     h(0) = 64 zeros
signature(n) = Ed25519 sign( h(n) )  with the issuer's private key
```

Each record contains the previous record's hash, so changing **any** earlier record breaks every later link. The key id is *inside* the signed payload, so a record cannot later be re-attributed to a different key.
Keys have validity windows and can be **rotated or revoked**; a revoked key does not invalidate past records, and the verifier reports the revocation.

**Verifying.** Needs only the certificate and the issuer's **32-byte public key**: no bank model, no bank data, no network. Three answers:

| Verdict | Meaning |
|---|---|
| **intact** | The contents match the hash **and** the signature checks out under a key the verifier trusts. |
| **altered** | The contents no longer match the hash: the record was edited. |
| **unattributable** | The hash matches but **no trusted key** checks the signature. This is *not* "nothing was edited": anyone can recompute a hash, so a genuine record with a missing key and a forgery look the same. |

**The verifier never takes its key from the certificate itself.** An early version did, which meant a forger could sign with their own key, print it on the certificate, and be told "intact". That was found in the audit (defect B) and fixed.

### 4.6 The service, the security and the two pages

- **FastAPI** web service: 10 keyed endpoints plus a health check. API keys come from an environment variable (never a file). **Token-bucket rate limiting** per caseworker. An **append-only audit log** records who asked what.
- A global lock serialises the Prolog engine (found necessary in the audit: concurrent requests used to corrupt each other's facts).
- **Caseworker console** (`/`): dense on purpose: clause ids, the registry as at any date, the ledger, the audit log, a Verify and a Tamper-test button.
- **Farmer's page** (`/certificate/N`): plain language, large type for a phone, in **English, Hindi, Kannada, Marathi, Tamil**, with a QR code. The **citation is never translated** (the officer must look up the English circular number). Every non-English version carries a notice that the translation has not been checked by a native speaker.

### 4.7 The data: real where possible, modelled where not

| Source | Size | Used for |
|---|---|---|
| **NSS 77th round** (2019) | 58,035 households | State, landholding, farmer category, income, loan size, tenancy, and the 28% vs 80.5% finding |
| **Agriculture Census 2015-16** | 146.45 million holdings | An *independent* check on the landholding mix |
| **UCI German Credit** | 1,000 real loans with real outcomes | Benchmarks the risk model |

**What does not exist anywhere:** a public dataset of an Indian lender's **decision plus the reason code** on a farm loan. That is exactly what this system audits, and it sits inside lenders' systems.
So the **test population is generated, but calibrated**: the people (state, land, category, loan, income) come from the real tables; the **credit score is fitted** so the share of simulated farmers getting bank credit matches the real NSS share for each land size.
Analogy: you do not know each student's marks, but you know the real pass rate per class, so you generate marks that reproduce the pass rates. The individual marks are invented; the pass rates are real.
How close it lands: **within 0.94 points** on access to bank credit, **0.57 points** on land-size mix, and **87.95% small-and-marginal against the Agriculture Census's 86.07%**, which comes from a separate count.

Every table is **extracted from the published PDFs by a program** that checks each figure against the number the report prints. Nothing was typed in by hand.

---

## Part 5. The evidence: what you measured and what it proves

### The six evaluation tracks

| Track | What it is | Result | What it proves, honestly |
|---|---|---|---|
| **A. Golden cases** | 22 cases written by hand from the circular text *before* the engine ran | **22 / 22** | The strongest test: the engine could have failed. Weakness: the same person wrote the cases and the rules. |
| **B. Corpus** | 1,000 generated applications judged by the engine and by a second implementation | **100%** on all agreement measures; **56/56** protected; **279/279** lawful refusals left standing; **665/665** approvals never worsened | A **consistency** check (two implementations of one reading agreeing), not proof the reading is right. It did catch one real defect. |
| **B2. Fallback** | Same, but with no reason code (ground guessed from the model) | Guessed ground right **74.0%** of the time; clause binding **94.5%** | The fallback is weaker. It flatters itself in this corpus, so read 74% as an **upper bound**. |
| **C. Tamper** | 100 edits to a signed certificate | **100 / 100 detected** | True for edits made **without the signing key**. It does not cover someone who holds the key. |
| **D. Time** | Is the right law chosen at every date boundary? | **53 / 53** boundaries; **13 / 13** outcome-by-date cases | The machinery picks the registry's instrument correctly. It cannot tell if a window in the registry is itself wrong. |
| **E. Calibration** | Does the generated population match the real survey? | within **0.94 pts** (access), **0.57 pts** (size mix) | The population resembles reality on what it was fitted to. It says nothing about real *lender* behaviour. |
| **F. Reproducibility** | Re-run an audit after the registry gains later law | **5 / 5 byte-identical** | Old assessments can be re-checked years later. |

**If asked "why is everything 100%?"** The answer is in Part 9. Short version: compliance is not a prediction; given correct facts and a correct reading, the provision decides, so agreement is expected. The 100% is a consistency check. Track A is where it could fail.

### The test suite

**718 tests** across 14 files; **717 pass and 1 is skipped** (it is opt-in). They include: unit tests; **property tests** (Hypothesis: invariants checked over generated inputs, e.g. "the gate never worsens an approval"); an **exhaustive grid** over the rule base (over half a million combinations); **boundary tests** for every registry date edge; **concurrency tests**; **hostile-input tests**; and tests that fail if a documented claim stops matching the code.

### The defects you found in your own system (25, each with a regression test)

This is your most distinctive material. Lead with it.

- **Defect 16, the worst:** dates are compared as text. A date written **01/09/2026**, the ordinary Indian format, sorted before every instrument in the registry. No law in force, no protection, and a tenant farmer refused for "no land title" was **left refused**. It produced no error. It is now rejected instead of guessed.
- **Defect 5:** the gate could turn an approval into a refusal. Fixed: the gate is one-directional.
- **Defects 18 and 19** (found by reading the circulars word by word): para 9.4(iii) says landless categories count as small farmers only *"whose share of landholding is within the limits"*. The code had dropped the qualifier, so a share cropper farming 20 hectares counted as small. Of 25 encoded items checked word by word, **23 matched exactly and 2 did not**, and both were corrected.
- **Six found in the final audit (A to F):**
  - **A.** Two requests at the same time corrupted each other's facts in the shared Prolog engine: 299 of 300 audits raised errors under concurrency, and with four or more threads some never returned. Fixed with one lock.
  - **B.** The verifier trusted the public key printed on the certificate, so a forger's own key returned "intact". Fixed: it only trusts a registry key or one the reader pins.
  - **C.** Two simultaneous audits collided on the ledger number (2 of 30 failed). Fixed with a lock.
  - **D.** Newer Python accepts `20260901` as a date, so the date check was unprotected. Fixed: exactly `YYYY-MM-DD`.
  - **E.** The risk model calls an input `landholding_acres`; the rules call it `landholding`. So when no reason was recorded, a tenant farmer refused on that ground was never protected. Invisible to every evaluation figure; found by reading. Fixed with a small name map.
  - **F.** One request containing a NUL character could **freeze or kill the whole service** (after a Prolog error the embedded interpreter drops into its debugger and waits for the keyboard while holding the lock). Fixed three ways, and 87 hostile requests now give no server error.
- **The pattern:** four defects were a **silent fallback where a refusal was required**. Each produced a confident wrong answer instead of an error. The design rule that came out of it: *where a derivation cannot establish an answer it must say so, not supply one.*

### The eight real cases

Eight fact patterns reconstructed from real reports (a Maharashtra government order, the Tamil Nadu 2025 farmers' protest, an RBI penalty on a bank for taking collateral it should not have, and others). **Six are addressed. Two are not**, and both are documented:
Tamil Nadu has no standing direction like Karnataka's, so you did not invent one; and a co-operative demanding a **no-objection certificate** is not a *reason* at all, so a reason-based auditor cannot see it.

### What you did this week (good to mention)

You re-read the encoded instruments against **RBI's own web pages**: identifiers, dates and figures matched. That check found things you then fixed: the old demo wording said the KCC circular "did not exist" in January 2018, but a 2017 Master Circular carried the same paragraph 4 (the registry simply starts in July 2018). The demo now says what it shows: the dated registry at work, not a change in the law.
One date is deliberately left alone: the Karnataka advisory starts 2020-01-01 in the registry, but the earliest report of the letter is dated 26 December 2020. It is marked "approximate" on every certificate, and correcting it would shift several headline figures, so it is documented for after the review.

---

## Part 6. What is new, and the patent

### What you can honestly claim as new

> **No reviewed work does all three of these for an individual credit decision:** (1) bind the judgement to a named provision **as that provision stood on the decision date**;
> (2) use a reconciliation that **cannot turn an approval into a refusal**; (3) issue a record that **a holder of the issuer's public key can verify without the bank's model or data**.

The *conjunction* is the novelty: date-bound selection of the rule **plus** cryptographic binding of the version actually applied into a tamper-evident record. Date-stamping alone does not let you re-check an old decision against the law that governed it. Hash-chaining alone does not either. Together they do.

The second contribution is the **one-directional gate** between a learned model and a rule base: the learned side may only widen what the rules can see, never narrow it. This is structural, and measured over the whole corpus rather than asserted.

### Prior art you know about

US 7,752,124 (ICE Mortgage Technology): checks a loan against legal requirements and blocks funding until compliant; no dated instruments, no ranking of authorities, no record issued to the applicant.
US 9,818,087 (ADP): effective-dated benefits rules; no external public instrument, no block on an unlawful outcome, no signed record. In the literature: Sergot et al. (British Nationality Act as logic), Palmirani and Vitali (legal XML with versions), Governatori and Rotolo (defeasible logic), Besold et al. (neural-symbolic survey), Wachter et al. (counterfactual explanations).

### Patent status, said exactly

- You have prepared the **Invention Disclosure Form (IDF-B)**. **Nothing has been filed.** The repository is kept private until a provisional application is filed.
- The IDF itself notes that in India a computer-implemented invention will draw a **section 3(k)** objection ("computer programme per se"), that this is normal for the category and answerable by showing a **technical effect**, and that a **professional prior-art search** should be done before filing.
- Do **not** say "patented" or "patent pending" unless it is. Say "I have prepared the invention disclosure."

---

## Part 7. What to say: the exact speech

Speak slowly. Short sentences. Pause after each number. The full talk is about **7 minutes of speaking plus a 4 to 5 minute demo**. The 5-minute cut is marked at the end.

### 1. The problem (1 minute)

> Good morning. My project is KisanCert. I'll start with a farmer.
>
> Ramesh farms two acres in Bihar, on land he leases. He applies for a ₹1,20,000 crop loan under the Kisan Credit Card scheme. The bank refuses, and records one reason: "no land title".
>
> Here is the problem. Paragraph 4 of the RBI's Kisan Credit Card Master Circular says the scheme covers tenant farmers, oral lessees and share croppers, by name. So the reason the bank gave is a reason that rule was written to remove. But nobody checks. Ramesh doesn't know the circular exists, and he goes to a moneylender.
>
> This is not rare. A Government of India survey of 58,035 rural households shows that a landless cultivator gets 28 percent of his credit from banks and co-operatives and 56 percent from moneylenders. A farmer with four to ten hectares gets 80 percent from banks. The farmers the law protects most explicitly get the least. **The rule is fine. What is missing is anything that checks whether a refusal obeyed it.**

### 2. The gap (45 seconds)

> Existing software doesn't do this. Credit scoring predicts the chance of default. Explainable AI tells you which input mattered: that's a number, not a law. Rules-as-code engines work out *your* entitlement, but they don't judge *someone else's* decision.
>
> Nothing takes the reason a bank gave, tests it against the rule in force on that day, stops the refusal, and leaves the farmer holding something he can carry to a grievance forum. That is what I built.

### 3. The idea and the architecture (2 minutes 30 seconds)

> KisanCert is neuro-symbolic: a learned part and a rule part, with the rules in charge. The risk model is ordinary, and it stands in for the bank's own system. It is the thing being audited, not my contribution. My contribution is the dated rule layer, the gate, and the verifiable record. There are six steps.
>
> **One, the ground.** What reason did the bank give? The bank's own recorded code comes first. If it wrote a sentence, a small text classifier reads it, but only if it is at least 99 percent sure. Only if no reason was recorded at all do we guess from the model, and that is labelled "inferred".
>
> **Two, the rule engine.** The RBI rules are written in Prolog as logic. There are fourteen RBI instruments, each stored with the dates it was in force. So a decision is judged against the law of the day it was made. For example, a ₹1,80,000 loan with collateral taken is lawful in June 2024, because the collateral-free ceiling was ₹1,60,000, and a breach in September 2026, because the ceiling is now ₹2,00,000. Same facts, different answers, because the law moved.
>
> **Three, the gate.** If the refusal rests on a ground the rules disallow, it is blocked and sent to a human. The gate can stop a refusal. It can never create one. No code path turns an approval into a refusal.
>
> **Four, the certificate.** Every result is written to a ledger. Each record is hashed together with the previous one and signed with Ed25519, so changing any record breaks everything after it.
>
> **Five, verification.** Anyone holding the issuer's public key can check a certificate, with no access to the bank's model or data. It answers one of three things: intact, altered, or unattributable.
>
> **Six, the interfaces.** A console for a caseworker, and a phone page for the farmer, in English, Hindi, Kannada, Marathi and Tamil.

### 4. The demo (4 to 5 minutes)

> Let me show it working. *(Follow Part 8.)*

### 5. The evidence (1 minute 45 seconds)

> How do I know it works? Six ways. Twenty-two golden cases, written by hand from the circular text *before* the engine ran: 22 of 22. The right law is picked at all 53 date boundaries in the registry. Tamper detection: 100 of 100 edits made without the signing key. Old assessments reproduce byte for byte after the registry gains later law. A test population of five thousand farmers, calibrated to the real survey to within 0.94 percentage points. And 718 automated tests; 717 pass and one is opt-in.
>
> I want to be clear about what the 100 percent means. Compliance isn't a prediction: given correct facts and a correct reading, the provision decides, so agreement is expected. The corpus check is two implementations of one reading agreeing. That's a consistency check, not validation. **The golden cases are where it could actually fail.**

### 6. What I found wrong in my own system (1 minute)

> I attacked my own system and found 25 defects, each with a regression test. The worst: a date written 01/09/2026, which is normal in India, sorted before every rule in the registry. So no law applied, and a tenant farmer was left refused, with no error at all. Another: the verifier trusted the public key printed on the certificate, so a forger could sign with their own key and be told "intact". And a single request containing one odd character could freeze the whole service. All fixed.
>
> Four of them shared a pattern: a silent fallback where there should have been a refusal. The rule that came out of that is the design rule of the project: where the system cannot establish an answer, it says so instead of guessing.

### 7. Limits and next steps (1 minute)

> The limits. It has never seen a real bank's records; it is at technology readiness level 4, validated in the lab. The bank decisions in my test data are modelled, because no public dataset of them exists anywhere. A bank that writes a different reason code defeats it: it audits what the bank *says*, not what the bank *did*. A co-operative demanding a no-objection certificate isn't a "reason" at all, so it can't see that. The ledger is tamper-evident, not tamper-proof, and today the verifier is Python.
>
> Next: a second person to encode some rules independently from the circular text, native-speaker checks on the translations, and a bank adapter with anonymised real decisions to move to level 5.

### 8. Close (20 seconds)

> The rules already protect these farmers. KisanCert is a way to check that the rules were obeyed, on the date that mattered, and to leave the farmer holding proof. Thank you. I'm happy to take questions.

### The 5-minute version

Say **section 1** (30 seconds, skip the survey numbers except 28 and 80), **section 3** compressed to the six one-line steps (1 minute), **the demo beats 2 and 7 only** (2 minutes), **section 7's first paragraph** (45 seconds), **the close**. That is the problem, the system working, the defect you found, and the limits.

---

## Part 8. The demo: exact clicks and words

### Before you walk in (tomorrow morning)

```bash
cd "/Users/hariharansundaramoorthy/Documents/my projects/kisancert"
pkill -f uvicorn                          # a server started yesterday has the old rule base in memory
rm -f data/ledger.db data/api_audit.db    # empty ledger, so the flagship case becomes certificate #1
./demo.sh serve                           # leave it running; takes about 15 seconds to start
```

- **The evening before**, run `./demo.sh check` once. Expect **717 passed, 1 skipped**, **14 measures at 100%**, **6 of 8 real cases**. Then repeat the two reset lines above so the ledger is empty again.
- Open **two browser tabs**: tab 1 `http://127.0.0.1:8077/` (the console), tab 2 `http://127.0.0.1:8077/certificate/1`.
  **Tab 2 will say "No certificate numbered 1" until you run beat 2.** That is correct. Reload it at beat 5.
- Keep one terminal open in the project folder.
- Keep the **report PDF open** (`docs/SWE3004_Final_Report_KisanCert_22MIS0340.pdf`) as a backup. Chapter 6 has screenshots of every step.

### The beats (say these in your own words; the lines below are the safe version)

**Beat 1. The data (30 seconds).** Terminal: `./demo.sh data`.
> This is why the project exists. Look at the last two columns: a farmer with under a hundredth of a hectare gets 28 percent of credit from banks and 56 percent from moneylenders; four to ten hectares gets 80 percent from banks.

**Beat 2. The flagship case (1 minute).** Tab 1: click the preset **"Tenant farmer + collateral"**, then **Audit decision**.
> A tenant farmer in Bihar asks for ₹1,20,000. The bank refuses and records `no_land_title`. The refusal has been stopped before it was issued and sent for human review, because paragraph 4 of the KCC Master Circular covers tenant farmers by name.

Scroll to **Breaches found**:
> It also found two things the bank did wrong that had nothing to do with the refusal: it demanded collateral on a loan below the ₹2,00,000 ceiling, and it charged 9.5 percent against the 7 percent concessional rate.

If asked where the reason came from: point at **ground_source: recorded_reason_code**: "the bank's own code, not a guess."

**Beat 3. The bank's own words, and the honest negative result (1 minute 30 seconds).** Click the preset **"Refusal in the bank's own words"**, then **Audit decision**.
> A real bank writes a sentence, not a code: "Applicant could not furnish land ownership documents." A text classifier reads it as a land-title ground and the same clause fires. Notice the certificate marks it as read from text, not recorded.

Then type `patta not available` into the reason box and audit again:
> This one abstains. *Patta* is the Tamil Nadu land record. The model ranks it correctly but at 0.987, and my confidence floor is 0.99. I set that floor from real refusal phrasings: below 0.99 it wasn't safe. At that floor it acts on only one real phrasing in seventeen. It's safe and nearly silent, and I didn't lower the floor to look better.

**Beat 4. The same facts on two dates (1 minute 30 seconds).** Click **"Before the registry's KCC rules (2018)"**, then **Compare on another date** and type **2026-09-01**.
> Same farmer, one change: the day it's judged on. In January 2018 my registry holds no KCC rule: the Master Circular I encode is dated July 2018. So there's nothing to test the refusal against; the system finds no breach and says which rule it bound to. I should be precise: a 2017 circular had the same paragraph 4 and I haven't encoded it. On the later date the 2018 circular is in the registry and the refusal is stopped. This shows the dated registry at work.

Then the genuine change in the law (say it, or click **"Same facts, judged in 2024"** and compare to 2026-09-01):
> A real change in the law is the collateral ceiling: ₹1,60,000 until the end of 2024, ₹2,00,000 from 1 January 2025. A ₹1,80,000 loan with collateral taken is lawful in June 2024 and a breach in September 2026.

Optionally click the **Registry** tab and the **2018** button: "Only four of the fourteen instruments applied, and none is a KCC eligibility rule."

**Beat 5. The farmer's certificate (1 minute).** Tab 2: **reload**, then switch to **தமிழ்** or **हिन्दी**.
> This is the other reader: the farmer. Plain language, his own language, on a phone: the bank's reason in words, what the rule says, where to take it, and a QR code the officer can scan. The citation stays in English because the officer has to look the circular up. The amber notice says the translation has not been checked by a native speaker.

**Beat 6. It can't be quietly altered (30 seconds).** Tab 1, bottom of the result: **Verify**, then **Tamper test**.
> Verified: intact. Now I change one field, from "review" to "approve". Altered. Each record includes the previous record's fingerprint, so changing anything breaks the chain from that point. Verifying needs only the certificate and a 32-byte public key.

**Beat 7. A defect in my own system (1 minute).** Terminal: `./demo.sh defect`.
> Dates are compared as text. Watch what happened with 01/09/2026, the ordinary Indian format. It sorted before every rule, so no law applied, and a tenant farmer refused for no land title was left refused, with no error. It now rejects anything that isn't an ISO date instead of guessing. That's one of 25 defects I found and fixed.

**Beat 8. Close on honesty (30 seconds).** Terminal: `./demo.sh real`, stop at the summary.
> Eight fact patterns from real reported incidents. Six are addressed. Two are not, and I've documented both: Tamil Nadu has no standing direction like Karnataka's, and a co-operative demanding a no-objection certificate isn't a "reason" at all. It's at readiness level 4: validated in the lab. The next step needs real bank records.

**Short on time?** Beats 1, 2 and 7. **Asked about machine learning?** Beat 3 only.

### If something goes wrong

| Problem | Do this |
|---|---|
| Page won't load | `pkill -f uvicorn`, then `./demo.sh serve` again, wait 15 seconds. |
| "No certificate numbered 1" on tab 2 | Run beat 2 first, then reload the tab. |
| A rate-limit message | Wait a few seconds (the default is 60 requests a minute). Do not click Audit repeatedly. |
| A 401 error | API keys are set in that terminal. Stop the server and start it again in a fresh terminal. |
| Anything fails on the day | Say "let me show that from the report instead", open Chapter 6 of the PDF, and carry on. Do not debug in front of the examiners. |
| Asked to see more evidence | `./demo.sh evidence` prints all six tracks. |
| Asked to see the rules | Open `src/rules/kcc_psl.pl` and scroll to "INSTRUMENT REGISTRY". |

---

## Part 9. Questions you may be asked, with answers

Answer in your own words, but keep the **facts** exactly as written. Each answer is short on purpose: say it, stop, and let them ask the next question.

### The Top 12 (know these cold)

**1. What problem does your project solve?**
> Farmers who are legally entitled to credit are refused for reasons the RBI's own rules disallow, for example "no land title" for a tenant farmer, which the KCC Master Circular covers by name. Survey data shows landless cultivators get 28 percent of their credit from banks against 80 percent for larger farmers. The rules exist; nothing checks whether a refusal obeyed them. My system checks the reason against the rule in force on the decision date, stops a disallowed refusal, and gives the farmer a signed record.

**2. Where is the AI? What does "neuro-symbolic" mean here?**
> Two parts. The "symbolic" part is the RBI rules written as logic in Prolog; that part decides. The "neural" part is a risk model, which stands in for a bank's own scoring engine and is the thing being audited, plus a small text classifier that reads a bank's free-text reason. Both feed the rule layer and neither overrides it. The contribution is the dated rule layer, the gate, and the verifiable record, not the model.

**3. Why is everything 100 percent? That's suspicious.**
> Because compliance isn't a prediction. Given correct facts and a correct reading of the circular, the provision settles the matter, so two implementations of the same reading agree. The corpus 100 percent is a consistency check, not validation. It did catch a real defect, but a shared misreading would pass it silently. The 22 golden cases, written by hand from the circular text before the engine existed, are where it can actually fail. And where the answer is not 100 percent I report it: guessing the ground from the model is right only 74 percent of the time.

**4. Is the data real or synthetic?**
> Both, and I can say exactly where the line is. The population is real in its structure: 58,035 households from the NSS 77th round, cross-checked against the Agriculture Census's 146 million holdings. The bank's decision and the reason code are modelled, because no public dataset of Indian lenders' decisions with reason codes exists. The one free parameter, the credit score, is fitted so the share of simulated farmers who get bank credit matches the real survey. Track E reports how close it lands: within 0.94 percentage points.

**5. How do you know your reading of the law is right?**
> I checked 25 encoded provisions word by word against the published RBI text: 23 matched and 2 didn't, and both were fixed. This week I re-read the instruments against RBI's own pages. But one person read the circulars, and I haven't had a second person independently re-encode any of it. That is the biggest remaining gap and the first item of future work, and it would take an afternoon.

**6. What stops a bank from just writing a different reason?**
> Nothing, and that's the honest limit: the system audits the ground the bank *records*, not the ground it *acted on*. There is one partial check: it flags a recorded ground that the applicant's own file contradicts, for example "prior default" recorded against someone with no default. I describe that as a mitigation, not a solution.

**7. How does the certificate work? Why can't it be faked?**
> Each certificate's content is hashed together with the previous record's hash, and the hash is signed with a private Ed25519 key. Change any field and the hash no longer matches; recompute the hash and the signature no longer verifies without the private key; and changing an old record breaks every later link. To verify, you need only the certificate and the issuer's public key. Importantly, the verifier never trusts a key printed on the certificate, so a forger signing with their own key gets "unattributable", not "intact".

**8. What is new about it?**
> No work I reviewed does all three of these for an individual credit decision: bind the judgement to a provision *as it stood on the decision date*; use a reconciliation that can never turn an approval into a refusal; and issue a record that a holder of the issuer's public key can verify without the bank's model or data. The combination is the novelty: dated selection of the rule plus cryptographic binding of the version actually applied, so an old decision can be re-checked years later against the law that governed it.

**9. What are its limitations?**
> It has never seen real bank data (technology readiness level 4). A bank can defeat it by recording a different reason. It can't see procedural barriers like a no-objection certificate. The registry starts the KCC rules at July 2018 and one state-advisory date is approximate. The ledger is tamper-evident, not tamper-proof: someone holding the signing key could truncate it. Verification is Python today. And the text classifier is safe but nearly silent: it acts on only one in seventeen real phrasings. All of this is written in Chapter 7.5 of the report.

**10. What did you find wrong in your own system?**
> Twenty-five defects, each with a regression test. The one that mattered most: a date written 01/09/2026 sorted before every rule, so no law applied and a tenant farmer was left refused, silently. Also: the verifier trusted a key printed on the certificate; concurrent requests corrupted each other in the shared engine; and one odd character could freeze the service. Four defects shared one shape, a silent fallback where there should have been a refusal.

**11. Who would use this, and who holds the signing key?**
> The natural users are a grievance desk, a State Level Bankers' Committee, NABARD, a regulator, or a bank's own compliance team. The key holder matters: the certificate proves the record wasn't changed since the issuer signed it, not that the issuer is independent. If a lender runs the instance, the lender is the one party this doesn't defend against. So the intended deployment is an independent party holding the key, which I have not built.

**12. What would you do next?**
> Three things, in order of cost. First, a second reader to write expected outcomes for a sample of cases independently from the circular text: an afternoon, and it closes the biggest credibility gap. Second, native speakers to check the four translations. Third, a lender adapter with anonymised real decision records, which moves the project from level 4 to 5, and is a question of institutional access, for example through NABARD, not of programming. After that: publish the ledger's head hash outside the lender's control, so truncation becomes detectable.

### The problem and the motivation

**Why did you choose farmers and KCC?** Because the rules are explicit, public and dated (so they can be encoded and checked) and the harm is documented: the survey gap, Maharashtra's 2024 order to banks about credit scores, Tamil Nadu's 2025 protests, the RBI's own working group finding that tenant farmers can't get institutional credit.

**Why not just train a model to detect unlawful refusals?** It would need labelled data (decisions marked lawful or unlawful) that doesn't exist, it would give a probability where a citation is needed, and it would have no notion of the date a rule changed. A rule base has none of those problems; its one weakness is that it is only as good as the reading of the circular, which is why I checked it word by word.

**Why not use a large language model?** The output has to be deterministic and citable. An LLM can invent a plausible circular number. Rules in logic give the same answer for the same facts and can show their reasoning. An LLM could help *draft* rules from circular text in future, but every extracted rule would still need a human to confirm it, so the saving is smaller than it first appears.

**Is this just a rules engine?** The rules engine is the base. What is distinctive is the dated registry (a decision is judged by the law of its day), the one-directional gate against a learned model, and the signed, chained record a third party can verify.

**How is it different from rules-as-code tools like OpenFisca or Catala?** Those compute *your* entitlement from facts you supply. This audits *someone else's decision* (the bank's), is date-bound by design, can block, and issues a verifiable record.

**What does the system output for a farmer?** The outcome (e.g. mandatory review), the clause and the full circular citation, the date of law applied, where the ground came from, any breaches, and where to take it (the RBI Ombudsman and a clause-specific forum). It *names* the channel; it never promises an outcome.

### Design questions

**Why Prolog?** The rules are logical relations, not procedures. In Prolog I write what is true ("it is a violation if the farmer is entitled, landless, refused on landholding, and has no genuine repayment problem") and the engine derives the consequences and can show its reasoning. A rule also sits close to the sentence it encodes, which made the word-by-word checking possible.

**Why a "dated registry"?** Laws change. The collateral-free limit was ₹1,00,000 from 2010, ₹1,60,000 from 2019, ₹2,00,000 from January 2025. A refusal must be judged against the law on its own date. Every instrument carries a start and end date, and the registry picks the version in force. Adding a new circular is a data entry, with no code change.

**Why is the gate one-directional?** A compliance auditor that can leave an applicant worse off than the bank did isn't a compliance auditor. An early version could turn an approval into a refusal when a prudential ground held. That is wrong twice over: a bank may lend to anyone it likes, and a permitted reason to refuse never *requires* refusing. Now no code path goes from approve to deny, and I measured it: 665 of 665 approvals untouched.

**What does "mandatory review" mean? Why not just approve?** Because the bank may still lawfully refuse on a *different* ground. The system only knows the recorded ground was disallowed. It blocks that refusal and sends the case to a human, instead of forcing an outcome.

**What if a farmer has a real default?** Then refusal is lawful. A real prior default, or debt above 60 percent of income, is a legitimate ground and the refusal stands. Being entitled to be classified as priority-sector isn't an unconditional right to be lent to.

**What happens when a new RBI circular is issued?** You add one entry to the registry with its dates. Rules resolve by clause family, so no rule is rewritten and no model is retrained. I tested it: adding an instrument and re-running an old audit gives a byte-identical certificate.

**Which date do you use, application or decision?** The decision date, the day the bank actually refused, because that is the law the bank had to obey.

**What if the law is ambiguous?** The system encodes one reading and says so. Where I couldn't verify a paragraph number, the clause id says so instead of inventing one, and every certificate carries a source status ("verified" or "date approximate").

**What if no instrument governs the date?** It says so on the record ("no instrument in the registry was in force; no statutory basis is asserted") rather than borrowing a rule that doesn't govern. A date in the wrong format is rejected, not compared.

### AI and machine-learning questions

**What is the risk model for?** It stands in for the bank's existing scoring engine so there is a decision to audit when none is supplied, and it supplies a fallback ground. It is ordinary XGBoost on 12 features with untuned hyperparameters. I claim nothing for its accuracy; I benchmarked it on real German Credit data (AUC about 0.78 averaged over 100 splits, 0.82 on one split) only so it isn't unmeasured.

**What is SHAP used for?** Exactly one thing: naming a candidate ground when the lender recorded no reason at all. It never justifies a legal conclusion, and the certificate marks any ground obtained this way as inferred.

**How does the text classifier work, and how good is it?** TF-IDF character n-grams plus logistic regression, trained on 274 phrasings, 35 of them real refusal sentences taken from named public sources. On those real ones it ranks the right ground first 31 times in 35 (88.6 percent). But the safe confidence floor had to rise to 0.99, and at that floor it acts on only 1 in 17 real phrasings. I report it as a negative result: safe and nearly silent.

**Why does it abstain so much? Isn't that useless?** A confident wrong reading is worse than silence: it would fabricate a protection finding on a ground the law doesn't cover, and a farmer acting on it at a grievance forum would be worse off. So I chose safety and reported the cost in coverage (21 percent), instead of lowering the floor to make the number look better.

**Why is the fallback only 74 percent?** The model's biggest input doesn't always match the reason a bank wrote. And 74 percent flatters it, because in my corpus the reason code is generated from the same features the model sees. Read it as an upper bound. That is why the recorded code is primary and the fallback is always marked inferred.

### Security and cryptography questions

**Why SHA-256 and Ed25519?** SHA-256 is a standard, widely implemented fingerprint (FIPS 180-4) with no practical collision attacks. I chose Ed25519 over RSA-2048 or ECDSA because a 32-byte public key is small enough to print beside a QR code, and verification needs no certificate chain. It is also fast and deterministic, which avoids the nonce-reuse failures that have hurt ECDSA. I chose a plain hash chain over a blockchain because a chain gives tamper evidence without a distributed consensus the problem doesn't need.

**What is a hash chain? Is this a blockchain?** It is a chain of records where each includes the previous record's hash, so altering one breaks all later ones. It's append-only and signed, "in the spirit of git" and of the signed-checkpoint idea behind Certificate Transparency. It is **not** a blockchain: there's no distributed consensus, no Merkle proofs, no independent monitors or witnesses.

**Can the bank edit the ledger?** Someone who edits a record without the private key is detected. Someone *with* the private key can truncate the ledger or re-issue a record under the same number; that is detectable only through copies held elsewhere or a head hash published outside the lender's control, which doesn't exist yet. I say so in the limitations.

**What if the signing key is compromised?** Keys have validity windows and can be rotated or revoked; the key id is inside the signed payload so a record can't be re-attributed. A revoked key doesn't invalidate past records: the signature still verifies and the verifier reports the revocation.

**Is the certificate legally valid?** I don't claim that. The signature is cryptographic, designed to support the admissibility of an electronic record; it is not claimed to be a statutory electronic signature, I make no claim of non-repudiation, and none of it has been reviewed by counsel.

**What about privacy?** No personal data was used. The test population is generated from published aggregates. The certificate has no name or Aadhaar field; the application id is a reference the bank supplies. I haven't done a formal data-protection assessment, which a real deployment would need.

**How is the API secured?** API keys read from an environment variable (never written to a file), per-caseworker token-bucket rate limiting, an append-only audit log, and bounded inputs: hostile requests (odd characters, absurd numbers, malformed bodies) now give a clean 422 and not a crash. A test fails the build if a key is ever committed.

### Testing and evidence questions

**How do you know it works?** Six evaluation tracks of unequal weight (Part 5), 718 automated tests, 22 hand-written golden cases, boundary tests at every registry date edge, property tests, an exhaustive grid over the rule base, and eight reconstructed real cases. And I report the weak spots: the corpus check is a consistency check, and 6 of the 8 real cases are addressed.

**What is a golden case?** A test whose expected answer was written by hand from the circular text *before* the engine ran, so the engine can genuinely fail it. I have 22 and all pass. Their weakness: I wrote both the cases and the rules.

**What is a property test?** It checks a rule that must always hold over thousands of generated inputs, for example "an approval is never converted into a refusal", instead of a handful of hand-picked cases.

**How many lines of code, and what is the stack?** About 11,500 lines of Python and Prolog including tests (the Prolog rule base is 648 lines). Python 3.10, SWI-Prolog 10 (through pyswip), XGBoost and SHAP, scikit-learn, FastAPI, the `cryptography` library, SQLite. All open source.

**What was the hardest problem?** Making a legal rule base honest about *time* and about *what it doesn't know*: the registry, the refusal to guess, and the audit that found the silent fallbacks.

### Novelty and patent questions

**Is it patentable?** I have prepared the invention disclosure; nothing is filed. In India a software invention draws a section 3(k) objection, which is normal for the category and answerable by showing a technical effect. The technical problem solved is the verifiable reconstruction of a past adjudication under a superseded rule version. A professional prior-art search is needed before filing, and I haven't done it.

**What is the closest prior art?** US 7,752,124 (a loan compliance checker that blocks funding until compliant) and US 9,818,087 (effective-dated benefit rules). Neither has dated external instruments, a ranking of binding against advisory authority, a block on an unlawful outcome *and* a signed record issued to the affected person.

### Deployment and practical questions

**How fast is it? Does it scale?** About 5 to 6 milliseconds per audit on a warm engine. But the Prolog engine is serialised by a lock, so throughput doesn't scale across cores in one process. For a grievance desk assessing cases one at a time that is immaterial; for a bank's whole book the remedy would be a pool of engine processes, which I did not build because I can't test that workload.

**What does it cost?** The software is open source and runs on one ordinary machine. The real cost is human: encoding and maintaining the registry, and having a second reader check it.

**How would a bank plug it in?** A small adapter that maps the bank's adverse-action code set onto my ground vocabulary and sends the decision, the reason code, the facts and the decision date. That adapter needs one bank's real code set, which I haven't had access to.

**Does it cover cooperative banks and RRBs?** The 2026 KCC Directions are issued separately for commercial banks, regional rural banks, small finance banks and rural co-operatives. I encode the commercial-bank version. The others would be new registry entries.

**What about decisions before 2018?** My registry's KCC coverage starts with the July 2018 Master Circular. An earlier 2017 Master Circular has the same paragraph 4 but isn't encoded, so for earlier dates the registry holds no KCC rule and finds no breach. That's a statement about the registry, not about the law of the day.

**What do you mean by "approximate" date?** Two state advisories (Karnataka, Maharashtra) were government letters or directions whose exact dates I couldn't confirm from the originals. They're marked date-approximate on every certificate that cites them. The Karnataka start is probably about a year early, and I've documented that.

### Process and honesty questions

**Did you use AI tools to build this?** Answer this truthfully. If you did, say so plainly, say how, and then show that you understand the design and can defend it, which is what this pack is for. VIT's own code of academic ethics, cited on your certificate page, expects honesty about assistance. Do not claim to have written code you did not write; say what you decided, what you checked, and what you can explain.

**What did you learn?** That a compliance system's worst failure is a confident wrong answer; that evidence comes in different weights and the weak kinds should be labelled; and that reading the source text word by word found errors no test would have.

**What ethical issues are there?** Three design constraints: it must not be able to harm the person it protects (hence the one-directional gate); it must not overstate what it knows (inferred grounds are marked, translations carry a notice, the classifier abstains); and no personal data was used. One risk is unresolved: a certificate that reports a refusal as lawful may be read as endorsing it; the certificate states the finding narrowly for that reason.

**Why does the project matter beyond a degree?** Because the rule already exists and the harm is documented, so the missing piece is cheap checking. If a signed record makes a grievance officer's job easier, farmers get a way to contest a refusal without knowing the circular number.

### Awkward questions

**"Show me the code for the gate."** Open `src/gate/gating.py` and read `apply_gate`: if the bank said deny and a violation shows the ground is disallowed, the final decision becomes mandatory review; in every other case the bank's decision stands.

**"What if I give it a farmer who owns land?"** An owner-cultivator refused on landholding doesn't trigger the land-title rule; refusals on prudential grounds stand. The system only blocks a refusal when the recorded ground is one the instruments disallow for that kind of farmer.

**"So can it prove the bank broke the law?"** No. It flags a refusal whose *recorded* ground the *encoded* instruments disallow, and sends it for human review. It's an aid to a caseworker or a grievance forum, not a verdict.

**"If the signature is cryptographic, why not call it a digital signature under the IT Act?"** Because I haven't claimed that and it hasn't been reviewed by counsel. I use "cryptographic signature" and say what it supports.

**"Why only 22 golden cases? Why only 8 real cases?"** Because each had to be written by hand from the instrument text or a named report, and reviewed. More is better, and a second reader producing more cases independently is exactly my first item of future work.

**"Isn't the test population just made up?"** The people are drawn from real published tables; the credit score and decision are modelled and fitted to a real measured share. I say that everywhere they appear, and Track E checks the fit.

---

## Part 10. Things NOT to say

| Do not say | Say instead |
|---|---|
| "It is 100% accurate." | "It agrees on all the cases I tested. Here is what that does and doesn't show." |
| "It proves the bank broke the law." | "It flags a refusal whose recorded ground the encoded instruments disallow, and sends it for human review." |
| "It's a digital signature, legally binding, admissible, non-repudiable." | "It's a cryptographic signature, designed to support admissibility. Not a statutory e-signature, not reviewed by counsel." |
| "Anyone can verify it." | "Anyone holding the issuer's public key can verify it. Today the verifier is in Python." |
| "Tamper-proof" or "blockchain." | "Tamper-evident. A hash chain, signed. Not a blockchain." |
| "The data is real." (alone) | "The population is real; the bank's decisions are modelled and fitted to a real measured share." |
| "It's patented / patent pending." | "I've prepared the invention disclosure. Nothing is filed." |
| "The KCC circular didn't exist in 2018." | "My registry starts at July 2018. A 2017 circular had the same paragraph 4; I haven't encoded it." |
| "It's used by banks" / "it works in practice." | "Validated in the lab, readiness level 4. Real bank records are the next step." |
| "The AI decides." | "The rules decide. The model assists, and it is the thing being audited." |
| "It overturns the refusal." | "It escalates to a human and names the RBI Ombudsman. It never promises an outcome." |
| "It covers all of India." | "It covers the encoded RBI instruments and two state advisories." |
| "All eight real cases are solved." | "Six are addressed. Two are not, and I've documented why." |
| Anything you can't explain. | "I don't know that precisely; I can tell you what I do know." |

---

## Part 11. Numbers cheat sheet

| What | Number |
|---|---|
| Rural households in the NSS 77th round | **58,035** |
| Institutional credit, landless (<0.01 ha) vs 4 to 10 ha | **28.0%** vs **80.5%** (a 52-point gap) |
| Moneylender share, same two groups | 56.0% vs 14.4% |
| Operational holdings in the Agriculture Census | 146.45 million; small and marginal = 86.07% |
| RBI instruments in the registry | **14** (7 rule families, each with more than one version) |
| Collateral-free ceiling | ₹1,00,000 (2010) → ₹1,60,000 (7 Feb 2019) → **₹2,00,000** (1 Jan 2025) |
| Interest subvention (MISS 2025-26) | 7% rate, ₹3 lakh limit, 1.5% to lenders, 3% prompt-repayment → 4% effective |
| KCC Directions 2026 start | 1 January 2027 (commercial banks) |
| Audit time | about **5 to 6 ms** |
| Golden cases | **22 / 22** |
| Registry date boundaries | **53 / 53** (plus 13 / 13 outcome-by-date) |
| Tamper detection | **100 / 100** (edits made without the key) |
| Reproducibility | **5 / 5** byte-identical |
| Calibration | within **0.94** pts (access), **0.57** pts (size mix); 87.95% vs 86.07% |
| Corpus | 5,000 generated applications (1,000 used in track B) |
| Gate (track B1) | **56/56** protected; **279/279** lawful refusals stand; **665/665** approvals untouched |
| Fallback grounds | right **74.0%**; clause binding **94.5%** |
| Risk model (real German Credit) | AUC **0.82** on one split; **0.78** average over 100 splits |
| Text classifier | trained on 274 phrasings (35 real); floor **0.99**; ranks right ground **31 / 35**; acts on **1 / 17** real |
| Tests | **718** collected; **717 pass**, 1 opt-in skipped; 14 test files |
| Defects found and fixed | **25** (19 before the final audit, A to F in it) |
| Provenance check | 25 provisions word by word: **23** matched, **2** fixed |
| Real cases | **6 of 8** addressed |
| Code size | about **11,500** lines (Python + Prolog incl. tests); rule base 648 lines |
| Readiness level | **TRL 4** |
| Report | 88 pages; 8 chapters; 72 pages from Chapter 1 to References; 7 equations |

---

## Part 12. Checklist

### Tonight

- [ ] Read Parts 1, 2 and 3.
- [ ] Say Part 7 out loud, twice, standing up. Time it.
- [ ] Answer the Top 12 out loud without looking.
- [ ] Run `./demo.sh check` once (about 90 seconds). Expect 717 passed, 1 skipped, 14 measures at 100%, 6 of 8 real cases.
- [ ] Open the report PDF and the Word file once. In Word press **Ctrl+A then F9**, and confirm the Contents and page numbers still look right. (If Word pages differently from the PDF, F9 fixes the numbers.)
- [ ] Charge the laptop. Download nothing new tonight.

### Tomorrow morning

- [ ] `pkill -f uvicorn`
- [ ] `rm -f data/ledger.db data/api_audit.db`
- [ ] `./demo.sh serve` and wait 15 seconds.
- [ ] Open tab 1 (console) and tab 2 (`/certificate/1`, expected to say "No certificate numbered 1" until beat 2).
- [ ] Open a terminal in the project folder, and the report PDF as backup.
- [ ] Sign and date the Declaration and Certificate pages in the printed copy (they have blank Date and signature lines).
- [ ] Take a printed copy of the report if one is required.

### In the room

- Start with Ramesh, not with Prolog.
- Say the limits yourself before they ask.
- If you don't know something, say what you do know. Never invent a number.
- If the demo fails, switch to the report's Chapter 6 screenshots and keep talking.

---

## Where to read more (all in the repository)

| For | Open |
|---|---|
| The whole project explained from zero | `docs/EXPLAINED_FROM_SCRATCH.md` (older numbers; use this pack's figures) |
| The full demo script and the speech for the earlier review | `docs/DEMO_SCRIPT.md`, `docs/DEMO_SPEECH.md` |
| The final report | `docs/SWE3004_Final_Report_KisanCert_22MIS0340.pdf` |
| Rules checked line by line against the circulars | `docs/RULE_PROVENANCE.md` |
| The eight real cases | `docs/REAL_HARMS.md` |
| The invention disclosure | `docs/IDF-B_KisanCert_22MIS0340_v2.pdf` |
| Terms and values explained | `docs/REVIEW2_GLOSSARY.md` |
