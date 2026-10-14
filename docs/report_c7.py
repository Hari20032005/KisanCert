# ########################### CHAPTER 7 ######################################
ch = CHAPTER(7, "Result and Discussion")

P("Every figure in this chapter was produced by executing the system. The "
  "evaluation is organised so that the strongest evidence is the kind that can "
  "genuinely fail, and the weaker evidence is reported as weak. Section 7.4 "
  "states plainly which results are consistency checks rather than validation.")

H("7.1  Evaluation Design")
P("Six independent tracks were run, together with the automated test suite and "
  "a set of reconstructed real-world cases. The tracks differ in what they can "
  "detect. Track A can detect a misreading of a circular. Track B can detect "
  "an implementation disagreement but not a shared misreading. Track C can "
  "detect an integrity failure. Track D can detect a temporal error. Track E "
  "is an external check against a published figure the project does not "
  "control. Track F can detect drift in a stored payload.", indent=True)

H("7.2  Results by Track")
TABLE(ch, "Results of the Six Evaluation Tracks", [
 ["Track", "What it tests", "Result"],
 ["A. Independent golden cases",
  "22 cases with outcomes written by hand from instrument text before the "
  "engine was run", "22 of 22"],
 ["B. Corpus consistency, deployment path",
  "Prolog engine against an independent Python mirror, n = 1000",
  "100 per cent on all nine core measures"],
 ["B. Corpus consistency, fallback path",
  "The same, where the ground is inferred rather than recorded",
  "74.0 per cent ground match; 94.5 per cent clause binding"],
 ["C. Certificate integrity",
  "100 mutations across six payload and envelope fields, made without the key", "100 of 100 detected"],
 ["D. Temporal correctness",
  "Governing clause at every registry boundary, and outcome by date",
  "53 of 53, and 13 of 13"],
 ["E. Corpus calibration",
  "Corpus marginals against NSS 77 and the Agriculture Census",
  "Largest deviation 0.94 points; small-and-marginal 87.95 per cent against a "
  "published 86.07 per cent"],
 ["F. Reproducibility",
  "Assessment re-run after the registry gains later law",
  "5 of 5, payload byte-identical"],
 ["Gate behaviour",
  "Whether protection fires when it should, and whether an approval is ever "
  "worsened", "56 of 56 protected; 665 of 665 approvals untouched"],
 ["Risk model benchmark",
  "The stand-in model on real repayment outcomes, UCI German Credit, n = 1000",
  "AUC 0.82 on one split, about 0.78 over 100 splits; 0.65 in-domain against "
  "a modelled label"],
 ["Latency", "Single audit, warm engine, 200 runs",
  "5.6 ms median, 6.0 ms at the 95th percentile"],
 ["Automated tests", "Unit, regression, property, concurrency and boundary",
  "717 passing, 718 collected, one opt-in"],
], [1.6, 2.45, 2.1])
P("The test suite is distributed across fourteen files, shown in Table 7.2. The "
  "distribution is itself informative: a third of the cases (251 of 718) are "
  "boundary, property, exhaustive and hostile-input tests added during the "
  "audit phase, which is where the later defects were found.", indent=True)
TABLE(ch, "Distribution of the 718 Collected Test Cases", [
 ["Test module", "Cases", "What it covers"],
 ["test_kisancert.py", "281", "The core suite: derivation, gate, certificates, "
  "verification, API, data"],
 ["test_bad_input.py", "129", "Hostile and malformed input: control characters, "
  "unencodable text, absurd numbers, malformed bodies"],
 ["test_boundaries.py", "111", "Registry date boundaries and threshold edges"],
 ["test_reason_classifier.py", "77", "The free-text classifier, its abstention "
  "and its provenance tiers"],
 ["test_claims_wording.py", "58", "That documented claims match what the code "
  "actually does"],
 ["test_verifier_trust.py", "16", "That verification never trusts a key the "
  "certificate itself supplies"],
 ["test_legacy_encoding.py", "13", "Records signed before an encoding change "
  "still verify"],
 ["test_factual_strings.py", "8", "Citations and figures in user-facing strings"],
 ["test_ground_vocabulary.py", "7", "That the model's feature names and the "
  "rule base's grounds agree"],
 ["test_properties.py", "7", "Invariants over generated inputs"],
 ["test_engine_concurrency.py", "4", "The Prolog engine under concurrent audits"],
 ["test_prolog_exhaustive.py", "4", "An exhaustive grid over the rule base"],
 ["test_farmer_page_needs_a_key.py", "2", "That the farmer's page cannot read its "
  "data when API keys are configured"],
 ["test_ledger_concurrency.py", "1", "Ledger sequence allocation under load"],
], [2.0, 0.7, 3.45])
H("7.2.1  The free-text classifier and the cost of safety", before=12, after=4)
P("A classifier reads a ground from a lender's free text where no recognised "
  "code was given. It demonstrably works: a refusal worded “Applicant "
  "could not furnish land ownership documents” now triggers the tenant "
  "farmer rule, where before it passed through untested. The honest result, "
  "however, is a negative one.", indent=True)
