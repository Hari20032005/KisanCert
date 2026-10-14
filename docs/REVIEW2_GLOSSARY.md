# Every term and number in the deck — what it means

Scan the slide you're on. **Bold** = say this if asked.

---

## Abbreviations you must not fumble

| Term | Expansion | One-line meaning |
|---|---|---|
| **KCC** | Kisan Credit Card | RBI scheme giving farmers a revolving crop-credit limit |
| **PSL** | Priority Sector Lending | RBI rule forcing banks to lend set shares to farming, MSME, weaker sections |
| **SMF** | Small and Marginal Farmer | Marginal ≤1 ha; small 1–2 ha. **Thresholds are in hectares** |
| **MISS** | Modified Interest Subvention Scheme | Government pays part of the interest so farmers pay 7%, or 4% if they repay on time |
| **NSS** | National Sample Survey | Government of India household survey |
| **AgCensus** | Agriculture Census | Separate GoI census that counts landholdings |
| **RB-IOS** | Reserve Bank - Integrated Ombudsman Scheme, 2026 (in force from 1 July 2026; replaced the 2021 scheme) | A forum a farmer can complain to, after the bank's own grievance process. It names a channel; it does not promise a refusal will be overturned |
| **SLBC** | State Level Bankers' Committee | State-level bank coordination body |
| **TRL** | Technology Readiness Level | NASA/EU 1–9 maturity scale |
| **AUC** | Area Under the ROC Curve | 0.5 = coin flip, 1.0 = perfect ranking |
| **SHAP** | SHapley Additive exPlanations | Splits a prediction into per-feature contributions |

---

## Slide 2 — the data

- **NSS 77th round** — the Government's 2019 survey of rural households. Report 587 is the published volume. **58,035 households** is its sample size.
- **Size class (ha)** — farms grouped by hectares held. `<0.01 ha` means effectively landless — someone who farms but owns nothing.
- **% indebted** — share of households in that class carrying any debt.
- **Institutional** — share of their borrowing that came from a **bank or co-operative**.
- **Moneylender** — share from informal lenders, typically at far higher rates.
- **52 percentage-point gap** — 80.5% (largest farms) minus 28.0% (landless). *Percentage points*, not percent — it's a difference between two percentages.
- **10%** — the PSL sub-target: banks must direct 10% of adjusted net bank credit to small and marginal farmers. **The gap runs against it** — the people the target protects get the least bank credit.

> If asked "why does this matter?": *"The target is set in aggregate and met in aggregate. No aggregate tells one farmer whether his own refusal was lawful."*

---

## Slide 3 — the circular

- **Master Circular** — RBI's consolidation of all its standing instructions on one subject. **RBI/2018-19/10** is its reference number.
- **Tenant farmer** — farms land rented from someone else. **Oral lessee** — rents with no written lease, so no document proves it. **Share cropper** — pays rent as a share of the harvest.
- These three are the point: **they farm but cannot produce land title**, and paragraph 4 covers them by name.
- **₹2,00,000 collateral-free ceiling** — below this a bank may not demand security on an agricultural loan. **₹1,60,000 before 1 Jan 2025.**
- **7% / 4%** — MISS concessional rate, dropping to 4% on prompt repayment.

---

## Slide 4 — the table

- **"Determined"** — not probabilistic. Given the facts and the provision, there's a single right answer. **That's why this isn't a prediction task.**
- **"Feature importances … not checkable without the model"** — to audit a SHAP explanation you need the bank's model. A farmer and an ombudsman never have it.
- **"A clause identifier and a circular number an ombudsman can look up"** — the contrast. `KCC-MC/4` can be checked by anyone with the circular.

---

## Slide 5 — objectives table

| Figure | What it counts |
|---|---|
| **14 instruments; 23 of 25 verbatim** | 14 dated legal instruments encoded; of 25 encoded items checked against published text, 23 matched exactly |
| **53 / 53 and 13 / 13** | 53 registry-boundary checks (right clause on each side of every date where law changed) + 13 outcome-by-date checks |
| **100% (n = 1000)** | Every one of 1,000 corpus decisions resolved to a named clause — none fell through |
| **56/56 and 665/665** | 56 unlawful refusals all stopped; 665 approvals, **none** turned into a refusal. A regression count that checks the design invariant (no code path turns an approval into a refusal); it is not the argument for it |
| **100% (100/100)** | 100 deliberate edits to certificate fields by someone without the signing key, all 100 detected: no false negatives for such edits. True by construction of SHA-256 and Ed25519; it does not test truncation or re-issue by the key holder |
| **within 0.94 points** | Largest gap between the generated corpus and the published government figure |
| **5 / 5 byte-identical** | Re-ran 5 audits after adding later law; the signed payloads came out identical bit for bit |

> **"Criterion that can fail"** means each objective is phrased so it could come out negative. An objective that cannot fail proves nothing.

---

## Slide 6 — literature

