
H("8.1  Contributions")
P("Four contributions are claimed, in descending order of confidence.",
  indent=True)
NUMBERED([
 "A working system that binds an individual credit decision to a named "
 "provision as that provision stood on the decision date, and issues a record "
 "that a party holding the issuer's public key can verify without the "
 "lender's model or data. The conjunction of "
 "date-bound selection and cryptographic binding of the applied version is, "
 "on the evidence of the survey in Chapter 2, not present in the reviewed "
 "literature.",
 "A one-directional reconciliation of a statistical model with a rule base, in "
 "which the learned component may only widen what the rules can see. The "
 "property is structural rather than tuned, and is measured over the whole "
 "corpus rather than asserted.",
 "An evaluation design in which the strongest evidence is the kind that can "
 "genuinely fail, and in which the weaker evidence is labelled weak. The "
 "harness found a defect in its own labelling, which is the clearest argument "
 "for building it before trusting any result.",
 "A documented account of twenty-five defects, including one that defeated the "
 "system's purpose while producing no error, and one that was invisible to "
 "every evaluation figure and was found by reading rather than testing.",
])

H("8.2  Future Work")
P("Three lines of work follow, and they differ in what they require.",
  indent=True)
BULLETS([
 [("A second reader of the law. ", True), ("Expected outcomes for a sample of "
  "golden cases should be written independently, from the circular text, by "
  "someone who has not seen the rule base. This is the largest remaining "
  "credibility gap, it requires no new engineering, and it costs an afternoon "
  "of a competent reader's time.", False)],
 [("Verified translation. ", True), ("The four non-English renderings should "
  "be checked by native speakers so that the unverified-translation notice can "
  "be withdrawn honestly rather than simply removed.", False)],
 [("A lender adapter and field validation. ", True), ("Mapping one bank's "
  "adverse-action code set onto the ground vocabulary, together with "
  "anonymised live decision records, would carry the system from Technology "
  "Readiness Level 4 to Level 5. This is a question of institutional access "
  "rather than of engineering, and it is the only one of the three that the "
  "project cannot undertake on its own.", False)],
])
P("Two further directions are worth recording although they were not pursued. "
  "Extraction of candidate rules from circular text by natural-language "
  "processing would attack the single-reader limitation directly, but every "
  "extracted rule would still require human confirmation, so the saving is "
  "smaller than it first appears. Anomaly detection over a lender's stream of "
  "decisions would surface patterns an individual audit cannot see, but it "
  "requires the same decision records that are presently unavailable.",
  indent=True)
P("Two limitations in Section 7.5 are engineering rather than research, and "
  "are noted here so that they are not mistaken for finished work. The "
  "ledger's head hash is not yet published outside the lender's control, so "
  "truncation is detectable only through copies held elsewhere. And the "
  "farmer's page needs an unguessable per-certificate link before it can open "
  "a certificate on a service that requires keys. Neither changes a result "
  "reported here.", indent=True)

H("8.3  Concluding Remarks")
P("The rules already protect the farmers who are being refused. The Kisan "
  "Credit Card Master Circular names tenant farmers, oral lessees and share "
  "croppers at paragraph 4. The gap this project set out to close was never a "
  "gap in the law; it was that nobody checked whether an individual refusal "
  "obeyed it, and nobody could, because the check required knowing which "
  "version of which instrument governed on a particular day and then proving "
  "afterwards which one had been applied.", indent=True)
P("What has been built does that check and proves it. It is validated in a "
  "laboratory rather than in a branch, its central claim has not yet been "
  "tested by a second reader, and the machine-learning extension added in the "
  "final phase is safe and nearly silent. Those limitations are stated here "
  "and throughout, because a compliance system that overstates its own "
  "reliability would be a poor advertisement for the discipline it is meant to "
  "enforce.", indent=True)
