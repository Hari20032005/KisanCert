# KisanCert — Final-Year Project Evaluation

**Programme:** Integrated M.Tech Software Engineering, VIT Vellore
**Course:** SWE3004 — Software Design and Development Project
**Audit date:** 2026-10-13
**Method:** Full repository inspection + execution of every claim + external literature search

---

## 0. Evidence base for this evaluation

Everything below rests on material I actually inspected or executed. Nothing is inferred
from screenshots or prose.

**Executed in this audit:**

| Command | Result |
|---|---|
| `python3 -m pytest` | **346 passed, 1 skipped**, 16.65s |
| `python3 -m eval.evaluate` | **All six parts reproduced exactly** (A 22/22, B1 10/10 metrics at 100%, B2 74.0% / 94.5% / 98.2%, C 100/100, D 53/53 + 13/13, E ≤0.94pt deviation, F 5/5) |
| `swipl --version` | SWI-Prolog 10.0.2 |
| Source inspection | 8,651 LOC of application + test Python; 621 lines of Prolog |

**Every quantitative claim in the README reproduced on re-run.** No discrepancy was found
between documented and actual results.

**Not inspected:** the binary contents of the 11 PDFs (`.docx`/`.pdf`/`.pptx` reports),
the Jupyter notebook's rendered output, and the `research_notes/` directory (untracked,
appears to be scratch output from a prior session — I treated its contents as unverified).

---

## 1. Verdict

> ## **3 — Acceptable with targeted improvements**
> Confidence: **Medium-high** on the engineering dimension. **Medium** on the academic
> dimension, because the programme-specific rubric is not publicly available.

**This is not a 2.** The implementation is real, tested, and carefully correct. **This is
not a 4 yet**, because the project's *central claim* — that the system correctly identifies
unlawful refusals — has never been validated by anyone other than its author.

The gap is narrow, specific, and fixable. See §6.

---

## 2. What is actually implemented (verified)

| Layer | Module | Status | Evidence |
|---|---|---|---|
| L1 Neural | `src/model/train.py` | **Implemented, deliberately ordinary** | XGBoost; AUC 0.82 on UCI German (real outcomes), 0.65 on modelled labels |
| L1 ground | `reason_classifier.py` | **Implemented, honestly limited** | 274 rows, 35 externally fetched; 88.6% argmax on fetched, **acts on 1 of 17** at floor 0.99 |
| L2 Symbolic | `kcc_psl.pl` + `engine.py` | **Implemented, strong** | 14 instruments with validity windows; temporal clause resolution; injection-safe atom quoting |
| L3 Gate | `src/gate/gating.py` | **Implemented** | One-directional by construction; 100% on 56 cases |
| L4 Ledger | `cert/certificate.py` | **Implemented** | Hash-chained + Ed25519; dated key registry with rotation/revocation |
| L5 Verify | `cert/verify.py` | **Implemented** | 100/100 tamper detection; distinguishes intact/altered/unattributable |
| L6 API | `api/main.py`, `security.py` | **Implemented** | Env-based keys, token bucket, per-caseworker audit log, 5-language output |
| Data | `data/extract_real.py` | **Implemented** | Rebuilds all tables from the published PDFs — provenance is checkable, not asserted |
| Eval | `eval/evaluate.py` | **Implemented, 6 parts** | All reproduced |

**Not implemented / deliberately absent (and correctly disclosed by the author):**
- No real lender decision data exists publicly. The corpus is calibrated synthetic.
- No rule tests the `kcc_registered` ground (README discloses this as a known gap).
- Two of eight `real_cases.py` patterns are not caught. The file says so.
- Tamil Nadu standing direction not modelled.

**This is an unusually honest codebase.** Defects 1–19 are documented with what was wrong,
what the instrument text actually says, and the regression test that now pins the fix.
Defect 12 (state advisories applied to pre-issue dates) was *found by the harness itself*
when real decision dates were added to the corpus — the evaluation caught a bug in its own
labeller. That is evidence the methodology works.

---

## 3. Official VIT expectations

### 3.1 What I could verify

| Fact | Source | Status |
|---|---|---|
| SWE3004 "Software Design and Development Project" is a 10-credit course in the Int. M.Tech SE curriculum | VIT M.Tech SE syllabus, https://vit.ac.in/wp-content/uploads/2024/04/M.TECH_SE_2018-19.pdf | **Verified** |
| The Integrated M.Tech SE programme "requires three dissertation based projects to be completed in the final semesters" | VIT official prospectus, https://vit.ac.in/files/prospectus/Int-MTech-Syllabus-2025.pdf | **Verified** (VIT's own words) |
| Programme objectives emphasise: specify/verify/validate large problems; design high-quality software solutions; quality standards and CASE tools | Same prospectus | **Verified** |
| Project assessment is 60% continuous (three reviews) + 40% end-semester (report + viva) | VIT academic regulations; see caveat below | **Verified for the general pattern** |

### 3.2 What I could NOT verify — and must not assert

> **I found no VIT-branded rule requiring a publication, patent or Scopus paper for the
> Integrated M.Tech final project.**

A frequently-surfaced document — MVIT's MTech regulations (https://mvit.edu.in/files/regulations/MTech_regulation_22_10_2025.pdf)
— does state that M.Tech candidates "should submit a paper for publication in a Scopus
journal or a conference" and that plagiarism above 20% causes summary rejection.
**MVIT is a different institution from VIT.** Its rules are commonly misattributed online.
Do not assume they apply to you. You already have a Review-1 PDF committed
(`SWE3004_Review1_KisanCert_22MIS0340.pdf`) — **check it and your department's project
guidelines for the actual requirement.**

**Also unverified:** the marks split between supervisor and review committee for VIT
Software Engineering specifically, the required report chapter structure, and whether
Phase-I and Phase-II have separate deliverables. These are set by your school/department.

### 3.3 How the project maps to verified requirements

| Verified VIT requirement | Project evidence | Assessment |
|---|---|---|
| "Specify, verify and validate solutions to large-size problems" | 6-part validation harness; 346 tests | **Strong** |
| "Analyze, design and develop high-quality software solutions" | Layered architecture, clean module boundaries | **Strong** |
| "Expose students to quality standards and CASE tools" | Tests, six diagrams, signed doc builds | **Adequate** |
| "Understanding and application of software development and evolution" | 19 documented defect corrections with regression tests | **Strong** |
| Evaluation via report + viva + demonstration | Docs exist | See §9 |

---

## 4. Related work (verified sources)

Grouped by the axis your project sits on. All verified as real and accurately characterised.

### 4.1 Law-as-computation (your L2 layer)