P("Thirty-five real refusal phrasings were harvested from State Level Bankers' "
  "Committee agendas, Reserve Bank working-group and Ombudsman reports and two "
  "named outlets, each fetched and machine-checked to appear verbatim in the "
  "saved page. On those rows the classifier ranks the correct ground first in "
  "31 of 35 cases, 88.6 per cent with a 95 per cent Wilson interval of 0.74 to "
  "0.955, and makes no unsafe decision. But their inclusion forced the safe "
  "confidence floor from 0.93 to 0.99, because no lower threshold is clean on "
  "every held-out view once real text is present. At 0.99 the classifier acts "
  "on only 1 of 17 actionable real phrasings. Figure 7.1 shows the trade-off "
  "across the whole range of thresholds.", indent=True)
FIG(ch, os.path.join(CHART, "fig_floor_tradeoff.png"),
    "Coverage and Unsafe Decisions as a Function of the Confidence Floor",
    width=5.8)
P("The upper panel shows the share of phrases the classifier is willing to act "
  "on; the lower shows the number of unsafe decisions under leave-one-group-out "
  "validation. The adopted floor of 0.99 is the first threshold at which "
  "unsafe decisions reach zero, and the coverage it leaves is 21 per cent. The "
  "floor was not lowered to improve that figure. A classifier that confidently "
  "attributes a ground the law does not cover would fabricate a protection "
  "analysis, which is worse than silence.", indent=True)

H("7.3  Defects Found and Fixed")
P("Twenty-five defects were found and fixed during the work, each with a "
  "regression test that now pins the behaviour. Nineteen were found before the "
  "final review and six during an independent audit pass. Four of the "
  "nineteen shared a single shape: a silent fallback where there should have "
  "been a refusal.", indent=True)
H("7.3.1  Defect 16, the date format that selected the wrong law",
  before=10, after=4)
P("The most instructive of the twenty-five defeated the purpose of the system "
  "without producing an error. Dates are compared as text, which is correct "
  "for ISO format. A decision date written 01/09/2026, the ordinary Indian "
  "format, sorted before every instrument in the registry. No law was in "
  "force, no protection applied, and a tenant farmer refused for having no "
  "land title was left refused. A value of garbage sorted after everything and "
  "was judged under the 2027 Directions. Neither raised an error.", indent=True)
P("The fix raises an exception at the single boundary every derivation passes "
  "through and at the two registry lookups the API exposes, returning HTTP 422 "
  "rather than a wrong answer. Twenty-six tests cover the behaviour. The "
  "defect is worth recording in full because it is the clearest illustration "
  "of why a compliance system must refuse rather than guess.", indent=True)
