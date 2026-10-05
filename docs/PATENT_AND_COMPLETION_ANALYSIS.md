# KisanCert — project analysis, prior-art review, and the road to a filing

**Prepared:** 17 September 2026 · independent review of the repository at `main`
**Scope:** codebase read in full; claims verified by execution; prior art verified against Google Patents; Indian filing route assessed.

---

## 0. Verdict in four lines

1. The software is real and the numbers in the README, `REVIEW2_STATUS.md` and the IDF-B are **true** — I re-ran all of them.
2. The prior-art table in the IDF-B is **accurate on every reference I checked** (10 of 10). It is better work than most student filings. Two references are missing and one assignee is wrong.
3. **Publication in India is easy and near-certain. Grant is not.** The binding constraint is Section 3(k), not novelty. Separate the two in your own head and in what you promise anyone.
4. Your self-assessed "~80% of the project as proposed" is **self-inflicted scoping**, not a real gap. 15 of 15 requirements are done. Fix the framing and close three small partials and this is a 95% project.

---

## 1. What I verified by running it

| Claim | Source | Re-run result |
|---|---|---|
| 63 automated tests pass | README | **63 passed in 7.95 s** ✔ |
| Golden cases 22/22 | eval Part A | **22/22, 100.0%** ✔ |
| B1 nine measures at 100% | eval Part B1 | **all nine at 100.0%** ✔ |
| B2: ground match 47.1%, binding 79.2%, protection 82.8% | eval Part B2 | **47.1% / 79.2% / 82.8%** ✔ |
| Tamper detection 100/100 | eval Part C | **100.0% (100/100)** ✔ |
| Temporal selection 8/8 | eval Part D | **8/8, 100.0%** ✔ |
| Audit latency 7.0 ms (p95 7.9) | REVIEW2_STATUS | **median 3.8 ms, p95 4.5 ms** — your published figure is *conservative* ✔ |

Corpus generation (`seed=42`) and evaluation (`seed=7`) are both seeded, so this is reproducible. `keys/*.pem` and `data/*.db` are correctly gitignored and nothing sensitive is tracked. Nothing to fix there.

---

## 2. Project analysis

### 2.1 What is genuinely strong

**The rule base is a real design, not a toy.** `instrument/7` carrying `(Tag, Citation, IssuedDate, EffectiveFrom, EffectiveUntil, LegalWeight, SourceStatus)`, `clause_family/2` grouping successive versions of the same rule, and `active_clause/3` selecting the most-recently-effective in-force version — that is the correct shape for the problem, and it generalises beyond agriculture without modification.

**`source_status: verified | date_approximate` is the best single idea in the repository.** Encoding, in the data model, how much you trust your own source, and carrying it onto the certificate, is epistemic honesty made machine-readable. I have not seen it in any of the prior art. It is worth a dependent claim (see §4.4).

**The one-directional gate.** `src/gate/gating.py` can stop a refusal and can never create one, with the reasoning written down. Defects 5 and 6 in your own list are exactly the failures that principle prevents. This is mature design thinking and a reviewer should be told it was a *correction*, not an original idea — the correction is the more impressive story.

**The B1/B2 gap turns a Review-1 weakness into a measured result.** Review 1 flagged the SHAP-as-legal-ground problem; Review 2 prices it at 20.8 points of binding accuracy and one protected farmer in six. Converting a criticism into a quantified finding is the single most effective thing you can do in a review, and you have already done it.

**Honesty throughout.** The README says B1 is a consistency check, not validation. The IDF says hash-chaining and temporal legal representation are prior art and are not claimed. The certificate section says it proves only non-alteration, not truth of the facts. Keep all of it. It is why the work reads as credible.

### 2.2 What is weak, in order of how much it will cost you

**(a) B1 = 100.0% on nine measures is circular, and the table shows it before the prose explains it.**
`src/data/augment.py::_ground_truth` is a hand-written Python mirror of the same Prolog rules, derived by the same author from the same reading of the same circulars. It cannot disagree except by transcription error. Your prose says so; your *table* still prints nine consecutive `100.0%` lines, which is the first thing anyone reads. A reviewer either disbelieves it or asks why a 100% number is interesting. Neither is a good minute to spend.