- **Isomorphism** — the encoded rule keeps the same structure as the written law, so you can lay them side by side. **The discipline of the field.**
- **Defeasible logic** — logic where a conclusion can be overridden by a stronger rule. Models "binding RBI direction beats state advisory beats bank policy".
- **Version-sensitivity** — which *version* of a rule applied. Governatori & Rotolo name it as open; **I close it.**
- **LIME / SHAP** — post-hoc attribution. **Rudin 2019** argues against post-hoc explanation in high-stakes decisions and for inherently interpretable models — the paper closest to my argument.
- **Wachter 2018** — counterfactual explanations ("you'd have been approved if income were X").

---

## Slide 7 — the three-way gap

Three properties. None is new on its own; **among the works I reviewed, none combines all three, and to the best of my search I did not find one elsewhere** ("found none" means not found):
1. **Bound to a provision as it stood on the decision date** — dated evaluation of law is established (Palmirani and Brighi; Governatori and Rotolo; OpenFisca); what is applied here is binding one live lending decision to the version in force and recording it.
2. **A one-way gate** — the auditor's action set is *let the decision stand* or *escalate a refusal to mandatory human review*; no code path turns an approval into a refusal, so it cannot create a refusal the lender did not itself issue. A *design invariant*, not a statistical property; its only possible cost to an applicant is review latency.
3. **A narrower property: checkable by a third party without the lender's model or data** — a Python caller with the certificate and the pinned 32-byte public key can verify authenticity and integrity offline. Not claimed as new.

---

## Slide 9 — the Prolog

`instrument('COLL-24', 'citation', '2024-12-06', '2025-01-01', open, binding, verified)`

| Position | Meaning |
|---|---|
| `'COLL-24'` | internal tag |
| citation | the real RBI reference |
| `'2024-12-06'` | **date issued** |
| `'2025-01-01'` | **date it took effect** — different, and that's the point |
| `open` | no end date yet; still in force |
| `binding` | authority weight (see below) |
| `verified` | I opened the published text and checked it |

