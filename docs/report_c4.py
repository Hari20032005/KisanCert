# ########################### CHAPTER 4 ######################################
ch = CHAPTER(4, "Schedule, Tasks and Milestones")

H("4.1  Work Breakdown", before=0)
P("The work was carried out in nine phases between July and October 2026. "
  "Table 4.1 records each phase, the work it contained and the evidence it "
  "produced. The phases are not of equal length. The hardening phase in "
  "particular took more time than planned, for reasons set out in Section 7.3.")
TABLE(ch, "Work Breakdown by Phase", [
 ["Phase", "Period", "Work", "Deliverable and evidence"],
 ["P1 Proposal and scoping", "Jul \u2013 Aug 2026",
  "Problem framing, literature survey, fifteen requirements, architecture",
  "Review-1 document and presentation"],
 ["P2 Symbolic core", "Aug 2026",
  "Prolog rule base, five instruments, entitlement derivation, pyswip bridge",
  "kcc_psl.pl; 28 tests"],
 ["P3 Gate and certificates", "Aug \u2013 Sep 2026",
  "One-directional gate, SHA-256 chain, Ed25519 signing, verification",
  "gating.py, certificate.py, verify.py; 63 tests"],
 ["P4 Dated registry", "Sep 2026",
  "instrument/7 registry, in_force/2, supersession for all seven rule families",
  "14 instruments; 66 temporal assertions"],
 ["P5 Real data", "Sep 2026",
  "NSS 77 and Agriculture Census ingestion with recorded source hashes; corpus "
  "calibration; German Credit benchmark",
  "Nine extracted tables; Part E within 0.94 points"],
 ["P6 Hardening", "Sep 2026",
  "Adversarial pass over the inputs; key rotation and revocation; API "
  "authentication, rate limiting and audit log",
  "Defects 11 to 19 fixed"],
 ["P7 Interfaces", "Sep \u2013 Oct 2026",
  "Caseworker console; mobile-first farmer certificate in five languages; QR "
  "verification", "index.html, farmer.html"],
 ["P8 Lender adapter", "Oct 2026",
  "Free-text reason classifier with abstention; harvest of 35 verbatim real "
  "refusal phrasings", "reason_classifier.py; a reported negative result"],
 ["P9 Pre-review audit", "Oct 2026",
  "Concurrency, verifier trust, property and boundary testing",
  "Six further defects fixed; suite grown to 718 cases"],
], [1.35, 0.95, 2.0, 1.85])

H("4.2  Milestones and Evidence")
P("Four milestones were set against the academic review points. Each was "
  "assessed against evidence that could be produced on demand, not against a "
  "subjective judgement of progress.", indent=True)
TABLE(ch, "Milestones and the Evidence Produced", [
 ["Milestone", "Date", "Criterion", "Evidence at the milestone"],
 ["M1 Review 1", "Aug 2026", "Problem framed, architecture proposed, fifteen "
  "requirements stated", "28 tests; 12 golden cases; 5 instruments"],
 ["M2 Review 2", "Sep 2026", "All six layers implemented and under test",
  "63 tests; 22 golden cases; 10 instruments; 5 of 7 families chained"],
 ["M3 Final build", "Oct 2026", "Temporal correctness, real data, hardening "
  "complete", "14 instruments; 7 of 7 families; six evaluation tracks"],
 ["M4 Audit", "Oct 2026", "Independent pass over concurrency, trust and "
  "properties", "718 test cases; 25 defects documented with regression tests"],
], [1.3, 0.85, 2.0, 2.0])

H("4.3  Risk Register")
P("Five risks were identified at the proposal stage. Table 4.3 records each "
  "with the mitigation applied and the outcome. Two of them materialised.",
  indent=True)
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