H("7.3.2  The six defects found in the audit pass", before=10, after=4)
TABLE(ch, "Defects Found During the Independent Audit Pass", [
 ["No.", "Defect", "Fix and regression test"],
 ["A", "The Prolog engine is one shared object and every audit asserts facts "
  "under the same name. Under concurrent requests two threads produced "
  "NestedQueryError on 299 of 300 audits, and four or more never returned",
  "One re-entrant lock around every engine call; test_engine_concurrency.py"],
 ["B", "The verifier fell back on the issuer public key printed on the "
  "certificate, so a certificate signed with an outsider's own key returned "
  "intact",
  "The key comes only from the registry or one the reader pins; unknown yields "
  "unattributable; test_verifier_trust.py"],
 ["C", "Concurrent audits collided on the ledger sequence number; 2 of 30 live "
  "audits returned HTTP 500",
  "One lock around read, sign and insert; test_ledger_concurrency.py"],
 ["D", "Python 3.11 and later accept 20260901 and 2026-W36-2 as dates, so the "
  "lexical comparison against the registry was unprotected",
  "Exactly YYYY-MM-DD with ASCII digits; test_kisancert.py"],
 ["E", "The fallback ground comes from the model's largest feature, named "
  "landholding_acres, while the rule base tests landholding. A tenant farmer "
  "refused with no reason recorded reached the rules with a ground none of "
  "them tests, and the refusal stood",
  "A feature-to-ground map aligns the two vocabularies. Of 118 refusals "
  "recorded as landholding the fallback named it for none before and for eight "
  "now; test_ground_vocabulary.py"],
 ["F", "One hostile request could freeze or kill the whole service. A NUL byte "
  "in a text field left a Prolog query unterminated, and after any Prolog "
  "error the embedded interpreter enters its debugger on the next call, which "
  "waits for the keyboard while holding the engine lock, or ends the process "
  "when no terminal is attached. Malformed bodies and absurd numbers returned "
  "HTTP 500",
  "The debugger is disabled at start-up; control characters are escaped; facts "
  "are retracted in a finally block; text and numbers are bounded and a "
  "malformed body returns 422 without echoing its input. 87 hostile requests "
  "now give no server error; test_bad_input.py"],
], [0.4, 3.0, 2.75])
P("Defect E deserves particular comment because it was invisible to every "
  "evaluation figure. Each track continued to report the same numbers before "
  "and after the fix, because the deployment path uses the recorded code and "
  "never reached the broken fallback. It was found by reading the two "
  "vocabularies side by side rather than by any test that was expected to "
  "fail. That is an argument for inspection alongside testing, not a "
  "substitute for either.", indent=True)
P("Defect F was found by a method none of the others used: sending the live "
  "service a NUL byte in a text field and watching what happened next. The "
  "request itself failed harmlessly. The damage was the call after it, because "
  "once any Prolog error has occurred the embedded interpreter enters its "
  "interactive debugger and reads the keyboard. Under a terminal the server "
  "waited for input for ever while holding the engine lock, so every other "
  "caller queued behind it; with no terminal the process exited. Three "
  "defences are pinned by tests that fail if any is removed: the debugger is "
  "switched off, control characters are escaped rather than sent raw, and a "
  "request that fails part-way retracts its facts. At the interface, text and "
  "numeric fields are bounded. Eighty-seven hostile requests then produced no "
  "server error on two software stacks.", indent=True)

H("7.4  Discussion")
H("7.4.1  What the 100 per cent figures mean", before=10, after=4)
P("Three of the headline results are 100 per cent and they must not be read as "
  "equal in weight. The agreement figures in track B are two implementations "
  "of one reading of the circulars agreeing with each other. That is a "
  "consistency check, not external validation. It earns its place because it "
  "caught a real defect, but a shared misreading would pass it silently. The "
  "22 golden cases in track A are where the engine can actually be shown "
  "wrong, because their expected outcomes were written by hand from the "
  "instrument text before the engine was run.", indent=True)
H("7.4.2  What the model figures mean", before=10, after=4)
P("Two AUC figures are reported and only one says anything about the world. "
  "The German Credit figure of about 0.78 across a hundred splits is measured "
  "on 1,000 real credit files with observed repayment outcomes. The in-domain "
  "figure of 0.65 is measured against a label this project generated, and "
  "therefore reports only that the model learned the generator. The risk model "
  "is deliberately ordinary in either case: it stands in for the lender's "
  "engine and the contribution of this work lies elsewhere.", indent=True)
