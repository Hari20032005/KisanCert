# ########################### CHAPTER 3 ######################################
ch = CHAPTER(3, "Design Approach and Details")

H("3.1  Design Approach", before=0)
P("The system is organised in six layers. The statistical and symbolic "
  "components meet at exactly one place, a gate, and the direction of that "
  "meeting is constrained by construction. An application, the lender's "
  "decision, the ground recorded for a refusal and the date of the decision "
  "enter at the left; a lawful outcome, the provision that settles it, and a "
  "signed certificate leave at the right. Figure 3.1 shows the arrangement.")
FIG(ch, os.path.join(DIAG, "fig1_architecture.png"),
    "System Architecture of the Six Layers", width=6.0)
TABLE(ch, "Responsibilities of the Six Layers", [
 ["Layer", "Name", "Responsibility", "Realisation"],
 ["L1", "Ground resolution",
  "Determine the ground the refusal rests on: the lender's recorded "
  "adverse-action code where present, a classifier reading of free text where "
  "it is confident, model attribution only where no reason was recorded",
  "REASON_CODE_MAP; TF-IDF character n-gram classifier with abstention; "
  "XGBoost with SHAP attribution"],
 ["L2", "Symbolic engine and dated registry",
  "Derive entitlements and detect breaches from the instruments in force on "
  "the decision date",
  "SWI-Prolog through pyswip; instrument/7 registry with in_force/2 and "
  "active_clause/3"],
 ["L3", "One-directional gate",
  "Reconcile the lender's decision with the lawful outcome without ever "
  "worsening the applicant's position", "apply_gate; measured over the corpus"],
 ["L4", "Certificate ledger",
  "Issue a signed, hash-chained record of each assessment",
  "SHA-256 chain, Ed25519 signatures, dated key registry with rotation and "
  "revocation, append-only SQLite"],
 ["L5", "Verification",
  "Confirm a certificate and re-walk the ledger offline, reporting the first "
  "broken link", "Three-state verification: intact, altered, unattributable"],
 ["L6", "Interfaces",
  "Serve two different readers: a grievance-desk caseworker and the farmer",
  "FastAPI with key authentication, rate limiting and an audit log; a dense "
  "console and a mobile-first certificate page in five languages"],
], [0.55, 1.3, 2.25, 2.1])
P("The defining property of the design is that the gate is one-directional. It "
  "may convert a refusal into a mandatory human review where the ground relied "
  "upon is impermissible under a provision in force; it has no path by which "
  "an approval can become a refusal. This is a structural guarantee rather "
  "than a tuning choice, and Section 3.4 explains why the alternative was "
  "rejected.", indent=True)

H("3.2  Materials and Methods")
H("3.2.1  Rule acquisition", before=10, after=4)
P("Each instrument was downloaded from the Reserve Bank of India's website, "
  "converted to text, and the governing sentence located and quoted. The "
  "encoded predicate was then compared word by word against that sentence. "
  "Twenty-five encoded items were checked in this way. Twenty-three matched "
  "the published text exactly; two did not, and both discrepancies turned out "
  "to be genuine defects in the implementation rather than in the circular. "
  "The procedure and its outcome are recorded so that a reader can repeat the "
  "comparison.", indent=True)
H("3.2.2  The dated instrument registry", before=10, after=4)
P("Every instrument is stored as a fact carrying its citation, issue date, the "
  "window during which it was in force, its legal weight and the status of its "
  "source. Entitlement rules never reference a circular directly. They "
  "reference a clause family, and the registry resolves which instrument "
  "governed on the decision date. Adding a later circular is therefore a "
  "registry entry rather than a code change, and because the registry is "
  "declared dynamic it can be extended at run time without altering the "
  "payload hash of any assessment already issued. Figure 3.2 shows one "
  "application judged under two different sets of instruments.", indent=True)
FIG(ch, os.path.join(DIAG, "fig6_temporal.png"),
    "The Same Application Judged Under the Instruments in Force on Two "
    "Different Dates", width=5.9)
H("3.2.3  Construction of the evaluation population", before=10, after=4)
P("The population is not invented. State weights, size-class distribution, "
  "indebtedness, institutional access share, monthly income and farmer "
  "category shares are all sampled from published marginals of the NSS 77th "
  "round, and the small-and-marginal share is cross-checked against the "
  "Agriculture Census. Only the lender's decision layer is modelled, because "
  "no public dataset records an individual Indian farm-credit refusal together "
  "with its reason. That layer has exactly one free parameter, a latent "
  "credit-score mean per size class, and it is fitted by bisection so that the "
  "corpus reproduces the measured institutional-access share rather than being "
  "chosen by hand.", indent=True)
H("3.2.4  Evaluation design", before=10, after=4)
P("Six independent tracks were built and deliberately weighted so that the "
  "strongest evidence is the kind that can genuinely fail. Table 3.2 sets out "
  "what each tests and why it can fail; the results are in Chapter 7.",
  indent=True)