Worse: the mirror is **not temporal**. It hardcodes `COLL-24/collateral-demand`, `PSL-25/9.1(A)(v)`, `KCC-MC/4` and runs every row at `DEFAULT_DECISION_DATE = "2026-09-01"`. So the 1000-row corpus exercises **none** of the dated-registry machinery. Part D's 8 cases are the *entire* evidential basis for what the IDF calls the second of three distinguishing features.

**(b) The neural layer is decorative, and you should say so before you are asked.**
AUC 0.71 on synthetic data whose label you generated. Its only live function is supplying the fallback ground, which your own evaluation shows is 47% accurate. This is fine — the model stands in for the lender's engine and nothing is claimed in it — but "neuro-symbolic" in the title invites "where is the neural part?". Answer it on the slide: *the neural component is the subject under audit, not the contribution.*

**(c) One human reader.** All ten defects were found by you re-reading the circulars against your own encoding. That is good practice and it worked. It is still n=1. There is no independent check that your reading of PSL-25 para 9.4 or KCC-MC para 4 is the reading a lawyer or a bank officer would give.

**(d) Two of seven rule families have no supersession chain.** `subvention` and `rate_breach` each hold a single clause (`MISS-2526/*`). MISS is notified financial year by financial year and is the *most* frequently superseded instrument you encode — so the family that most needs a chain is the one that has none.

**(e) No instrument covers the pre-2019/pre-2020 period**, which produces a real defect. See §3.

### 2.3 Completeness, honestly scored

| Layer | Your score | My score | Why |
|---|---:|---:|---|
| L1 risk model | 100% | 100% | Deliberately ordinary, correctly scoped |
| L2 engine + registry | 95% | **88%** | Two families lack chains; pre-2020 gap (§3) |
| L3 binding + gate | 100% | 100% | Sound, and the reasoning is documented |
| L4 certificate ledger | 90% | 90% | Agreed — rotation and revocation missing |
| L5 verification | 100% | 100% | Offline, per-cert and whole-chain |
| L6 API + UI | 85% | 85% | Agreed — no auth, no rate limit, no per-user log |
| Evaluation harness | 100% | **85%** | Temporal evidence is 8 assertions; corpus is circular and non-temporal |

I score you slightly lower in two places and I think that is *good news*: both are closable in a week, and closing them raises the honest number rather than the presented one.

---

## 3. New defect found — #11, the pre-2020 citation gap

This is the same class as the ten you already found, and it is reproducible.

### Symptom

```
2019-06-01 bank=deny   : lawful=deny     clause=RETAIL/creditworthiness   weight=lender_policy
2019-06-01 bank=approve: lawful=deny     clause=RETAIL/creditworthiness   weight=lender_policy
2020-09-05 bank=deny   : lawful=deny     clause=PSL-20/farm-credit        weight=binding
2020-09-05 bank=approve: lawful=approve  clause=PSL-20/farm-credit        weight=binding
```

Same owner-cultivator, same facts. Judged at a date before PSL-20 takes effect (2020-09-04), a **PSL-entitled farmer's certificate cites the lender's own credit policy** at `lender_policy` weight — while `psl_entitled: true` sits on the same certificate. And where the lender *approved*, the record reports the lawful decision as **deny**.

Also: `governing_clauses("2018-01-01")` returns `{}` — an empty registry, silently.

### Root cause

`src/rules/kcc_psl.pl`, `controlling_clause/3`:

```prolog
controlling_clause(F, approve, Clause) :-
    psl_entitled(F), !,                        % <-- cut fires here
    app_clause(F, psl_farm_credit, Clause).    % <-- then this fails
```

The cut commits on `psl_entitled(F)` **before** the clause lookup is attempted. When `app_clause/3` then fails — because no PSL instrument was in force on that date — the cut has already pruned the remaining `controlling_clause/3` alternatives, so the predicate fails outright. `src/rules/engine.py` catches the empty result and silently substitutes `("deny", "RETAIL/creditworthiness")`. The same pattern sits in the `deny` clause immediately above it.

The related `collateral_free_ceiling(_, 100000)` fallback has the same shape: a ₹1,00,000 pre-2019 position that resolves to **no registered instrument**, so it is uncitable.

