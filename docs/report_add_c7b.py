
H("7.13  Performance and Scalability")
P("A single audit completes in 5.6 milliseconds at the median and 6.0 "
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
  "base is 648 lines of Prolog, and the ledger is a SQLite file that grows by "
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

