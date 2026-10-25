
H("4.6  Detailed Schedule")
P("Table 4.6 gives the week-by-week schedule actually followed. It is recorded "
  "as executed rather than as planned, and the differences are instructive. "
  "The hardening weeks ran over, and the classifier phase produced a result "
  "that changed what the report could claim.", indent=True)
TABLE(ch, "Week-by-Week Schedule as Executed", [
 ["Week", "Period", "Activity", "Output"],
 ["1\u20132", "Jul 2026", "Problem framing; reading the Master Circular and "
  "the Priority Sector Directions end to end", "Problem statement; a first "
  "list of provisions worth encoding"],
 ["3\u20134", "Jul 2026", "Literature survey across four strands",
  "Sixteen works reviewed; the gap in Section 2.6 identified"],
 ["5\u20136", "Aug 2026", "Requirements and architecture; Review 1",
  "Fifteen requirements; the six-layer design"],
 ["7\u20138", "Aug 2026", "Prolog rule base; five instruments; the pyswip "
  "bridge", "kcc_psl.pl; 28 tests; defects 1 to 10 found by re-reading"],
 ["9\u201310", "Aug 2026", "The gate; hash chaining; Ed25519 signing",
  "gating.py, certificate.py; the one-directional property measured"],
 ["11\u201312", "Sep 2026", "Verification; the whole-chain re-walk; Review 2",
  "verify.py; 63 tests; 22 golden cases"],
 ["13\u201314", "Sep 2026", "The dated registry; supersession for all seven "
  "families", "14 instruments; defects 11 to 13 found by boundary testing"],
 ["15\u201316", "Sep 2026", "NSS and Census ingestion; corpus calibration; the "
  "German Credit benchmark", "Nine extracted tables; Part E within 0.94 points"],
 ["17\u201318", "Sep 2026", "Adversarial pass; key rotation and revocation; "
  "API hardening", "Defects 14 to 17; API keys, rate limiting, audit log"],
 ["19\u201320", "Sep 2026", "Word-by-word provenance check against the "
  "downloaded circulars", "23 of 25 verbatim; defects 18 and 19"],
 ["21\u201322", "Oct 2026", "Caseworker console; farmer certificate in five "
  "languages", "Two interfaces; QR verification"],
 ["23", "Oct 2026", "Free-text classifier; harvest of real refusal phrasings",
  "35 verified rows; the floor rose to 0.99; a negative result"],
 ["24", "Oct 2026", "Independent audit: concurrency, trust, properties",
  "Defects A to F; the suite grown to 718 cases"],
 ["25", "Oct 2026", "Documentation and report", "This report"],
], [0.75, 0.8, 2.0, 2.05], size=9.5)

H("4.7  Deviations from the Plan")
P("Three deviations are worth recording, because each taught something about "
  "the problem itself rather than merely about scheduling.", indent=True)
BULLETS([
 [("The provenance check was not in the original plan. ", True), ("It was "
  "added in week 19 after defect 13 showed that an encoding could drift from "
  "its source without any test noticing. It cost two weeks and found two "
  "further defects, both of which changed an outcome for a real category of "
  "farmer.", False)],
 [("The audit phase was added entirely. ", True), ("Week 24 did not exist in "
  "the plan. It was added after reading the code with fresh attention raised "
  "doubts about thread safety that no existing test could settle. It found "
  "six defects, and two of them were live faults under concurrent use.",
  False)],
 [("The classifier phase produced a negative result. ", True), ("The plan "
  "anticipated a working lender adapter. What it produced was a classifier "
  "that reads correctly and acts almost never, because the only safe threshold "
  "leaves it silent. That is reported in Section 7.2.1 as the outcome, not "
  "reframed as a success.", False)],
])