### Why it matters

Your one-directional gate contains the damage — an approval still stands, and the flagship tenant-farmer case is safe because the blocking-violation clause fires earlier. But the *certificate* misstates the lawful position and cites a lender policy for a farmer the system itself classifies as statutorily entitled. That is precisely the harm defects 8 and 9 were about.

### Fix (three parts, roughly an hour)

1. **Move the cuts after the lookup** in both clauses:
   ```prolog
   controlling_clause(F, approve, Clause) :-
       psl_entitled(F),
       app_clause(F, psl_farm_credit, Clause), !.
   ```
2. **Register the predecessor instrument** — Master Directions on Priority Sector Lending, FIDD.CO.Plan.1/04.09.01/2016-17 (07-07-2016), effective 2016-07-07 → 2020-09-04, with `clause_family(psl_farm_credit, 'PSL-16/farm-credit')` and the matching SMF clause. Do the same for the ₹1,00,000 collateral position (RBI/2010-11/, the pre-2019 circular) so every ceiling you compute resolves to a citable document.
3. **Make the engine fail loudly.** Replace the silent fallback in `engine.py` with a raise, or with an explicit `NO_INSTRUMENT_IN_FORCE` clause id that carries `weight: none` and `source_status: out_of_registry_range` onto the certificate. Never let a certificate claim a basis the registry could not supply.

Then add a regression test — `test_no_certificate_cites_lender_policy_for_a_psl_entitled_farmer`, asserted across a sweep of dates from 2016 to 2028.

**Present this at the review as defect #11, found by boundary-testing the temporal registry.** It demonstrates that the temporal machinery is real enough to have edges, and that you are still finding your own bugs. That reads far better than a defect list frozen at ten.

---

## 4. Prior-art analysis

### 4.1 Verification of the IDF-B table

I checked every patent number in your table against Google Patents. **All ten resolve to the document you describe, with the priority dates you give.**

| Reference | Verified | Note |
|---|---|---|
| US 7,752,124 B2 | ✔ ICE Mortgage Technology (orig. Mavent), priority 2000-03-03, filed 2003-05-07, granted 2010-07-06, expired 2025-12-01 | Claim 1 confirmed: extract loan data from the LOS → assess against legal requirements at a server → store audit results; rules derived from "documented sources of legal compliance", expressed in plain English, converted to machine syntax, sources indexed and referenced; on non-compliance, notifies the lender and **prevents funding until corrected**. Your characterisation is exact. |
| US 11,922,495 B1 | ✔ Block, Inc., priority 2021-12-21 | |
| US 12,050,975 B2 | ✔ priority 2020-05-06 | **Assignee is Discover Financial Services** — your table omits it. Add it. |
| US 10,339,537 B2 | ✔ Tata Consultancy Services, priority 2016-02-16 | |
| US 12,561,629 B2 | ✔ IBM, priority 2022-01-27 | |
| US 11,213,948 B2 | ✔ Accenture Global Solutions, priority 2018-11-09, granted 2022-01-04 | |
| US 2025/0259041 A1 | ✔ QOMPLX LLC, priority 2024-02-08 | |
| US 12,299,140 B2 | ✔ Citibank N.A., priority 2023-01-19 | |
| WO 2023/014985 A1 | ✔ Intel, priority 2021-08-06 | |
| US 11,960,981 B2 | ✔ ZestFinance, priority 2018-03-09 | |

One point of law worth being explicit about, because it is easy to get backwards: **US 7,752,124 expiring on 01-12-2025 removes the infringement risk, not the novelty bar.** An expired patent is prior art forever. Your freedom to operate improved; your patentability did not.

### 4.2 Prior art the IDF-B is missing

**US 9,818,087 B2 — ADP, LLC, "Querying an effective dated benefits administration domain model", priority 2008-10-15.** *Add this. It is the most important omission.*

It is **effective-dating of entitlement rules in commercial software**, which is materially closer to your second claimed feature than either Akoma Ntoso (a document-markup standard that adjudicates nothing) or Accenture US 11,213,948 (which detects that regulatory text *changed*, not which version *governed*). An examiner searching "effective dated" + "eligibility" will find it.