H("7.4.3  The dataset question", before=10, after=4)
P("The population is real and the decision layer is modelled. Every "
  "characteristic of a farmer in the corpus traces to a named table in a named "
  "government report, and track E reports how closely the corpus reproduces "
  "those marginals: within 0.94 percentage points on institutional access, and "
  "an independent check against the Agriculture Census that the corpus did not "
  "see. The lender's decision is modelled because no public dataset records an "
  "individual Indian refusal with its reason, and its single free parameter is "
  "fitted to a measured quantity rather than chosen.", indent=True)

H("7.5  Limitations")
P("Eight limitations are recorded here rather than left for a reader to find.",
  indent=True)
BULLETS([
 [("The reason-code attack. ", True), ("The auditor tests the ground the "
  "lender records, not the ground on which it acted. A lender determined to "
  "refuse unlawfully can record a permitted reason. A partial mitigation "
  "reports whether the recorded ground is borne out by the applicant's own "
  "file, and the certificate says so when it is not, but this is a mitigation "
  "and is described as one.", False)],
 [("One ground is accepted but untested. ", True), ("kcc_registered is in the "
  "ground vocabulary but no violation rule tests it, so a priority-sector "
  "entitled farmer refused purely for not holding a card is left refused. No "
  "rule was invented because no instrument text in hand settles the question; "
  "the behaviour is pinned by a test instead.", False)],
 [("Two reconstructed cases are not caught. ", True), ("Of eight fact patterns "
  "reconstructed from reported incidents, six are addressed. Tamil Nadu has no "
  "standing direction equivalent to Karnataka's, so none was invented, and a "
  "cooperative society's demand for a no-objection certificate is not a reason "
  "at all, so a reason-based auditor cannot see it. The second is a limit of "
  "the approach rather than a missing rule.", False)],
 [("No validation against live lender records. ", True), ("The central claim, "
  "that the system correctly identifies unlawful refusals, has not been "
  "checked by anyone other than its author against real decisions. This is the "
  "defined step from Technology Readiness Level 4 to Level 5 and it requires "
  "an institutional arrangement rather than further code.", False)],
 [("Tamper-evident, not tamper-proof. ", True), ("The certificate is "
  "tamper-evident against parties who cannot re-sign the chain: a hash an "
  "editor recomputes carries no valid signature unless they hold the issuing "
  "key. The ledger is hash-chained, signed and append-only by convention, in "
  "the spirit of git and of the signed-checkpoint idea behind Certificate "
  "Transparency, but it has no Merkle inclusion proofs, independent monitors "
  "or witnesses. Truncating it, or re-issuing a record under the same sequence "
  "number, is detectable only through copies held elsewhere or a head hash "
  "published outside the lender's control, and neither exists yet. If the "
  "lender runs the instance, the lender is the adversary this does not defend "
  "against.", False)],
 [("Verification today means Python. ", True), ("A reader needs the "
  "certificate, a public key they trust and the Python verifier. Checking in "
  "another language would need a standard canonical JSON (RFC 8785), which is "
  "planned and would change the signed bytes. The signature is cryptographic, "
  "not a statutory electronic signature; no claim of non-repudiation is made, "
  "and none of this has been reviewed by counsel.", False)],
 [("The farmer's page cannot read its data when API keys are configured. ",
   True), ("The page is public but the endpoints it calls are keyed. Making "
  "them public would let anyone read every certificate by counting, so the "
  "intended fix is an unguessable per-certificate link. It is not built, and "
  "two tests pin today's behaviour.", False)],
 [("The registry has a start date and one approximate date. ", True),
  ("The first Kisan Credit Card instrument encoded is the Master Circular of "
  "July 2018. The scheme dates from 1998 and a Master Circular of July 2017 "
  "carries the same eligibility paragraph, but it is not encoded, so for a "
  "decision dated earlier the registry holds no eligibility rule and finds no "
  "breach. That is a statement about the registry, not about the law of the "
  "day. Separately, the Karnataka advisory is carried from 1 January 2020, but "
  "the earliest report of the letter is dated 26 December 2020, so that start "
  "is probably about a year early. Every certificate that cites it marks the "
  "date as approximate. Correcting it moves the corpus labels and several "
  "headline evaluation figures by a few cases, so it was left for after the "
  "review.", False)],
])

