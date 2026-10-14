
H("6.6  Reproducing the Evidence")
P("Every figure quoted in Chapter 7 can be reproduced from the repository. "
  "Table 6.1 maps each claim to the command that produces it, so that a "
  "reviewer need not take any number on trust.", indent=True)
TABLE(ch, "Commands That Reproduce Each Reported Result", [
 ["Claim", "Command"],
 ["717 tests pass, 718 collected, one opt-in skipped", "python3 -m pytest"],
 ["Six evaluation tracks", "python3 -m eval.evaluate"],
 ["Six of eight reconstructed incidents addressed",
  "python3 -m eval.real_cases"],
 ["Rule provenance, 23 of 25 verbatim", "See docs/RULE_PROVENANCE.md"],
 ["The registry as at any date",
  "curl \"localhost:8077/api/instruments?on_date=2024-06-01\""],
 ["Corpus calibration against the published marginals",
  "curl localhost:8077/api/calibration"],
 ["The data tables rebuilt from the published PDFs",
  "python3 -m src.data.extract_real"],
 ["Defect 16 reproduced live", "./demo.sh defect"],
], [2.5, 3.1])

H("6.7  What a Reviewer Should Check First")
P("Three checks establish most of what matters about this system, and they can "
  "be done in a few minutes.", indent=True)
NUMBERED([
 "Run the twenty-two golden cases. Their expected outcomes were written by "
 "hand from the circular text before the engine existed, so they are the only "
 "track that can show the reading of the law to be wrong.",
 "Audit the flagship case, then alter one field of the stored certificate and "
 "verify it again. The verifier should report altered rather than intact, and "
 "the chain should break from that record forward.",
 "Judge the same application on two dates either side of 1 January 2025. The "
 "collateral finding should change, and the certificate should name a "
 "different instrument in each case.",
])