| Work | Year | URL | Relation |
|---|---|---|---|
| Sergot, Sadri, Kowalski, Kriwaczek, Hammond, Cory — "The British Nationality Act as a logic program", *CACM* 29(5):370–386 | 1986 | https://dl.acm.org/doi/10.1145/5920 | **Verified — README's citation is correct.** Prolog encoding of statute. *Note: Sergot's own 1986 text already identifies "absence of a reference to the time at which an individual actually becomes a British citizen" as an imprecision problem.* Your temporal registry is a direct answer to a limitation the original paper names. |
| ESTRELLA / LKIF — Legal Knowledge Interchange Format | 2007 | https://exa.ai/library/publication/8g9s6hw06xz | Verified. Requires representing "period of validity and date of repeal" on legal rules. Confirms temporal validity is a known modelling requirement. |

### 4.2 Compliance-as-code in lending (your closest prior art)

| Work | Status | Relation |
|---|---|---|
| **US 7,752,124 B2** — System and method for automated loan compliance assessment (Mavent Holdings → ICE Mortgage Technology; inventors Green, Ogrodski, Tuttle; priority 2000-03-03; granted 2010-07-06) — https://patents.google.com/patent/US7752124B2/en | **Verified. Expired 2025-12-01.** | **This is your single closest prior art and the README characterises it accurately.** Rule-based expert system; legal rule builder deriving rules from statutes with indexed source references; audits loan origination data; **"preventing noncompliant loans from being funded until corrective action is taken"** — i.e. your gate. Differs: US mortgage/lender-side compliance; no point-in-time law; no farmer-facing certificate; product not research. |
| Mavent Compliance Service (commercial product) — https://mortgagetech.ice.com/products/mavent | Verified, live | Operationalises the patent. 75M+ reviews. Confirms the market exists and is dominated by lender-side tooling. |

### 4.3 Adverse-action explanation (your L1/L2 interface)

| Work | Status | Relation |
|---|---|---|
| **US 11,922,495 B1** — Automatically determining adverse action reason codes (Block, Inc.) | Verified | SHAP values → top-N adverse action reasons. Confirms README. No legality testing, no blocking. |
| **US 12,050,975 B2** — Grouped PDP + SHAP for adverse action reason codes | Verified | Confirms README. Hybrid ranking. Still purely explanatory. |
| Nair, Feng, Hu, Zhang, Chen, Sudjianto — "Explaining Adverse Actions in Credit Decisions Using Shapley Decomposition" (Baseline-Shapley), 2022 | Verified | Peer-reviewed counterpart. Discusses **monotonicity and continuity as requirements for credit models** — relevant to your DTI/score model design. |
| Richey et al., "Explaining Denials: Adverse Action Codes and Machine…" — https://jeremiah-richey.com/pdfs/denials.pdf | Verified | Compares four AAC derivation methods; finds they produce *materially different* reasons. Implication for your work: there is no single correct way to derive a ground — which is exactly why your project correctly refuses to infer grounds and prefers the lender's recorded code. |
| CFPB Circular 2022-03 — https://www.consumerfinance.gov/compliance/circulars/circular-2022-03-adverse-action-notification-requirements-in-connection-with-credit-decisions-based-on-complex-algorithms/ | Verified, official | ECOA/Reg B require *specific* reasons, and opacity is **not** a defence. Your `ground_inferred` marking is the right instinct; this circular is the strongest justification for your B1/B2 split and for refusing to infer grounds silently. |

### 4.4 Temporal / point-in-time legal evaluation (your claimed novelty)

This is where the gap is **narrowest but real**.

| Work | Status | Relation |
|---|---|---|
| **Fertiscan issue #671**, "Legislation versioning and point-in-time queries" — https://github.com/ai-cfia/fertiscan/issues/671 | Verified | **Explicitly lists your exact capability as MISSING:** *"The compliance database holds only the current version… there is no way to retrieve the version that was in force at a given date. This blocks re-evaluation of historical verdicts and makes long-term reproducibility impossible."* This is the clearest evidence that temporal legal evaluation is a recognised unmet need. |
| Arxo Law documentation — https://docs.arxo.io/agent-engineering/context-and-time/ | Verified, commercial product | Treats the date of law as a mandatory, never-defaulted, pinned input; four-hash provenance (`programHash`+`caseHash`→`resultHash`+`codeHash`). Functionally parallel to your `law_as_at` + `governing_clauses` + signed payload. **Not novel as a product feature** — but not academic either. |
| `legal-mcp` — https://github.com/l4b4r4b4b4/legal-mcp | Verified | Git-versioned legal corpus, "law as of date" queries. Same capability, different storage strategy. |
| VisuaLaws (UBC course project) — https://www.cs.ubc.ca/~tmm/courses/547-15/projects/kim-yasha/report.pdf | Verified, student project | Visualises law-as-of-date. Confirms the capability is understood to matter. |

**Conclusion on novelty:** point-in-time legal evaluation is *not* an unclaimed idea — it is
an acknowledged gap in compliance tooling and an implemented feature in at least two
products. Your **byte-identical reproducibility claim** (Part F: extending the registry
after the fact does not perturb an earlier certificate) is the part that is harder to find
elsewhere and is the strongest defensible technical contribution you have.

### 4.5 Neuro-symbolic compliance (your framing)

**Warning: this area is now crowded and moving fast.** Verified recent works:

| Work | Year | URL |
|---|---|---|
| GraphCompliance — policy/context graph alignment for GDPR, +4.1–7.2pp micro-F1 over LLM/RAG baselines | 2025 | https://arxiv.org/html/2510.26309 |
| NeuReg — neuro-symbolic QA generation from regulation (ACM) | 2025 | https://dl.acm.org/doi/pdf/10.1145/3731443.3771375 |
| ComplianceTwin pilot — Stanford CodeX, neuro-symbolic AI for EU regulatory compliance (with Tieto, Vaisala, iLOQ, PwC Finland) | 2025–26 | https://law.stanford.edu/codex-the-stanford-center-for-legal-informatics/projects/neuro-symbolic-ai-for-regulatory-compliance-the-compliancetwin-pilot/ |
| HORAE — domain-agnostic regulation modelling language, IJCAI 2025 | 2025 | https://dlnext.acm.org/doi/10.24963/ijcai.2025/1039 |
| Neuro-Symbolic Compliance-as-Code (NS-CaC) | 2025 | https://exa.ai/library/publication/gwykwd0h0hg |
| Thakur — Neuro-Symbolic Reasoning for Cyber Compliance Violation Detection | 2025 | https://ccsenet.org/journal/index.php/cis/article/view/0/52073 |

**Implication:** "neuro-symbolic compliance system" alone is now a crowded, low-novelty
phrase. It will not carry a novelty claim in 2026. Your defensible claim must be the
*specific* combination and the *temporal* property — not the label.

### 4.6 The problem domain — and your strongest external corroboration

**Your central empirical claim is independently corroborated.** This is the most
underrated asset in the project and I did not see you claim it.