Distinguish it in your own specification, in roughly these terms: ADP effective-dates a domain model of *an employer's own benefit plans* to answer "what was this employee entitled to as at date X". It has no external instrument with a citable identifier, no ranking between conflicting sources of authority, no third-party automated decision under audit, no gate, and no signed artifact issued to the affected person. Citing it yourself and distinguishing it is worth far more than having it cited at you in a First Examination Report.

**US 7,412,417 B1 — "Loan compliance auditing system and method"** — competitor art in the Mavent space, surfaced alongside US 7,752,124. Read it before filing.

**US 2025/0259082 A1 — QOMPLX LLC** — sibling to US 2025/0259041 (deontic reasoning plus quantum-inspired techniques), same priority. Cite for family completeness.

**A category with no entry at all: effective-dating as a standard enterprise pattern.** Effective-dated rows are ordinary practice in payroll, insurance, ERP and benefits systems — PeopleSoft, SAP and Oracle have shipped it for decades. This is your **obviousness hazard**, and it is better to name it than to leave it for the examiner. The answer is not to deny it. The answer is to claim the narrow conjunction: selecting an instrument version by the *decision* date **and cryptographically binding the identifier of the version actually applied into a tamper-evident record issued to the affected party**, so the adjudication can be re-verified years later against the law that governed it. Effective-dating alone does not give you that. Hash-chaining alone does not give you that. Nothing in the art I could find gives you both.

**One more you will be asked about and should pre-empt:** W3C Verifiable Credentials, and India's own digital-lending rails — ULI, OCEN, the Account Aggregator framework, AgriStack. None is prior art to your claim, but "how is your certificate different from a verifiable credential?" is the obvious question from any Indian reviewer or examiner. Have the answer written down: a VC attests *that a fact is true*; your certificate attests *that a decision was adjudicated against a named provision in force on a named date, and records how much that adjudication is worth*.

### 4.3 My novelty verdict

**On novelty (S. 2(1)(j), S. 13): your conclusion holds.** I could not find, and do not believe there exists, a single reference disclosing all of: taking the ground a lender *recorded* for refusing an application, testing that ground against the provision *in force on the decision date*, ranking a binding direction above a state advisory above lender policy, blocking the refusal *before issuance*, and issuing an offline-verifiable signed certificate carrying the provision, its weight, the observed margin, the provenance of the ground and the date of law applied.

**But novelty is not your binding constraint, and you should not spend your effort there.**

**On inventive step (S. 2(1)(ja)): moderate risk.** Every element is individually old. An examiner combining US 7,752,124 (statutory rules engine for lending that blocks non-compliant funding) + ADP US 9,818,087 (effective-dated entitlement rules) + Haber-Stornetta / RFC 6962 (signed hash chains) has a workable obviousness argument. Your defence is the *technical* consequence of the combination — see §4.4(b) — not its legal or social benefit.

**On Section 3(k): this is where the application lives or dies.** Your own note in the IDF-B already identifies the crux correctly, and more sharply than most attorney work I have read on this: the computer-programme limb is qualified by "per se" and yields to a demonstrated technical effect (*Ferid Allani*), but **the business-method limb is not so qualified**, and the CRI Guidelines 2025 state that where the substance is a business, commercial or financial activity it is excluded *even if* it involves a technical solution. An argument resting on technical effect alone answers the wrong limb. That analysis is right. What remains is to *execute* it in the claims.

**Realistic odds, stated plainly:** publication — effectively certain. Grant, as currently framed — I would put it below 50%. Grant, with §4.4 executed and a competent agent — meaningfully better than even. A First Examination Report raising 3(k) is near-certain either way; that is normal and answerable, not a failure.

### 4.4 The four things that actually move the odds

**(a) Draft the claims apparatus-first, and keep agriculture out of claim 1.**
Your IDF-B already prescribes this. Execute it literally. Independent claim 1 should be directed to a **decision-verification system**, comprising: a symbolic inference engine; an instrument registry storing, for each clause, a source reference, an effective-from date, an effective-until date and an authority rank; a temporal selector; a constraint module; and a certificate authority generating an append-only record cryptographically chained to its predecessor and signed, *such that any alteration to any stored field is detectable by a verifier having no access to the predictive model or its training data*.