TABLE(ch, "The Six Evaluation Tracks and Their Failure Modes", [
 ["Track", "What it tests", "Why it can fail"],
 ["A — Golden cases",
  "22 cases with expected outcomes written by hand from instrument text before "
  "the engine was run",
  "Independent of the implementation; a misreading of the circular surfaces "
  "here and nowhere else"],
 ["B — Corpus consistency",
  "The Prolog engine against an independent Python mirror over 1,000 "
  "applications",
  "Two implementations of one reading; it caught a real defect, but agreement "
  "is not evidence the reading is right"],
 ["C — Certificate integrity",
  "100 mutations across six payload and envelope fields",
  "Any undetected alteration fails the track outright"],
 ["D — Temporal correctness",
  "The governing clause at every registry date boundary, and outcome by date",
  "An off-by-one at a validity boundary changes the governing provision"],
 ["E — Corpus calibration",
  "Corpus marginals against NSS 77 and the Agriculture Census",
  "An external check; the published figure is not under the project's control"],
 ["F — Reproducibility",
  "An assessment re-run after the registry is extended with later law",
  "Any drift in the payload breaks byte-identity"],
], [1.25, 2.3, 2.65])

H("3.3  Codes and Standards")
P("The work follows published standards in four areas, listed in Table 3.3. "
  "Three are regulatory instruments that the system encodes; the remainder are "
  "technical standards it implements.")
TABLE(ch, "Codes and Standards Applied", [
 ["Area", "Standard or instrument", "Application in this work"],
 ["Scheme eligibility",
  "RBI Master Circular — Kisan Credit Card Scheme, RBI/2018-19/10, "
  "FIDD.CO.FSD.BC.No.6/05.05.010/2018-19",
  "Paragraph 4 eligibility, including tenant farmers, oral lessees and share "
  "croppers"],
 ["Priority sector",
  "RBI Master Directions — Priority Sector Lending (Targets and "
  "Classification), FIDD.CO.Plan.BC.5/04.09.01/2020-21 and the 2025 revision",
  "Farm credit classification, paragraph 9.4 small and marginal definitions"],
 ["Collateral",
  "RBI/2018-19/118 and RBI/2024-2025/96, Collateral free agricultural loans",
  "The ceiling in force on the decision date: Rs 1,60,000 then Rs 2,00,000"],
 ["Interest subvention",
  "Modified Interest Subvention Scheme notifications for FY 2024-25 and "
  "FY 2025-26",
  "Concessional rate and the allied-activity sub-limit"],
 ["Digital signature", "RFC 8032, Ed25519",
  "Signing of every certificate payload; 32-byte public key for offline "
  "verification"],
 ["Hashing", "FIPS 180-4, SHA-256",
  "The chain linking each record to its predecessor"],
 ["Dates", "ISO 8601 calendar dates",
  "Decision dates and validity windows; non-conforming input is rejected "
  "rather than coerced"],
 ["Interface", "OpenAPI 3.1 through FastAPI",
  "The nine endpoints exposed to a caseworker and to a verifier"],
], [1.1, 2.3, 2.8])

H("3.4  Constraints, Alternatives and Tradeoffs")
H("3.4.1  The absence of real decision records", before=10, after=4)
P("The binding constraint on this work is that no public dataset records an "
  "individual Indian farm-credit refusal together with the reason given. Three "
  "alternatives were considered. Using a foreign dataset was rejected because "
  "the regulatory vocabulary does not transfer. Inventing a population "
  "outright was rejected because the reviewer's first and correct question "
  "would be where the distribution came from. The approach taken was to build "
  "the population from published Indian marginals and model only the decision "
  "layer, fitting its single free parameter to a measured quantity. The cost "
  "of this choice is that no result in Chapter 7 is validation against real "
  "lender behaviour, and the report states that wherever a figure might be "
  "read otherwise.", indent=True)
H("3.4.2  Rule base against classifier for the legal layer", before=10, after=4)
P("A supervised classifier trained on decisions labelled lawful or unlawful "
  "was considered and rejected. It would require exactly the labelled data "
  "that does not exist, it would produce a probability where a citation is "
  "needed, and it would have no representation of the date on which a rule "
  "changed. A rule base has none of those weaknesses and one real one: it is "
  "only as good as the reading of the circular behind it. That weakness was "
  "addressed by the word-by-word provenance check described in Section 3.2.1, "
  "which found two defects.", indent=True)
H("3.4.3  The direction of the gate", before=10, after=4)
P("The obvious reconciliation of a model with a rule base lets either override "
  "the other according to confidence. That design was rejected outright. A "
  "compliance auditor that can convert an approval into a refusal is unsafe at "
  "any accuracy, because the harm it can cause is unbounded and falls on the "
  "person it exists to protect. The gate was therefore constructed so that no "
  "control path leads from approve to deny, and the property is measured over "
  "the whole corpus rather than asserted. Figure 3.3 shows the control flow.",
  indent=True)
FIG(ch, os.path.join(DIAG, "fig2_gate.png"),
    "Control Flow of the One-Directional Gate", width=5.2)
