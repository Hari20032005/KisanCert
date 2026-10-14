# Handoff: pre-review fixes for KisanCert

> **Status: complete. Kept for the record; do not run it again.** Tasks 0-5 landed in pull requests
> #1 (`fda21f1`) and #3 (`574eaa3`), with two extra fixes found along the way (ledger issuance races and
> verifying records signed before whole-number decimals were folded). The design decision it asked about,
> aligning the SHAP fallback's `landholding_acres` with the rule base's `landholding`, was made in #4
> (`19ab34d`, commit `f4502a0`): it changes no evaluation figure and can only escalate a refusal. External
> anchoring of the ledger head, RFC 8785 canonical JSON and replacing pyswip remain future work.

Paste the block below into a new cloud session opened on this repository. It is
also committed here so the session can re-read it.

```text
You are continuing work on KisanCert, a final-year project (Hariharan S, 22MIS0340, VIT SWE3004) that audits whether a bank's refusal of an Indian farm loan was lawful: an XGBoost risk model, an SWI-Prolog rule base (14 dated RBI instruments; clause families resolved by decision date), a one-directional gate, a free-text reason classifier, a SHA-256 hash-chained Ed25519-signed certificate ledger, and a FastAPI console. The final review is imminent, so the live demo must keep working: correctness and demo safety outrank everything else.

START by reading, in this order: README.md; docs/HANDOFF_FINAL_REVIEW_FIXES.md (this prompt); reports/KisanCert final review improvements.md; then the relevant file under research_notes/KisanCert final review improvements/. Treat the notes as leads, not facts. Each claim carries an evidence grade (LOCAL EXPERIMENT / PRIMARY / SECONDARY / UNVERIFIABLE). Re-run anything before you change code or wording because of it, and never upgrade an UNVERIFIABLE or SECONDARY claim to a stated fact.

SETUP (the cloud box has none of this)
1. SWI-Prolog 10 (ppa:swi-prolog/stable; Ubuntu's default 9.0.4 is untested) plus libgomp1.
2. python3 -m pip install -r requirements.txt   (pyswip resolves to 0.3.x)
3. python3 -m src.data.augment -n 5000 ; python3 -m src.model.train ; python3 -m src.model.train_reason_classifier
   Then run `git checkout eval/reason_classifier_summary.json`. That script rewrites a tracked file and the change must not be committed.
4. python3 -m pytest. Baseline is 346 passed, 1 skipped on Python 3.10. On Python 3.11 or later, 2 date tests fail because date.fromisoformat accepts "20260901"; task 0 fixes that.
Work on branch claude/final-review-fixes. One commit per task, with the full suite green before each commit. Open a PR and do not merge it. Never write keys, tokens or passwords into any file. keys/*.pem and data/*.db are gitignored; keep it that way.

TASKS, in order. Each needs a test that fails before the change and passes after.
0. Strict ISO date. Reject anything that is not YYYY-MM-DD with re.fullmatch in EntitlementEngine._validated_date (src/rules/engine.py).
1. Thread-safety (verified defect). /api/audit is a sync endpoint, so FastAPI runs it in a thread pool over ONE shared pyswip engine whose facts use the fixed name `app`. Concurrent requests interleave assert/retract: 25-40% wrong controlling clauses at 2 threads, and a hang at 16. Add ONE module-level threading.RLock in src/rules/engine.py and wrap every method that touches self.prolog (evaluate, citation_for, governing_clauses, instruments_in_force). Regression test: 16 threads x 300 audits over two contrasting applications (tenant farmer, deny, no_land_title -> mandatory_review KCC-MC/4; owner cultivator, prior_default -> deny) must equal the sequential results, under pytest-timeout. Adapt the scripts in research_notes/.../testing_scripts/ (they contain absolute scratch paths).
2. The verifier must not trust a key carried on the certificate (verified defect). A certificate signed with an attacker's own key, carrying that key in issuer_pubkey and an unregistered issuer_key_id, currently returns ok=True, integrity="intact" from /api/verify. The causes are the fallback in verify_certificate_against_registry (src/cert/verify.py) and the second fallback in verify() in src/api/main.py. An unknown key must give ok=False, never "intact". Offer an explicit pinned-public-key path so offline verification still works. Do NOT change the canonical bytes or the signature scheme. Certificates issued by this ledger (key_id in the registry) must still verify, the console Verify and Tamper test buttons must still show "Valid" and then "Altered", and verify_chain must behave as before. Add the forgery as a test. Reword the "unattributable" message: a forger who lacks the key also lands in that state, so it must not say "nothing was altered".
3. Factual strings. Each is verified or primary-sourced. Do not edit any registry dates.
   a. The PSL-25 Master Direction number is FIDD.CO.PSD.BC.13/04.09.001/2024-25. BC.12 is a different circular. Fix src/rules/kcc_psl.pl (lines ~51 and ~157), README.md:136 and docs/RULE_PROVENANCE.md:177. Update any test that pins the old string.
   b. "Banking Ombudsman under RB-IOS" is outdated. The Reserve Bank - Integrated Ombudsman Scheme, 2026 replaced the 2021 scheme on 1 July 2026. Use "RBI Ombudsman under the Reserve Bank - Integrated Ombudsman Scheme, 2026 (cms.rbi.org.in)" in src/gate/gating.py (_OMBUDSMAN), tests/test_kisancert.py, docs/DEMO_SCRIPT.md, docs/DEMO_SPEECH.md, docs/EXPLAINED_FROM_SCRATCH.md, and anywhere else grep finds it. Never promise the Ombudsman will overturn a refusal.
   c. models/german_credit_benchmark.json says "1 = bad credit (default), as published". The published coding is 1 = good, 2 = bad, and the loader recodes it. Fix the string written by benchmark_german_credit() in src/model/train.py and the one in docs/build_walkthrough_notebook.py.
4. Overclaims to reword in README.md, docs/REVIEW2_SPEECH.md, docs/DEMO_SPEECH.md and docs/REVIEW2_GLOSSARY.md. Rebuild the deck, document and notebook only if time allows. Use the replacement wordings in section A of the report (A1-A14). The main ones:
   - the "mostly not the date" survey sentence
   - "like git / Certificate Transparency"
   - "non-repudiation"
   - "never worsens the applicant" (say instead: no code path turns an approval into a refusal)
   - "anyone can verify offline in any language"
   - "100/100 tamper detection"
   - German Credit "0.82, the only external evidence". Measured by the author's session: mean AUC 0.784 (SD 0.030) over 100 random 75/25 splits; the seed-42 split sits at the 95th percentile; bootstrap 95% CI [0.764, 0.875].
5. Tests that strengthen the claims. Add Hypothesis properties for the gate (an approval is never worsened; unlawful_denial implies bank_decision == deny; shifting the decision date inside one validity window never changes the outcome), the exhaustive plunit grid plus check/0, and boundary tests for the Prolog mutants that survived (credit-score 600, DTI 0.60, MISS Rs 3 lakh, registry window edges). Scripts are in research_notes/.../testing_scripts/.

ASK THE USER BEFORE DOING (design decisions, not mechanical fixes):
- The SHAP fallback names the feature `landholding_acres` while the rule base tests `landholding`, so model attribution can never trigger the tenant-farmer rule (measured 0 of 118 refusals). Mapping them would let an inferred ground block a refusal. Present the options; do not implement silently.
- Anchoring the ledger head externally (signed checkpoint plus RFC 3161), RFC 8785 canonical JSON, and replacing pyswip with janus-swi are future work, not for before the review.
- docs/FINAL_EVALUATION.md is an earlier evaluation of this repo produced by another AI session (dated 2026-10-13) and committed for context. Treat it as a second opinion, not verified fact. It independently found the same concurrency defect and scores the project 80/100.

LEAVE ALONE: registry dates, the signature scheme and canonical bytes, the hash chain, the 0.99 confidence floor and leave-one-group-out evaluation, the stand-in risk model (no retraining), and the Prolog rules themselves.

DONE WHEN: pytest is green; ./demo.sh check passes; and the demo beats in docs/DEMO_SCRIPT.md work (flagship tenant case -> mandatory_review KCC-MC/4; free-text case -> classified_from_text; "Before the KCC circular existed" flips deny -> mandatory_review between 2018-01-01 and 2026-09-01; Verify -> intact, Tamper -> altered). Then reset the ledger (rm data/ledger.db data/api_audit.db). Finish with a table: change | file | test that proves it | residual risk. Add the reworded sentences, ready for the user to paste into slides.
```