"Farmer", "KCC", "RBI", "priority sector" and "₹2,00,000" belong in the **description** as the worked embodiment. In claim 1 they make the claim about lending, and a claim about lending is a business method. This is the single most common way filings in this space die.

**(b) Manufacture a technical effect that is not financial. Highest leverage item in this document.**
Right now your stated advantage is legal and economic — farmers get lawful outcomes. An examiner reads that as a business effect and the business-method limb closes. You need an effect *in the machine*, and you can build and measure all three of these:

- **Temporal reproducibility of a computation over a mutating rule set.** Issue a certificate for a decision at date D under rule-base v2. Add new instruments to the registry. Re-run the identical audit at date D. Assert the payload hash is **byte-identical**. This is a genuine technical property — deterministic re-execution of an adjudication whose rule set has since changed — and it is what effective-dating and hash-chaining *together* buy you that neither buys alone. **Nothing in the prior art I examined has it.** It is about forty lines of test code and it is the strongest technical-effect argument available to you.
- **Bounded independent re-verification.** The verifier reaches the issuer's conclusion holding only the certificate and a 32-byte public key — no model, no training corpus, no rule base, no network. Measure it: bytes required, peak memory, wall time (you already have 200 certificates in 81 ms). Frame it as a reduction in the verification-time resource requirement from "the entire decisioning system plus its data" to "a constant-size artifact". That is a technical effect on the verification *process*.
- **Registry extension without program change.** Adding KCC-D26 changed zero lines of executable logic, and the handover fires at a date boundary (`governing_clauses("2026-12-31")` → `KCC-MC/4`; `("2027-01-01")` → `KCC-D26/eligibility`). Measure and state it: *N* instruments added, 0 lines of program logic modified, 0 model retraining events.

**(c) Add dependent claims for the things nobody else has.**
- The `source_status` field — recording on the output whether the cited paragraph and date were *verified against the published text* or remain approximate, so the record never asserts more precision than its source supports. I found nothing like it anywhere in the art.
- The `ground_source` / `ground_inferred` pair — recording on the tamper-evident output whether the ground adjudicated was the deciding system's own recorded reason or was inferred from a model attribution.
- The one-directional constraint: the module can suppress a negative determination but is structurally incapable of generating one.
- Authority ranking carried onto the signed output.

Each is small, concrete, verifiable in the code, and hard to find in prior art. Dependent claims are what survive when claim 1 is narrowed.

**(d) Commission a real search.** Google Patents relevance ranking — which is what I used, and almost certainly what you used — is **not** a patentability search. A registered agent's InPASS + Espacenet + non-patent-literature search costs roughly ₹10,000–25,000 and is the difference between a credible filing and a hopeful one. Ask VIT's IP cell to fund it; this is exactly what the cell exists for.

---

## 5. Getting it published in India

### 5.1 Publication and grant are different things. Do not conflate them.

| | Publication | Grant |
|---|---|---|
| What | Application appears in the Official Journal under S. 11A | Patent is sealed after examination |
| Trigger | **Automatic at 18 months from priority**; or ~1 month after filing Form 9 (early publication) | Request for Examination (Form 18), then answering the FER |
| Cost | ≈ ₹2,500 (Form 9, natural person / startup / small entity / educational-institution e-filing rate) | ₹4,400–₹20,000+ examination fee, plus agent fees, plus FER responses |
| Time | Weeks | 2–5 years, or under a year if expedited |
| Difficulty | Administrative. Near-certain. | Substantive. This is where 3(k) bites. |
| What you can claim | "Patent application No. ..., published in the Official Journal dated ..." | "Patent No. ... granted" |

*Fee figures are indicative — confirm against the current Schedule I with your agent.*

**For a final-year project, publication is the achievable, checkable milestone**, and it is entirely legitimate to state as an outcome. Say "patent application filed and published", never "patented". The distinction matters to anyone who knows the system, and misstating it is the fastest way to lose a knowledgeable reviewer.

One consequence to plan around: **publication is a disclosure.** It destroys novelty worldwide for anything not already in the filed specification. Get the specification right *before* you request early publication, not after.