| Source | Finding | URL |
|---|---|---|
| **NABARD All India Rural Financial Inclusion Survey 2021–22** (published Oct 2024) | Only **9.5%** of households with <0.01 ha hold a valid KCC, vs **>60%** for >1 ha. 30.1% for ≤0.40 ha, 54.3% for 0.41–1.00 ha, 62.7% for 1.01–2.00 ha. Overall 44%. | https://www.thehindubusinessline.com/data-stories/data-focus/skewed-access-marks-kisan-credit-card-growth-story/article69900550.ece |
| ICAR, *Indian J. of Agricultural Sciences* (2025) — NSS 77th round unit data | Only **19.12%** of agricultural households report having a KCC; outreach limited among disadvantaged and female-headed households. | https://epubs.icar.org.in/index.php/IJAgS/article/view/146970 |
| Jakhar, Chandar & Sarsana (2024) — tenant farmers, Rajasthan & Haryana, n=320 | **34.06% of tenants report no institutional loan access "because of landlessness."** | https://exa.ai/library/publication/sn7bsp7h3yz |
| Beriya (2020) — ICT/KCC inclusion | Explicitly recommends including landless cultivators (tenants, sharecroppers, oral lessees) within KCC. | https://exa.ai/library/publication/zk1yqgwn63q |
| Chanda (2020), *Development and Change* | KCC state/district adoption patterns; no productivity effect found. | https://journals.sagepub.com/doi/abs/10.1177/0976747919872353 |
| Gupta, Tripathi & Yadav (2025) — NSSO 70th vs 77th | Deprived groups continue to rely on informal credit. | https://ideas.repec.org/a/ags/ajaees/389104.html |
| Chaudhury & Chakravarty (2026) — NSS 77, ~58,000 households | KCC access substantially increases share of formal loans. | https://ideas.repec.org/p/mad/wpaper/2026-307.html |

> **This is your answer to "is the problem real?"** NABARD's independent survey reproduces
> the same monotone exclusion gradient you found in NSS Statement 5.8, from a different
> enumeration. **Put this in the report.** It converts your problem statement from
> "the author observed a gradient" to "the gradient is corroborated by the central
> agricultural credit survey body in India." That is a real external validation you
> currently do not claim and should.

---

## 5. Originality and contribution analysis

### 5.1 Category

**Category C — a practical application containing meaningful engineering decisions**,
with a technical contribution (the temporal instrument registry) that pushes toward D.

Not B (integration), because the temporal registry and the reproducibility property are
substantive design contributions. Not D yet, because no independent party has confirmed
the rule encoding is correct, which is what would demonstrate the contribution rather
than assert it.

### 5.2 Three levels

**Problem originality — Partial.**
Agricultural credit exclusion of tenant farmers is *not* new; §4.6 shows seven sources over
twenty years. Your contribution is a **reframing**: from a policy problem (fix the rules)
to an enforcement/verification problem (the rules are fine; nobody checks them, and when
someone is refused, no artifact records *why* or *under which version of the law*).
That reframing is genuinely useful and defensible. It is not a new problem.

**Technical originality — Genuine but bounded.**
Each component is individually known: law-as-Prolog (1986), compliance blocking (patent
2000/2010), adverse-action ground extraction (patents 2019/2024), point-in-time law
(Fertiscan gap; two commercial products).
The **combination** — *take the ground → resolve the instrument in force on the decision
date → block the decision if impermissible → emit a signed certificate the citizen can
verify offline* — is not found in any single prior work I located.
The strongest specific contribution: **Part F's byte-identical reproducibility under
registry extension.** Fertiscan's issue #671 names exactly this as unsolved in their
system; your Part F shows it working and tested.

**Experimental contribution — Weak. This is the problem.**
- Part A (22 golden cases) is genuinely independent of the generator and can fail. It does not fail. But n=22, written by the same person who wrote the Prolog — **independence of *implementation*, not of *judgement*.**
- Part B is 100% agreement between two implementations of one reading, both authored by you. The README says this plainly, which is commendable, but it is a consistency check.
- Part D and F are excellent internal property tests.
- Part E validates the *corpus*, not the *system*.
- The only external number (German AUC 0.82) measures a model you explicitly claim nothing about.

**No external validation exists for the system's central claim.**

### 5.3 Strongest defensible contribution — stated precisely

> A point-in-time entitlement auditor for Indian agricultural credit that resolves each
> refusal against the regulatory instrument **in force on the decision date**, blocks
> refusals resting on impermissible grounds before issuance, and emits a signed,
> independently verifiable certificate — with the property that an assessment reproduces
> byte-identically after the law has moved on.

Every element of that sentence is implemented, tested, and reproducible. **It is defensible
today, as an engineering contribution.** It is *not* defensible as a claim that the
encoding is legally correct, because nobody but you has checked it.

---

## 6. Technical depth assessment

### 6.1 Strong

**Architecture.** Clean L1–L6 separation with no layer reaching past its neighbour. `pipeline.py` is a genuine orchestrator, not a god object. The `resolve_ground` rank system (recorded > classified > model) is a well-designed precedence rule.

**Failure handling — outstanding, and better than most published systems.** Every silent-wrong-answer path I found was found and closed:
- Malformed date silently selected the wrong law (`InvalidDecisionDate`) — this was a **correctness bug in a legal system that produced a confident wrong answer with no error**
- Derivation failure silently substituted lender policy (`EntitlementDerivationError`)
- Prolog string interpolation via f-strings with naive quoting → `_atom` escaping, 36 injection tests
- Missing key reported as "tampering" → verifier now distinguishes intact / altered / unattributable
- Non-certificate to `/api/verify` returned HTTP 500 instead of 422
- Float `0.0` vs int `0` made untouched certificates fail verification after browser round-trip — this one is particularly sophisticated

**Provenance and reproducibility.** `extract_real.py` rebuilding tables from published PDFs is unusual and excellent. Anyone can verify the numbers against source rather than trusting the README.

**Temporal semantics.** Instrument windows, rule families, `active_clause/3` resolution, and a `REGISTRY/no-instrument-in-force` fallback that records *absence* rather than borrowing an inapplicable provision. Tested at every boundary (53/53), including the exact day of turnover.

