
H("7.13  Performance and Scalability")
P("A single audit completes in 5.6 milliseconds at the median and 6.5 "
  "milliseconds at the ninety-fifth percentile, measured over two hundred runs "
  "against a warm engine. Table 7.9 decomposes that figure, because the "
  "distribution across the layers determines what would need attention if the "
  "system were deployed.", indent=True)
TABLE(ch, "Where the Time Goes in a Single Audit", [
 ["Stage", "Share of the audit", "Comment"],
 ["Risk model inference", "Small",
  "A tree ensemble over twelve features; negligible beside the engine call"],
 ["Prolog derivation", "The majority",
  "Facts asserted, entitlements derived, violations collected, facts retracted"],
 ["Gate reconciliation", "Negligible", "A branch over three cases"],
 ["Certificate signing", "Small",
  "One SHA-256 digest and one Ed25519 signature"],
 ["Ledger insert", "Small", "A single row appended under a lock"],
], [1.6, 1.5, 2.5])
P("Two observations follow. The first is that interactive use is comfortable: "
  "a caseworker assessing a case waits for no perceptible time. The second is "
  "that the engine serialises. The re-entrant lock introduced to fix defect A "
  "means concurrent audits queue at the Prolog layer, so throughput does not "
  "scale with cores on a single process. For the use this system is designed "
  "for, a grievance desk assessing cases one at a time, that is immaterial. "
  "For batch audit of a lender's whole book it would not be, and the remedy is "
  "a pool of engine processes rather than a shared one. That change was not "
  "made, because it would have been optimisation for a workload the project "
  "does not have and cannot test.", indent=True)
P("Memory is similarly undemanding. The registry is fourteen facts, the rule "
  "base is 621 lines of Prolog, and the ledger is a SQLite file that grows by "
  "roughly one kilobyte per assessment. Nothing in the design requires "
  "specialised hardware, which was a stated non-functional requirement and is "
  "the reason the system can be demonstrated on a laptop.", indent=True)

H("7.14  What Would Change the Verdict")
P("It is worth stating plainly what evidence would strengthen or weaken the "
  "conclusions of this chapter, because a reader should know what the author "
  "would accept as a refutation.", indent=True)
P("Three findings would weaken them materially. If an independent reader, "
  "working from the circular text, produced expected outcomes for a sample of "
  "cases that disagreed with the engine, that would indicate a misreading the "
  "golden cases cannot catch because they share an author with the rules. If a "
  "lender's real adverse-action codes turned out to map poorly onto the ground "
  "vocabulary, the deployment path would be narrower than the 100 per cent "
  "figures suggest. And if the instrument windows encoded in the registry were "
  "themselves wrong, every temporal result would be correct machinery applied "
  "to incorrect data, which no track in the harness could detect.", indent=True)
P("Two findings would strengthen them. Validation against anonymised real "
  "decisions would convert the central claim from demonstrated-in-principle to "
  "demonstrated-in-fact. And a second encoding of the same provisions by a "
  "different author, agreeing with this one, would raise confidence in the "
  "reading in a way that no amount of internal testing can.", indent=True)

H("5.15  Failure Modes and Error Handling")
P("A compliance system fails in two ways and they are not equally bad. It can "
  "refuse to answer, which is inconvenient, or it can answer wrongly, which is "
  "dangerous. The design consistently prefers the first, and four places make "
  "that preference explicit.", indent=True)
TABLE(ch, "Failure Modes and the System's Response", [
 ["Situation", "Earlier behaviour", "Current behaviour"],
 ["A decision date that is not an ISO calendar date",
  "Compared lexically against the registry, silently selecting no law or the "
  "wrong law", "Rejected at the single boundary every derivation passes "
  "through; HTTP 422 at the interface"],
 ["No instrument in the registry governs the question on that date",
  "Fell through to whichever rule happened to match",
  "A registry clause states that nothing governed and no statutory basis is "
  "asserted"],
 ["A clause identifier with no recorded predicate detail",
  "Fell through to a credit-score predicate, so an unrelated provision "
  "appeared on the certificate",
  "Reports that no predicate detail is recorded for that provision"],
 ["Something that is not a certificate submitted for verification",
  "Raised an unhandled error and returned a server fault",
  "A clear rejection naming the missing fields"],
 ["A signing key the verifier does not hold",
  "Fell back on the key printed on the certificate, so an outsider's record "
  "verified as intact",
  "Returns unattributable, which is reported differently from altered"],
], [1.6, 1.95, 2.05])
P("Each row of that table was a defect before it was a design decision. The "
  "pattern is consistent enough to be worth naming: four of the twenty-four "
  "defects were a silent fallback where a refusal was required. A fallback is "
  "attractive to write because it keeps the system responding; it is dangerous "
  "precisely because it keeps the system responding with an answer nobody "
  "asked it to guess.", indent=True)