### 5.2 The route I would take

1. **Go through VIT's IP cell. Do not self-file.** You have already started — IDF-B is their invention disclosure form. The cell supplies the registered agent, the fee slab and, usually, the search budget. VIT's IP policy will govern ownership; expect VIT as applicant with you and Dr. Priya V as named inventors. **Get that in writing before publication**, not after.

2. **File a complete specification, not a bare provisional — if you can be ready inside about six weeks.** A provisional (≈ ₹1,600 e-filing) locks priority and buys 12 months, which is the safe move if the claims are not ready. But a thin provisional cannot support claims you add later, and your IDF-B is already about 90% of a specification. Discuss with the agent: if you want the *publication credit* this academic year, filing complete and then Form 9 is the direct route.

3. **Then Form 9** for early publication, once the complete specification is on file. Publication follows in roughly a month.

4. **Expedited examination — check eligibility carefully, do not assume it.** Rule 24C(k) covers an "eligible educational institution", defined as one *established by a Central, Provincial or State Act, owned or controlled by the Government, and wholly or substantially financed by the Government*. **VIT, as a private deemed-to-be-university, very likely does not meet that definition**, even though it may qualify for the separate *fee-concession* "educational institution" category. These are two different definitions in two different rules and they are routinely confused. Other Rule 24C routes — startup, small entity, a female applicant among the applicants — may be open instead. Ask the agent to confirm which, if any, applies.

### 5.3 Pre-filing checklist

- [ ] Fix defect #11 (§3) — a specification describing a temporal registry that mis-cites at its own boundary is a liability
- [ ] Redraft claim 1 apparatus-first, agriculture-free (§4.4a)
- [ ] Build and measure the three technical effects (§4.4b) — the reproducibility test especially
- [ ] Add the dependent claims (§4.4c)
- [ ] Add ADP US 9,818,087, US 7,412,417, US 2025/0259082 to the prior-art table; add Discover as assignee of US 12,050,975 (§4.2)
- [ ] Add the effective-dating-as-standard-practice acknowledgement and your distinction from it (§4.2)
- [ ] Commission the agent's InPASS + Espacenet search (§4.4d)
- [ ] Settle inventorship and assignment in writing with the IP cell
- [ ] Keep the repository private and publish no paper or preprint until the filing date is secured

---

## 6. Getting from 80% to 95%+ at the review

### 6.1 Fix the framing first — it is free and it is worth the most

You wrote "**~95% of the software scope, ~80% of the project as proposed**", the shortfall being field validation with live bank decision records. A reviewer reads that sentence and writes **80** in the box.

That number is wrong, not because the work is better than you say, but because the scope is mis-stated. Field validation against anonymised live records from a lead bank or a NABARD arrangement was **never inside the scope a student can deliver** — it is a data-access problem, as your own document says. It belongs in the TRL roadmap, not in the completion denominator.

Restate it as: **15 of 15 requirements from the Review-1 proposal are implemented and evidenced (8 functional, 7 non-functional). The system is at TRL 4. Reaching TRL 5 requires anonymised live decision records under a NABARD or lead-bank arrangement, which is the defined next step and is outside the deliverable scope of this project.**

Same facts. Correct denominator. This is scoping, not spin — and it is the single highest-return edit in this document.

### 6.2 Close the three self-declared partials

Ranked by impact per hour.

**1. L4 → 100%: key rotation and revocation.** *~80 lines, half a day.* Add a `keys` table `(key_id, pubkey, valid_from, valid_until, revoked_at, revocation_reason)`; put `key_id` in the signed payload; have `verify_certificate` resolve the key by `key_id` and report `signed under a key revoked on <date>` as a distinct outcome from an invalid signature.

Do this one first, for three reasons: it closes your largest declared gap; it strengthens the patent's trust model, which §4 of your IDF-B currently concedes; and it is **the instrument-registry pattern applied to keys** — validity windows, dated selection, status carried onto the output. A reviewer who notices that symmetry will mark it as architectural maturity rather than a bolt-on. Say it out loud in the demo.