**Security.** Env-only secrets, one-directional gate (can never worsen an applicant's outcome — verified by the `never_worse` metric), token-bucket rate limiting with a lock, per-caseworker audit log, honest open-by-default banner.

### 6.2 Weak

**The evaluation is self-referential at its core.** Every oracle is author-authored.

**Scale.** n=1,000 corpus rows sampled from 5,000; n=22 golden cases; n=8 real patterns; n=35 fetched text rows. Adequate for a demonstration; thin for a research claim.

**Single-process Prolog — CRITICAL, VERIFIED DEFECT.** `EntitlementEngine` holds one Prolog
instance and mutates it per request with `_assert_app` → query → `_retract_all`, with **no
lock**. Under concurrent access the sequences interleave.

I verified this rather than inferring it. 4 threads × 5 audits each on one shared engine,
against two fact sets that must yield different clauses (`KCC-MC/4` vs
`RETAIL/creditworthiness`):

```
serial: tenant -> KCC-MC/4 | nonfarm -> RETAIL/creditworthiness
20 audits / 4 threads, one shared engine
  exceptions: 1   wrong-clause reads: 5        <-- 25% wrong, 5% HTTP 500
   ERR (3, 'NestedQueryError', 'The last query was not closed')
   MIS (1, 'RETAIL/creditworthiness', 'KCC-MC/4')
   MIS (2, 'KCC-MC/4', 'REGISTRY/no-instrument-in-force')
   MIS (1, 'RETAIL/creditworthiness', 'PSL-25/9.1(A)(v)')
```

Read what those mismatches mean:
- A **non-farmer was issued `KCC-MC/4`** — the conclusion "entitled farmer denied on
  landholding contrary to KCC eligibility", a legal finding about a person, derived from
  **another applicant's facts**.
- A **genuine tenant farmer was issued `RETAIL/creditworthiness`** and thereby **lost the
  `KCC-MC/4` protection that should have blocked their refusal** — the exact harm the system
  exists to prevent.
- One request raised `NestedQueryError`, which surfaces as **HTTP 500**.

**This is live, not theoretical.** `/api/audit` is declared `def audit(...)`, not `async def`
(`src/api/main.py:115`), so Starlette dispatches it to an anyio worker threadpool (default
40 workers). Concurrent caseworkers therefore hit this path in normal operation. The
346 tests pass because pytest is single-threaded, so the suite cannot detect it.

Reproduce with the snippet above. **This is the most serious finding in this audit and it
should be fixed before anything else.**

**Immutability of the ledger.** SQLite has no `BEFORE UPDATE`/`BEFORE DELETE` trigger on `certificates`. `issue()` only ever INSERTs, so the code path is append-only — but nothing *enforces* it. A "tamper-evident" claim is stronger if the store refuses tampering, not merely if the writer currently doesn't tamper.

**Performance reporting.** "5.4 ms mean, p95 6.0 ms" is a microbenchmark. There is no load test, no concurrency test, no memory profile.

**Documentation as a proxy for depth.** 437-line README + 11 formatted PDFs is excellent presentation. It is not evidence, and an examiner who reads the README before the code will initially over-credit the project.

---

## 7. Verdict detail

### Three strongest aspects

1. **Verified, reproducible correctness claims.** Every number in the README reproduced exactly on re-execution. For a final-year project this is rare and it is the foundation of everything else.
2. **Genuine failure-mode engineering.** 19 documented defect corrections with instrument citations and regression tests. Defect 16 (malformed date silently selecting wrong law) is the kind of bug that would have destroyed the system's credibility in front of a regulator, and it was caught and fixed.
3. **Radical honesty about limits.** The README states plainly that Part B is not external validation, that B2 flatters the fallback, that the in-domain AUC "says nothing about the world," and that one ground is accepted but never tested. Self-disclosure of this quality is itself a strong signal of research maturity.

### Three most important weaknesses

1. **No external validation of the central claim.** Nobody outside the author has confirmed the rule encoding matches the source circulars. Every oracle is self-authored. This is the single thing an external examiner is most likely to press on, and the project has no answer.
2. **Prolog engine is not concurrency-safe — verified, 25% wrong answers under concurrency.** In a system that emits signed legal certificates, returning another applicant's clause is the worst possible failure. And the ledger's append-only property is unenforced. Both are cheap to fix; neither is expensive.
3. **The framing overstates the ML contribution for a Software Engineering degree.** README declares "Domain: Artificial Intelligence — Machine Learning." The neural component is a deliberately ordinary XGBoost where the author claims nothing, and the classifier acts on 1 of 17 real phrasings. For an M.Tech **Software Engineering** programme, the defensible contribution is computable law, temporal compliance and verifiable evidence — which is *stronger* and *better aligned* than the ML framing.

### Evidence that would change the verdict

- An independent expert confirming (or correcting) the 14 instrument encodings → **→ 4**
- 30+ real reported refusal cases with independently determined outcomes → **→ 4**
- If the department rubric requires a publication or a specific report structure not yet met → could pull down

### Nature of the work needed

**Targeted improvements.** No redesign, no rewrite. The architecture is right.

---

## 8. Improvement roadmap

### Level 1 — Essential fixes

| # | Improvement | Current limitation | Rationale | Implementation | Tech | Difficulty | Effort | Impact | Validation | Success criteria | Depends on |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.1 | **Serialise the Prolog engine** ★ | **VERIFIED: 25% of audits returned another applicant's controlling clause; 5% raised `NestedQueryError`→HTTP 500, under 4-thread concurrency. Live because `/api/audit` is a sync endpoint on a 40-thread pool** | A signed legal certificate must never be derived from another applicant's facts. Currently the system can tell a tenant farmer they have no entitlement — the exact harm it exists to prevent | `threading.Lock` around the whole `evaluate()` body, or a Prolog instance per thread/worker (`anyio`/gunicorn `--workers`); add a threaded regression test asserting every result matches its own input set | stdlib `threading`, `pytest` | Easy | **2–4 h** | **High (correctness)** | Threaded test, 8 threads × 50 audits, two contrasting fact sets | 0 wrong-clause reads, 0 exceptions over 400 concurrent audits | — |
| 1.2 | **Enforce ledger append-only** | No DB-level protection; property is convention only | "Tamper-evident" is stronger when the store refuses | SQLite `BEFORE UPDATE`/`BEFORE DELETE` triggers raising | sqlite3 | Easy | **1 h** | Medium | Test that UPDATE/DELETE raise | Both operations raise; `verify_chain` unaffected | — |
| 1.3 | **Get a concurrency + load test** | Only a microbenchmark exists | SE committees ask about this directly | `locust` or `hey` against the running API; record p50/p95/p99, error rate, memory at 1/10/50/100 rps | `locust` | Medium | **4–6 h** | Medium | Results table + graph in report | p95 < 50 ms at 10 rps; 0 errors at 50 rps; no contention | 1.1 |
| 1.4 | **Confirm the actual VIT rubric** | Programme-specific rules not publicly verifiable | Wrong assumptions here cost marks | Read `SWE3004_Review1_KisanCert_22MIS0340.pdf`, the school handbook, ask the project coordinator about publication/plagiarism/report-structure requirements | — | Easy | **1–2 h** | High | Written answer from coordinator | Every requirement mapped to an artefact in hand | — |
| 1.5 | **Close or document the `kcc_registered` gap** | Ground accepted, no rule tests it, refusal silently stands | A known silent-failure path in a system about enforcing refusals | Either find the instrument text that settles it and write the rule, or make the system **surface** the gap on the certificate (`unchecked_grounds: [...]`) | Prolog, Python | Medium | **4–8 h** | High | Golden case for a `kcc_registered` refusal | Either the refusal is blocked with a citation, or the certificate names the gap | — |

### Level 2 — Highest-value improvements

| # | Improvement | Current limitation | Rationale | Implementation | Tech | Difficulty | Effort | Impact | Validation | Success criteria | Depends on |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2.1 | **Independent validation of the instrument encoding** ★ | Every oracle is author-authored; no one else has confirmed the rules match the circulars | **The single highest-value thing you can do.** Converts the central claim from assertion to evidence | Produce a one-page-per-instrument table (tag, paragraph, quoted text, encoded predicate). Send to 2 independent reviewers — an agri-bank credit officer / DAF-finance officer, and a law academic or agri economist. Record disagreements and fix them | Manual + document | Medium | **8–15 h** (incl. their time) | **High** | Signed review with per-instrument verdicts | ≥2 independent reviewers; ≥90% clauses confirmed; all disagreements resolved or documented | — |
| 2.2 | **Expand `real_cases.py` from 8 to 30–50 independently sourced refusals** | n=8, of which 2 are not caught | Turns "demonstration" into "evaluation on real cases". Recruits real-world external validity | Mine RBI Ombudsman annual reports, SLBC minutes, State-level grievance reports, NABARD, court judgments, RTI. For each: record the facts, the source URL, and the outcome determined **from the instrument, not from the engine** | Manual research | Hard | **25–40 h** | **High** | Each case has a source URL and an independently reasoned expectation | ≥30 cases; report precision/recall/F1 on the set; publish the confusion matrix | 2.1 |
| 2.3 | **Claim the NABARD corroboration explicitly** | §4.6 corroboration is in your data but nowhere claimed in the README | Converts the problem statement from author-observation to independently corroborated fact | Add a section citing NABARD AIRFIS 2021-22 (9.5% vs >60%), ICAR NSS-77 (19.12%), and the n=320 tenant study (34.06% no access), with a table comparing their gradient to yours | Writing | Easy | **2–3 h** | **High** | Report §1.2 | A reviewer sees external corroboration without hunting | 1.4 |
| 2.4 | **Reframe from AI/ML to Software Engineering** | Declared domain is "AI — Machine Learning"; the ML is peripheral and disclaimed | Aligns with an M.Tech **SE** programme and puts the strongest work forward | Re-title, re-order contributions: (1) temporal legal rule base, (2) verifiable evidence architecture, (3) enforcement semantics, (4) the risk model as infrastructure | Writing | Easy | **3–5 h** | **High** | Report title/abstract/§1 | Title reflects the actual contribution | 1.4 |
| 2.5 | **Ablation study on the temporal machinery** | Part F shows a property but not the *value* of it | Demonstrates a design decision was measured, not assumed | Four variants: (a) full system; (b) no decision date — judge under current law; (c) no validity windows — latest instrument always; (d) no gate. Report accuracy, false-block rate, and certificate reproducibility for each | pytest-benchmark harness | Medium | **6–10 h** | **High** | Ablation table + plots | (c) produces materially wrong conclusions on the ₹1,80,000 / 2024-vs-2026 case; (b) misjudges all pre-2025 rows; (a) 100% reproducible, others not | — |
| 2.6 | **Differential testing against an independent oracle** | Part B is two implementations *by the same author* | Makes consistency testing meaningful | Implement a second oracle in Prolog (not Python) or via a rule engine with different semantics; disagree on corpus rows and adjudicate every disagreement | Prolog / Drools | Hard | **12–20 h** | Medium-High | Disagreement report | Every disagreement adjudicated in writing | 2.1 |
| 2.7 | **Statistical treatment of golden cases** | 22/22 reported as a bare count | Shows rigour; also honestly bounds the claim | Report the count **with** the note that 22 cases cannot establish correctness — e.g. add 8–10 *adversarial* cases the engine might plausibly fail (boundary hectares, allied-activity limits, MISS year boundaries) | Prolog tests | Medium | **5–8 h** | Medium | Test results | ≥30 cases, including ≥5 that probe boundaries | — |

### Level 3 — Advanced enhancements (only after Level 1–2 complete)

| # | Improvement | Rationale | Effort | When justified |
|---|---|---|---|---|
| 3.1 | **Share-of-holding fact for landless categories** | Your own code comment admits 9.4(iii) collapses into 9.4(i) because one landholding field can't distinguish a share cropper's share from the plot worked. Adding the fact makes the rule faithful | 15–25 h | If time is plentiful; it closes a self-identified modelling gap |
| 3.2 | **Extend to a second jurisdiction** (Tamil Nadu / a second country) | Tests whether the architecture is genuinely policy-agnostic or overfitted to India | 25–40 h | Only if pursuing a research paper |
| 3.3 | **RBI Ombudsman grievance-corpus mining at scale** | Could yield the real dataset that doesn't exist — the project's stated blocker | 30–50 h | High effort, high variance; the actual RO-filed data is usually not public |
| 3.4 | **Formal verification of gate properties** | Prolog admits proof; you could *prove* "gate never worsens an outcome" rather than test it | 20–30 h | Elegant, strong for a viva, not required |

### Level 4 — Optional polish

Documentation tidy-up · README structure · demo video · bilingual certificate QA by native speakers (you already flag translations as unchecked — getting one native speaker to review the Tamil and Kannada text would let you drop that caution). Low academic value; do it last.

---

## 9. What NOT to build

- ❌ **Blockchain / smart contracts.** The certificate is already hash-chained and signed. A chain adds nothing a farmer or Ombudsman needs, and reviewers discount it as buzzword compliance.
- ❌ **A deep-learning model for the reason classifier.** 274 training rows cannot support one. The honest abstaining design is *better* and is worth more in a viva than a fabricated accuracy figure.
- ❌ **A frontend/UI rebuild.** The existing two-interface design is already thoughtful and audience-appropriate.
- ❌ **An LLM anywhere in the decision path.** Adds non-determinism and hallucination risk to a system whose entire value proposition is deterministic, citable reproducibility. If you want an LLM, use it offline to help *draft* new instrument registry entries for human review — never in the derivation.
- ❌ **Blockchain, IoT sensors, a mobile app, a chatbot farmer advisor.** Pure scope inflation.
- ❌ **Expanding the synthetic corpus to 100,000 rows.** More rows of the same generated marginals add zero evidence. The limit is *oracle independence*, not sample size.

---

## 10. Experimental evaluation design

Each experiment targets a claim that is currently unproven. **All numbers below are targets, not results.**

### E1 — Independent rule-encoding validation ★ (highest value)

- **Hypothesis:** The 14 instrument encodings match the published text at the cited paragraph.
- **Baseline:** The author's own reading (current state).
- **Method:** Per-instrument sheet: tag, citation, paragraph, verbatim quote, encoded predicate, reviewer verdict (correct / incorrect / unverifiable). Send to ≥2 independent reviewers.
- **Metrics:** % clauses confirmed; number and severity of disagreements.
- **Sampling:** All 14 instruments, all ~20 clauses. Census, not sample.
- **Output:** Table + a "corrections applied" section mirroring your defects table.
- **Rejects hypothesis if:** >10% of clauses disputed, or any dispute reveals a systematic misreading.
- **Effort:** 8–15 h. **Do this first.**

### E2 — Real-case detection performance

- **Hypothesis:** The system detects unlawful refusals in real reported cases at high precision.
- **Baseline:** Majority-class (always "lawful"); and a rules-lite variant with no state overlay.
- **Dataset:** The 30–50 independently sourced cases from 2.2.
- **Metrics:** Precision, recall, F1 on "unlawful refusal detected"; confusion matrix; explicit list of misses with reasons.
- **Runs:** Deterministic — one run, but every case independently adjudicated.
- **Output:** Confusion matrix + per-case table.
- **Caveat to state:** n≈40 gives a wide CI on recall. Report Wilson intervals, not bare percentages. **Your classifier summary already does this correctly — match that standard here.**
- **Depends on:** 2.1, 2.2.

### E3 — Ablation on temporal machinery (design justification)

- **Hypothesis:** Validity windows + point-in-time resolution are load-bearing, not decorative.
- **Variants:** (a) full; (b) no decision date; (c) no windows — latest instrument always; (d) no gate.
- **Workload:** 1,000-row corpus spanning 2019–2027, plus the 13 temporal outcome cases.
- **Metrics:** Clause-binding accuracy vs. dated oracle; false-block rate; certificate byte-reproducibility after registry extension.
- **Runs:** 5 seeds (or 1 if fully deterministic — report which).
- **Expected qualitative result:** (c) must misjudge the ₹1,80,000 / 2024-vs-2026 case; (b) must misjudge all pre-2025 rows; only (a) is reproducible.
- **Effort:** 6–10 h. **This is the experiment that proves your design decision was measured.**

### E4 — Corpus fidelity sensitivity

- **Hypothesis:** Part E calibration is robust to seed and corpus size.
- **Method:** Regenerate at seeds {42, 7, 2024, 31337} × n ∈ {1000, 5000, 20000}.
- **Metrics:** Max absolute deviation on access and size-class share; SMF share vs. AgCensus.
- **Runs:** 12 configurations.
- **Output:** Box plot of deviation by configuration.
- **Strengthens:** turns "0.94 points" from one lucky seed into a distribution. Cheap and convincing.
- **Effort:** 3–4 h.

### E5 — Certificate integrity under adversarial mutation

- **Hypothesis:** The certificate resists mutation, truncation, reordering, key rotation and key revocation.
- **Method:** Extend Part C beyond field mutation: field deletion, field reordering, payload truncation, `prev_hash` splicing, valid-re-sign with an unauthorised key, verification after legitimate rotation and after revocation.
- **Metrics:** Detection rate by attack class; false-positive rate on untouched certificates.
- **Runs:** ≥100 per attack class.
- **Note:** Include the cross-language canonicalisation test (Python vs JS vs another JSON implementation) — your `_normalise_numbers` comment shows you've already found this class of bug once; prove it's closed.
- **Effort:** 5–8 h.

### E6 — Latency and throughput under load

- **Hypothesis:** The single-Prolog architecture meets interactive latency at realistic caseworker concurrency.
- **Baseline:** p95 of the existing microbenchmark.
- **Method:** `locust` at 1/10/50/100 rps for 5 min each; measure p50/p95/p99, errors, RSS, SQLite lock contention.
- **Runs:** 3 per level.
- **Expected:** Reveals the concurrency defect from 1.1 as a real error rate rather than a theoretical concern. **Run this before fixing 1.1 — it makes the fix evidence-driven.**
- **Effort:** 4–6 h.

---

## 11. Researchable contribution directions

### Direction A — Point-in-time compliance auditing for regulated lending ★ RECOMMENDED

- **Title:** *Point-in-Time Compliance Auditing for Regulated Credit: Verifiable, Reproducible Assessment of Refusals Against the Law in Force*
- **Problem:** A refusal made in June 2024 cannot be judged by a 2026 rulebook; but most compliance tools evaluate against the current law, making historical verdicts unreproducible — a gap explicitly named in production systems (Fertiscan #671).
- **Research question:** Can an auditor that resolves law by decision date produce verdicts that remain reproducible years later, and at what engineering cost?
- **Gap:** Established by Fertiscan's issue, two commercial implementations, and Sergot's own 1986 observation that time is an imprecision in law-as-logic. **No academic work I located measures the reproducibility property.**
- **Approach:** Your existing system, plus E1, E3, E5. Add a formal model of the reproducibility property and an empirical cost study (storage, latency, maintenance burden of a growing registry).
- **Contribution:** (i) an operational definition of *temporal compliance reproducibility*; (ii) evidence it is achievable at ~5 ms/audit; (iii) a comparison against the two commercial implementations.
- **Implementation change:** Minimal — mostly evaluation.
- **Methodology:** E1 + E3 + E5 + a registry-growth cost curve.
- **Risks:** Narrow field; single domain; reviewers may want more jurisdictions.
- **Effort:** 30–45 h total.

### Direction B — Ground provenance in adverse-action systems

- **Title:** *Provenance-Grounded Adverse Action: Why the Reason Recorded, Not the Model's Biggest Feature, Is the Right Input to a Compliance Decision*
- **Problem:** Industry practice (Block, Experian patents) derives reasons from model attribution. Your B1/B2 split shows the cost of the wrong choice (binding accuracy 100% → 94.5%; inferred ground wrong 1 in 4).
- **Question:** How much legal-decision accuracy is lost when the ground is inferred rather than recorded, and can provenance marking keep an inferred ground safe?
- **Gap:** Richey et al. show different AAC methods yield materially different reasons; **nobody measures the legal-consequence delta between recorded and inferred grounds.**
- **Approach:** Your B1/B2, generalised — measure across jurisdictions, add a cost-benefit on whether integrating a recorded reason code is worth the integration cost.
- **Contribution:** An empirical answer with a defensible practical recommendation.
- **Effort:** 20–30 h on top of existing assets.
- **Risk:** Needs the direction to survive review; the classifier's abstention may make it read as "don't do this."

### Direction C — Corpus generation calibrated to published marginals when no real data exists

- **Title:** *Calibrated Corpus Construction for Regulated-Decision Systems: Reproducing Published Marginal Distributions Without Claiming Ground Truth*
- **Problem:** Genuinely common and genuinely under-solved — how do you evaluate a system whose data cannot be obtained?
- **Approach:** Formalise the calibration-plus-labelling discipline; report which properties of the real distribution are preserved (marginals) and which are invented (decisions, reasons), and show how that separation can be reported honestly.
- **Contribution:** Methodological, transferable.
- **Risk:** Lower visibility; reads as methodological rather than as a system. **Weakest of the three for a final-year project.**

### Recommendation

**Direction A.** It is the only one where your *existing, already-working* system is the contribution rather than a limitation. It needs the least new code, rests on experiments you can actually run, and the gap is documented by real systems rather than asserted. Directions B and C are publishable-shaped but require assets you do not have (real ground-truth data; a methodological audience).

**On novelty:** I am **not** claiming A is novel. Point-in-time evaluation exists commercially. Before any novelty claim you would need: a full-text review of the Arxo Law and legal-mcp implementations, the LegalRuleML and Akoma Ntoso temporal specifications (both explicitly model validity periods — you must address them), and a search of ICAIL/AI&Law proceedings. **Until then, claim engineering contribution, not novelty.**

---

## 12. AI-assisted development and project ownership

### Is the project academically valid?

**Yes, on the evidence.** VIT's published regulations I could locate specify assessment by report, reviews and viva. **Nothing I found prohibits AI-assisted development**, and I cannot verify a VIT-specific rule either way — **ask your supervisor and project coordinator (1.4).** Note that many universities require *disclosure* of AI use in academic work. Do this proactively; an undisclosed use discovered at viva is far worse than a disclosed one.

### The honest position to take

> "I used AI coding tools. My responsibility was the specification, the instrument research, the design decisions, the review of every generated change, the test suite, and the validation design. Here is the evidence for each."

You can back that, because this repository contains unusually good evidence of human-directed engineering: **19 numbered defects with citations to instrument text and regression tests**, and README prose that argues against the project's own headline numbers. **AI tools do not produce that.** They produce plausible code; they do not produce "defect 18: PSL-25 para 9.4(iii) as published reads 'whose share of landholding is within the limits prescribed for SMFs' — the qualifier was dropped." That is a human having read the circular.

### Ownership checklist

**You must be able to answer these unaided:**

**Architecture & data flow**
- [ ] Walk the full path: API request → `pipeline.audit()` → `resolve_ground()` → `engine.evaluate()` → Prolog → `apply_gate()` → `CertificateAuthority.issue()` → verify
- [ ] Explain why the gate is one-directional and what it means if it were not (defect 5)
- [ ] Explain why `ground_source` has a rank system rather than a cascade

**The Prolog rule base**
- [ ] Explain `instrument/7`, `clause_instrument/2`, `clause_family/2`, `active_clause/3` and why the registry is *data not program*
- [ ] Explain why `in_force/2` uses lexical date comparison and what that makes mandatory (`_validated_date`)
- [ ] Explain defect 11 — the cut placement bug that silently put lender policy on an entitled farmer's certificate
- [ ] Explain why `violation/3` is separate from `controlling_clause/3`

**Cryptography**
- [ ] Explain hash chaining: what `prev_hash` prevents
- [ ] Explain why the signature covers the *hash* and what that buys
- [ ] Explain what the certificate does **not** prove (facts are true; issuer was honest)
- [ ] Explain defect 14 — why a missing key is not evidence of tampering
- [ ] Explain `_normalise_numbers` and the cross-language canonicalisation bug

**Data & evaluation**
- [ ] Explain what is drawn from NSS 5.8, what from AgCensus, and what is *modelled*
- [ ] Explain `_fit_score_means` — what is fitted and what is measured
- [ ] Explain why Part B is a consistency check and not validation
- [ ] Explain why Part A is the meaningful test
- [ ] Explain the `MIN_N=50` threshold you disclosed

**AI-specific ownership**
- [ ] Name one AI-generated defect you found and fixed. *(Defect 13's fall-through is ideal — you can explain it fully.)*
- [ ] Name one thing you added the AI did not suggest
- [ ] Name one thing you deliberately did **not** build
- [ ] Explain why the classifier abstains and why that is a feature
- [ ] Explain why you did not use an LLM in the decision path

### Study deepest (highest viva risk)
1. **Temporal resolution** — the temporal registry and Part F. Your best contribution and the most likely deep probe.
2. **The calibration-vs-measured distinction** — the question "which numbers are real?" will be asked, and your answer is the strongest thing you own.
3. **Defects 11, 13, 16** — all three show *finding* bugs, which is exactly what an examiner wants to see.

---

## 13. Documentation and evaluation readiness

### Present and strong

`README.md` (437 lines, defect table, honest limits) · `PROBLEM_RESEARCH.md` · `EXPLAINED_FROM_SCRATCH.md` · `REVIEW2_GLOSSARY.md` · `REVIEW2_SPEECH.md` · `DEMO_SCRIPT.md` · six Excalidraw figures (colour + B&W print builds) · Review-1 and Review-2 documents and decks · `KisanCert_Walkthrough.ipynb` · `data/real/SOURCES.md` · `RULE_PROVENANCE.md`

This is already far above typical final-year documentation. **The deficiency is not quantity; it is that the strongest external evidence (§4.6 NABARD corroboration, §2.1 independent review) is not yet in it.**

### Gaps against the standard report structure

| Deliverable | Status | Action |
|---|---|---|
| Abstract | Likely present in Review-2 doc | Reframe per 2.4 |
| Problem statement | Strong | **Add NABARD corroboration (2.3)** |
| Literature review | **Partial — four references, no academic papers** | **Expand to 12–15 with §4; this is currently the weakest deliverable** |
| Research gap | Not clearly stated | Write it explicitly, anchored on Fertiscan #671 + Sergot 1986 |
| Requirements & design | Strong | — |
| Architecture & design diagrams | Strong (6 figures) | — |
| Implementation methodology | Strong | — |
| Testing & experimental results | **Strong internally, externally weak** | **Add E1, E2, E3, E6** |
| Comparison with existing work | **Weak — 4 prior-art items, no table** | **Build a comparison table from §4** |
| Limitations & future work | Unusually strong | — |
| References | Verify all against source | — |
| Reproducibility instructions | Strong (`demo.sh`) | — |

**The two genuine gaps are the literature review and the comparison with existing work.** Both are cheap to fix and both are the first thing an examiner forms an opinion from.

---

## 14. Final decision

### 1. Final verdict
**Potentially sufficient — and closer to sufficient than most projects at this stage.** It meets a reasonable provisional standard now, and would meet a demanding one after Level 1 + 2.1 + 2.3 + 2.4.

### 2. Confidence
**Medium-high.** High on the engineering (verified by execution). Medium on the academic requirement (rubric not publicly available). Not higher because I cannot see your department's project guidelines or your supervisor's expectations.

### 3. Readiness score — **80 / 100**

*My analytical estimate, not a VIT grade.*

| Dimension | Weight | Score | Evidence |
|---|---:|---:|---|
| Problem significance & grounding | 10 | **9** | Seven independent sources incl. NABARD; §4.6 |
| Architecture & software engineering | 15 | **13** | Clean L1–L6; outstanding failure handling; −2 concurrency |
| Correctness of core mechanism | 15 | **13** | Temporal registry works, tested at boundaries; −2 for unverified-by-anyone encoding |
| Testing & validation depth | 15 | **10** | 346 tests + 6-part harness; **−5 for total oracle self-dependence** |
| Originality / contribution | 10 | **6** | Real combination-level contribution; each component known; "neuro-symbolic" now crowded |
| Documentation & reproducibility | 10 | **10** | Exceptional; provenance checkable from source PDFs |
| Deployment realism & security | 5 | **4** | Auth, rate limit, audit log; −1 unenforced append-only |
| Reporting & academic framing | 10 | **5** | Strong prose, but weak lit review/comparison and AI-domain mis-framing |
| Evidence of external validation | 5 | **0** | **None. This is the zero.** |
| Reproducibility of the research itself | 5 | **0.5** | Code reproducible; the *legal encoding* is not independently checkable |
| **Total** | **100** | **80.5 → 80** | |

### 4. Minimum viable improvement plan
Get to defensible in **~20 hours**:
1. **1.4** Confirm the actual rubric (1–2 h) — do this today
2. **1.1** Serialise the Prolog engine + concurrency test (2–3 h)
3. **2.1** Independent review of the 14 instrument encodings (8–15 h) ← **this is the one that matters**
4. **2.3** Claim the NABARD corroboration (2–3 h)

### 5. Recommended high-quality version
Add: **2.2** (30–50 real cases), **2.4** (reframe to SE), **2.5** (ablation), **E5/E6** (adversarial crypto + load test), **2.7** (adversarial golden cases), expanded literature review. **~90–110 hours total.** That produces a genuinely strong final-year project with a defensible, externally-supported contribution.

### 6. What NOT to build
Blockchain · deep learning on 274 rows · UI rebuild · LLM in the decision path · mobile app · a bigger synthetic corpus.

### 7. Time-based roadmap
**Deadline not supplied — I need it to prioritise.** Assuming ~4 weeks of focused part-time work:

| Week | Do | Outcome |
|---|---|---|
| 1 | 1.4, 1.1, 1.2, 2.3 | Rubric confirmed; concurrency fixed; problem corroborated |
| 2 | 2.1, 2.5, E4, E6 | Independent review in; ablation; load test |
| 3 | 2.2 (partial), 2.4, literature review, comparison table | Real-case evaluation started; reframed; lit review done |
| 4 | 2.2 (finish), E5, 2.7, final report, deck, viva prep | Complete |

**If you have less than 2 weeks:** do only 1.4, 1.1, 2.1, 2.3, and the literature review expansion. Those five are the difference between "good" and "excellent" here.

### 8. Evidence checklist
- [ ] Independent instrument review with named reviewers and per-clause verdicts **(2.1)**
- [ ] 30–50 sourced real cases with independent expectations **(2.2)**
- [ ] Ablation table **(2.5)**
- [ ] Load-test results with p50/p95/p99 **(E6)**
- [ ] Adversarial certificate test results **(E5)**
- [ ] Calibration sensitivity across seeds **(E4)**
- [ ] Comparison table vs §4 prior art
- [ ] Literature review, 12–15 refs, with URLs
- [ ] The NABARD/ICAR corroboration table **(2.3)**
- [ ] Confirmation of VIT rubric + compliance with it **(1.4)**
- [ ] AI-use disclosure statement, if required

### 9. Viva readiness — the five questions that will decide it

1. **"Your Part B shows 100% agreement. Why isn't that validation?"**
   *Because both implementations are mine and encode one reading. It proves the Prolog and the Python labeller agree; it does not prove the reading is right. Part A is closer — 22 cases written from the instrument text — but I wrote those too. The honest answer is that independent confirmation is the missing piece, which is why I sought external review of the instrument encodings.*

2. **"What is the one thing here that is genuinely yours?"**
   *Resolving law by decision date, and proving the assessment reproduces byte-identically after the registry grows. Fertiliscan's issue tracker names point-in-time versioning as a missing capability that blocks historical re-audit; my Part F shows that working, tested at 5/5.*

3. **"Why Prolog, not Python rules?"**
   *Because the rules reason over negation and defaults — "not bad repayment capacity," "no instrument in force." Expressing that procedurally is where bug 11 came from: a cut misplaced so the derivation failed silently and the system substituted the lender's own policy on a certificate that recorded the farmer as entitled. Non-monotonic logic makes that class of error harder to write.*

4. **"Your neural component — what does it contribute?"**
   *Honestly: little, and I don't claim otherwise. It's a stand-in for the lender's engine; the audit runs fine without it. The classifier reads a ground from free text when the lender didn't record a code — at its confidence floor it acts on 1 of 17 real phrasings. Safe and nearly silent. I kept the abstention because a wrong ground silently strips a farmer of a protection.*

5. **"How would this behave in production?"**
   *The single Prolog engine is serial and is currently the main scaling limit — that's why I added the rate limiter, and it's why I added a lock and a concurrency test. Beyond that: the gate can never worsen an applicant's outcome, which is a hard guarantee I test rather than assume. What it can't do is attest that the facts entered were true, or that the issuer held its key honestly — and the certificate says so rather than implying otherwise.*

### 10. Immediate next action

**Two things, in this order, this week.**

**(1) Fix the Prolog concurrency defect.** It is verified, it is live in the deployed API, and
it can return another applicant's legal conclusion. Hours, not days. Add a threaded
regression test so it cannot come back.

**(2) Send the 14-instrument encoding table to two people who can judge it.**

You have already done the hard part: a system that works, a defect log that proves genuine
engineering, and documentation more honest than most published systems. What is missing is
not more code. It is **one independent person confirming that the fourteen rules say what
you say they say.** Everything else on this roadmap is secondary.

**One caution on framing.** This audit found a 25%-wrong-answer concurrency bug that 346
tests missed, in a system whose README lists 19 self-found defects. If you present the
project without disclosing it, an examiner who probes concurrency will find it and it will
read very badly. If you present it *with* the reproduction and the fix, it becomes your
strongest single piece of evidence of engineering judgement — which, for a Software
Engineering degree, it demonstrably is. Finding the 20th defect by stress testing belongs in
the same list as the other 19.

---

## Appendix: Confidence and limitations of this evaluation

- **High confidence:** code quality, test results, evaluation results, architectural assessment — all verified by execution and inspection.
- **High confidence:** prior-art citations in §4 — all verified against primary sources; all four README citations are accurate.
- **Medium confidence:** originality assessment — based on accessible sources; LegalRuleML and Akoma Ntoso temporal specifications were not read in full and could narrow the novelty gap. A patent search by a professional would be needed before any filing.
- **Low confidence / unverified:** VIT programme-specific project regulations. **This must be confirmed with your department.**
- **Not assessed:** the contents of the generated PDFs, the rendered notebook, and `research_notes/` (untracked scratch).