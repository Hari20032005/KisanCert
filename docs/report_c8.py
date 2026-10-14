# ########################### CHAPTER 8 ######################################
ch = CHAPTER(8, "Summary")

P("KisanCert audits an individual agricultural-credit decision against the "
  "Reserve Bank of India instruments in force on the day that decision was "
  "taken, and issues a signed, hash-chained certificate naming the controlling "
  "provision that a third party can verify holding neither the lender's model "
  "nor its data. All eight functional and all seven non-functional "
  "requirements declared at the proposal stage are implemented and evidenced.")
TABLE(ch, "Evidence Accumulated Across the Three Review Points", [
 ["Evidence", "Review 1", "Review 2", "Final"],
 ["Automated test cases", "28", "63", "718"],
 ["Independent golden cases", "12", "22", "22"],
 ["Instruments encoded", "5", "10", "14"],
 ["Rule families with a supersession chain", "0", "5 of 7", "7 of 7"],
 ["Temporal assertions", "0", "8", "66"],
 ["Defects found and fixed", "—", "10", "25"],
 ["Evaluation tracks", "2", "4", "6"],
 ["Lines of application and test code", "—", "—", "11,460"],
], [2.6, 0.95, 0.95, 1.05])
P("The contribution is the symbolic layer rather than the statistical one. "
  "Three properties distinguish it from the reviewed literature: a judgement "
  "bound to a named provision as that provision stood on the decision date; a "
  "reconciliation with no code path from an approval to a refusal; and a "
  "record that a party holding the issuer's public key can "
  "verify without the bank's model or data. No reviewed work produces all "
  "three for an individual credit decision.",
  indent=True)
P("The honesty of the evaluation is itself a finding. Twenty-five defects are "
  "documented with what was wrong, what the instrument text actually says and "
  "the regression test that now pins the fix. One of them, defect 16, defeated "
  "the system's own purpose while producing no error at all. Another, defect "
  "E, was invisible to every evaluation figure and was found by reading rather "
  "than by testing. The machine-learning extension added in the final phase "
  "produced a negative result, reported as such: the classifier ranks "
  "correctly on real text and is nearly silent at the only threshold that is "
  "safe.", indent=True)
P("Three steps follow from this work. First, a second reader should write "
  "expected outcomes for a sample of golden cases directly from circular text, "
  "so that the reading of the law is not one person's work; this is the "
  "largest remaining credibility gap and it costs an afternoon. Second, the "
  "four non-English renderings should be verified by native speakers so that "
  "the unverified-translation notice can be withdrawn honestly. Third, a "
  "lender adapter mapping one bank's adverse-action code set onto the ground "
  "vocabulary, together with anonymised live decision records, would carry the "
  "system from Technology Readiness Level 4 to Level 5. The first two are "
  "within reach of the project. The third is a question of institutional "
  "access rather than of engineering.", indent=True)