- **Authority weight**: `binding` (RBI direction) > `state_advisory` (a state government letter) > `lender_policy` (the bank's own rule). **A certificate shows which, so a reader knows how strong the footing is.**
- **Source status**: `verified` vs `date_approximate` (I'm confident of the instrument, less so of its exact date — true of the two state advisories).
- **Clause family** — the set of successive versions of one rule (COLL-10 → COLL-19 → COLL-24). **Rules name the family, never a circular.**
- **Supersession chain** — a family with more than one version, so one replaces another over time. **7 of 7** families have one.
- **66 temporal assertions** — date-dependent checks in the test suite. *(If pressed: "the assertions that pin an instrument to a date; counting every execution inside the loops it's closer to a hundred.")*
- **2010–2027** — earliest instrument in force 2010; latest (the 2026 KCC Directions) takes effect 2027.

---

## Slide 10 — the gate

- **56 / 56** — of 56 unlawful refusals in the corpus, all 56 were blocked.
- **665 / 665** — of 665 approvals, not one was converted to a refusal.
- **"Measured, not asserted"** — these come from running the full corpus, not from reading the code.
- **mandatory_review** — the gate's output. It doesn't approve the loan; it **removes the decision from the automated path and sends it to a human.**

---

## Slide 11 — two dates

Same ₹1,80,000 loan with security taken:
- **2024-06-01** → ceiling was ₹1,60,000 (COLL-19), loan is above it, so taking security was **lawful**.
- **2026-09-01** → ceiling is ₹2,00,000 (COLL-24), loan is now below it, so the same conduct is a **breach**.
- **`COLL-24/collateral-demand`** — the clause id: instrument tag / clause name.

---

## Slide 12 — the certificate

- **SHA-256** — a 256-bit fingerprint. Change one character and it changes completely.
- **Hash chain** — each record's fingerprint includes the previous record's, so editing record 7 breaks 8, 9, 10 … to the end.
- **Ed25519** — a digital signature. **Only the issuer can sign; a holder of the 32-byte public key can verify** (a Python caller offline; the console verifies on the server). The verifier never takes the key from the certificate itself. Chosen over RSA because it's small, fast, deterministic, and has no parameters to get wrong.
- **Hash-chained, signed ledger** — records are added in sequence. *Tamper-evident against parties who cannot re-sign the chain*; truncation or re-issue by the key holder is detectable only through third-party copies or an externally anchored head (not built). In the spirit of git and of the signed-checkpoint idea behind Certificate Transparency, but with no Merkle proofs, monitors or witnesses.
- **Three-state verification**: `intact` (unchanged, signature good) · `altered` (contents were edited) · `unattributable` = **unverified** (the hash matches, but no key this verifier trusts checks the signature, so integrity and origin are not established). **A genuine record with a missing key and a forgery look the same**, so it is reported as unverified, not as "nothing was altered".
- **Key id inside the signed payload** — so a certificate can't later be re-attributed to a different key.
- **100 / 100 mutations detected** — 100 deliberate field edits by someone without the key, all caught. By construction, not a finding; it says nothing about truncation or re-issue.

---

## Slide 14 — provenance

- **"25 encoded items"** — individual provisions (a ceiling, a rate, an eligibility test) checked against the published circular.
- **Defect 18** — PSL para 9.4(iii) lost its qualifier, so **a share cropper farming 20 hectares counted as "small or marginal"** — a protection going to someone it was never meant for.
- **Defect 19** — the subvention allied-activity list had been narrowed to two activities where the circular leaves it open.
- **"I fixed the code, not the quote"** — when code and circular disagreed, the circular won.

---

## Slide 15 — datasets

- **146.45m holdings** — the Agriculture Census count, used as an **independent denominator**: a second, unrelated source to check my corpus against.
- **87.95 / 86.07** — my corpus says 87.95% of holdings are small-or-marginal; AgCensus says 86.07%. Close, from two independent sources.
- **0.94 pts** — largest deviation anywhere between corpus and published figures.
- **AUC 0.82 (about 0.79 over 100 random splits)** — risk model on **UCI German Credit**: 1,000 real credit files from a 1970s German bank with outcomes actually observed. One 75/25 split gave 0.82 (95% bootstrap interval about 0.76–0.88) and sits at roughly the 90th percentile or above of random splits, so it is a favourable draw. **The only AUC measured on real outcomes, and no evidence about Indian farm lending.**
- **AUC 0.65** — the same model on my own corpus, whose repayment label I generated. **Measures self-consistency, not accuracy**, and sits near the 0.68 ceiling that the label's own noise sets. Say this before anyone asks.
- **Population marginals** — the summary proportions (how many tenant farmers, which states, what size classes) the generated corpus is made to match.

---

## Slide 16 — evaluation

- **Golden cases** — 22 cases I wrote by hand straight from the circular text, with the answer decided before the code ran. **"Strongest" because the engine can genuinely fail them.**
- **Python mirror** — a second, independent implementation of the same rules. Track B compares Prolog against it. **"Consistency only"** — two implementations of *my* reading agreeing proves they agree, not that my reading is right.
- **5.4 ms median audit latency** — half of all audits finish faster than this, with the engine warm.
- **9,200 lines** — Python and Prolog, excluding tests.
- **19 defects found and fixed** — found by me attacking my own system.

---

## Slide 17 — defect 16

- **Lexical comparison** — dates compared as **text**, character by character. Correct for ISO `YYYY-MM-DD`, because text order equals date order there.
- `01/09/2026` starts with `0`, so it sorts **before** every instrument (which start with `1` or `2`). Result: **no instrument in force → no protection → the refusal stood.**
- **"It produced no error"** — the dangerous part. A crash is visible; a confident wrong answer is not.
- **Silent fallback** — code that quietly substitutes a default where it should refuse. **Four of my nineteen defects had this shape.**

---

## Slide 18 — real incidents

- **6 of 8** — six real reported patterns the system handles correctly.
- **0 unexpected misses** — both failures were ones I had already predicted and documented. **Nothing surprised me.**
- **NOC** — No Objection Certificate. A co-operative demanding one isn't giving a *reason* for refusal, so **a reason-based auditor structurally cannot see it.**

---

## Slide 19 — limitations

- **"Defeat the gate by recording a different reason code"** — the honest headline weakness. The auditor checks **what the bank says**, not what it did.
- **Partial mitigation** — the certificate flags when the applicant's own file contradicts the recorded ground (e.g. "recorded as prior default, but prior_default = 0").
- **Confidence floor 0.93 → 0.99** — an operating point, not a calibrated probability: the lowest value at which no held-out row was decided unsafely. Adding 35 real refusal phrasings showed nothing below 0.99 stayed safe, so the floor rose. Zero unsafe decisions in 270 held-out rows bounds the unsafe rate near 1.1% per row at 95% (about 5.5% if the 53 source groups are the independent units); the rows are templated, so even that assumes more independence than they have. **Coverage fell as a result and I reported that rather than lowering it back.**
- **Ranks correctly 31/35, acts on 1 in 17** — it usually knows the right answer but is rarely confident enough to act. **Safe but nearly silent.**
- **`kcc_registered`** — accepted as a ground but no violation rule tests it, so a farmer refused purely for not holding a KCC is left refused. **I didn't invent a rule, because no circular I have settles it.**
- **TRL 4** — validated in the laboratory. **TRL 5** = validated in a relevant environment, which needs real bank records.

---

## Numbers most likely to be challenged

| If they say | You say |
|---|---|
| "100% is suspicious" | *"It is — that's why I labelled it consistency only. Two implementations of my reading agreeing. The 22 golden cases are the number that should carry weight."* |
| "Your data is synthetic" | *"The population is real, from named government tables. The bank's decision layer is modelled because no such data is public anywhere, and I say so on the slide."* |
| "0.65 AUC is weak" | *"It is, and it's meant to be read that way — it's measured against a label I generated, and it sits near the ceiling that label's own noise allows. The only real-outcome number is about 0.79 on a thousand German credit files, and I infer nothing from it about Indian farm lending."* |
| "Where's the ML?" | *"Two models, both feeding the symbolic layer, neither overriding it. The risk model is the thing being audited; the classifier reads free-text refusal reasons."* |
| "66 temporal assertions of what?" | *"Date-dependent assertions across the registry tests. Counting every execution inside the loops it's closer to a hundred."* |