**2. Temporal evidence: 8 assertions → ~70.** *Two to three hours.* Part D is the entire evidential basis for your second-biggest claim. Build a **temporal golden set**: 10 fact patterns × 6 decision dates (2018-06, 2020-06, 2024-06, 2025-02, 2026-09, 2027-06), expected outcomes hand-written from the circular text. Roughly 60 assertions on the machinery that carries the patent. This will also surface more of the defect-#11 family — that is the point.

**3. The reproducibility test.** *~40 lines, an hour.* Issue a certificate at date D; add instruments to the registry; re-run at date D; assert the payload hash is byte-identical. Serves three masters at once: closes the temporal evidence gap, supplies the technical-effect argument for the patent (§4.4b), and makes an excellent live demo moment.

**4. L6 → 100%: API hardening.** *~60 lines.* An API-key header dependency, a token-bucket rate limiter, and a per-caseworker request log table. Do **not** build user accounts, sessions or roles — that is scope creep and no reviewer is asking for it.

**5. L2 → 100%: close the registry chains.** Register the pre-2020 PSL instrument and the pre-2019 collateral circular (needed for defect #11 anyway), and add **MISS FY 2024-25** so the subvention family has a real supersession chain. MISS is your most frequently superseded instrument and currently your only chain-less one; fixing that is the most load-bearing instrument you can add.

### 6.3 Defuse the circularity criticism before it is raised

**Cheap, do it regardless:** change the results table. Lead with the 22 golden cases. Collapse B1's nine `100.0%` lines into **one** row labelled *"internal consistency (Prolog engine vs. independent Python mirror) — not external validation"*. You lose nothing true and you stop the reviewer's first question from being your weakest point.

**Better, and cheap:** get **a second human reader**. Hand a law student, your guide, or a bank officer the circular text — not your code — and have them write expected outcomes for 10 fact patterns. Even n=10 from an independent reader is a *categorically* different kind of evidence from n=22 from yourself. If any disagree, that disagreement is your most interesting slide of the review.

**Best, and still free:** run the engine over **real published fact patterns**. RBI Ombudsman annual-report case summaries, SLBC minutes, newspaper-reported KCC refusals. Five to ten real cases reconstructed from public reporting is worth more to a reviewer than a thousand synthetic rows, and it is the closest you can get to field data without a bank. It also directly weakens the "no real data" criticism that is currently costing you the 20%.

### 6.4 One thing that makes the demo memorable

Generate a **printable one-page certificate with a QR code** resolving to the verification endpoint. `qrcode` plus your existing `/api/verify` — an afternoon. It turns "hash-chained append-only ledger" from an abstraction into an object the reviewer can hold, and it makes the deployment story ("the farmer carries this to the grievance forum") concrete rather than asserted. Reviewers remember artifacts.

### 6.5 Housekeeping

Sixteen files are modified and uncommitted. Commit before the review; a dirty tree during a live demo is an avoidable way to look unfinished. Everything else is already in order — seeds are fixed, keys and the ledger are correctly gitignored, nothing sensitive is tracked.

---

## 7. Suggested sequence

**Week 1 — correctness and the patent-critical work**
Defect #11 fix + regression test · pre-2020 and pre-2019 instruments registered · reproducibility test · temporal golden set (10 × 6)

**Week 2 — close the partials**
Key rotation and revocation · API hardening · MISS FY 2024-25 · results table restructured · second reader's 10 cases · 5–10 real Ombudsman/press fact patterns

**Week 3 — the filing**
Claims redrafted apparatus-first · dependent claims added · prior-art table updated with §4.2 · technical effects measured and written into the specification · agent's search commissioned through the IP cell · inventorship settled

**Week 4 — the review**
Completion restated against 15/15 requirements · defect #11 presented as a live finding · QR certificate for the demo · everything committed

---

## 8. Closing note

The two habits that make this project unusual are worth naming, because they are the reason it is close to fileable at all: you encode how much you trust your own sources, and you report your system's failures as measured numbers rather than as caveats. Most student projects — and a fair number of commercial ones — do neither.

Keep both when the specification is drafted. A patent examiner is not a reviewer to be impressed; a specification that concedes what is old and states precisely what is new is the one that survives a First Examination Report.