H("3.4.4  Free text against an exact code vocabulary", before=10, after=4)
P("A lender writes free text, not a controlled code. A classifier that reads a "
  "ground from that text extends the system's reach, but a confident wrong "
  "reading is worse than silence: it would fabricate a protection analysis on "
  "a ground the law does not cover. The tradeoff was resolved by an abstention "
  "threshold derived from held-out data rather than chosen, and by ranking a "
  "recorded code above any classifier reading. Section 7.2 reports what that "
  "safety costs in coverage, and the answer is a great deal.", indent=True)

# ########################### CHAPTER 4 ######################################
ch = CHAPTER(4, "Schedule, Tasks and Milestones")

H("4.1  Work Breakdown", before=0)
P("The work was carried out in nine phases between July and October 2026. "
  "Table 4.1 records each phase, the work it contained and the evidence it "
  "produced. The phases are not of equal length; the hardening phase in "
  "particular consumed more time than planned, for reasons set out in "
  "Section 7.3.")
TABLE(ch, "Work Breakdown by Phase", [
 ["Phase", "Period", "Work", "Deliverable and evidence"],
 ["P1 Proposal and scoping", "Jul – Aug 2026",
  "Problem framing, literature survey, fifteen requirements, architecture",
  "Review-1 document and presentation"],
 ["P2 Symbolic core", "Aug 2026",
  "Prolog rule base, five instruments, entitlement derivation, pyswip bridge",
  "kcc_psl.pl; 28 tests"],
 ["P3 Gate and certificates", "Aug – Sep 2026",
  "One-directional gate, SHA-256 chain, Ed25519 signing, verification",
  "gating.py, certificate.py, verify.py; 63 tests"],
 ["P4 Dated registry", "Sep 2026",
  "instrument/7 registry, in_force/2, supersession for all seven rule families",
  "14 instruments; 66 temporal assertions"],
 ["P5 Real data", "Sep 2026",
  "NSS 77 and Agriculture Census ingestion with checksum pinning; corpus "
  "calibration; German Credit benchmark",
  "Nine extracted tables; Part E within 0.94 points"],
 ["P6 Hardening", "Sep 2026",
  "Adversarial pass over the inputs; key rotation and revocation; API "
  "authentication, rate limiting and audit log",
  "Defects 11 to 19 fixed"],
 ["P7 Interfaces", "Sep – Oct 2026",
  "Caseworker console; mobile-first farmer certificate in five languages; QR "
  "verification", "index.html, farmer.html"],
 ["P8 Lender adapter", "Oct 2026",
  "Free-text reason classifier with abstention; harvest of 35 verbatim real "
  "refusal phrasings", "reason_classifier.py; a reported negative result"],
 ["P9 Pre-review audit", "Oct 2026",
  "Concurrency, verifier trust, property and boundary testing",
  "Five further defects fixed; suite grown to 587 cases"],
], [1.35, 0.95, 2.0, 1.85])

H("4.2  Milestones and Evidence")
P("Four milestones were set against the academic review points. Each was "
  "assessed against evidence that could be produced on demand rather than "
  "against a subjective judgement of progress.")
TABLE(ch, "Milestones and the Evidence Produced", [
 ["Milestone", "Date", "Criterion", "Evidence at the milestone"],
 ["M1 Review 1", "Aug 2026", "Problem framed, architecture proposed, fifteen "
  "requirements stated", "28 tests; 12 golden cases; 5 instruments"],
 ["M2 Review 2", "Sep 2026", "All six layers implemented and under test",
  "63 tests; 22 golden cases; 10 instruments; 5 of 7 families chained"],
 ["M3 Final build", "Oct 2026", "Temporal correctness, real data, hardening "
  "complete", "14 instruments; 7 of 7 families; six evaluation tracks"],
 ["M4 Audit", "Oct 2026", "Independent pass over concurrency, trust and "
  "properties", "587 test cases; 24 defects documented with regression tests"],
], [1.3, 0.85, 2.0, 2.0])

H("4.3  Risk Register")
P("Five risks were identified at the proposal stage. Table 4.3 records each "
  "with the mitigation applied and the outcome. Two materialised.")
TABLE(ch, "Risk Register and Outcomes", [
 ["Risk", "Mitigation planned", "Outcome"],
 ["No public dataset of real refusals exists",
  "Build the population from published marginals; model only the decision "
  "layer and fit its one parameter to a measured quantity",
  "Materialised as expected. Declared out of scope; reported as a limitation "
  "rather than concealed"],
 ["A misreading of a circular propagates silently into every result",
  "Word-by-word comparison of each encoded provision against the downloaded "
  "text", "Materialised. Two defects found, 18 and 19, both fixed"],
 ["The rule base becomes stale as circulars are amended",
  "A dated registry so that adding law is a data change, not a code change",
  "Did not materialise; four instruments were added during the work with no "
  "change to derivation code"],
 ["Prolog integration proves unstable under load",
  "Confine engine access behind one interface",
  "Materialised during the audit phase as defect A; one re-entrant lock fixed "
  "it and a concurrency test now pins it"],
 ["The project is judged on breadth rather than evidence",
  "Six independent evaluation tracks weighted by what can genuinely fail",
  "Did not materialise"],
], [1.55, 2.3, 2.3])
