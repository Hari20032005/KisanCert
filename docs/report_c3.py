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
  "Reconcile the lender's decision with the lawful outcome, with no code path "
  "from an approval to a refusal", "apply_gate; measured over the corpus"],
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
P("The rule that decides which instruments count is small enough to state "
  "exactly. For an instrument I with first date f_{I} and end date u_{I}, "
  "Eqn. 3.1 defines when I is in force on the decision date D. Dates are "
  "compared as ISO text, which is correct for that format and is why a "
  "malformed date is refused rather than compared (Section 7.3.1). An "
  "instrument that has not been superseded has no end date, and u_{I} is then "
  "open.", indent=True)
EQN(ch, "in_force", MR("in_force", plain=True), MPAREN(MR("I"), MR(", "), MR("D")),
    MR(" \u21D4 "), MSUB([MR("f")], [MR("I")]), MR(" \u2264 "), MR("D"), MR(" < "),
    MSUB([MR("u")], [MR("I")]))
P("Each clause family F collects the successive versions of one rule. Where "
  "more than one instrument of the family is in force on D, the one with the "
  "latest first date governs, as Eqn. 3.2 states, and C(D) is the clause that "
  "instrument carries in the family. Where none is in force, C(D) is "
  "undefined: the derivation then reports that no instrument governed, and "
  "does not reach for the nearest one.", indent=True)
EQN(ch, "argmax", MSUP([MR("I")], [MR("*")]), MR(" = "),
    MLIMLOW([MR("arg max", plain=True)],
            [MR("I"), MR(" \u2208 "), MR("F"), MR(" : "), MR("in_force", plain=True),
             MPAREN(MR("I"), MR(", "), MR("D"))]),
    MSUB([MR("f")], [MR("I")]))
P("Instruments also differ in authority. The rule base ranks a binding "
  "direction of the Reserve Bank above a state advisory, and an advisory above "
  "the lender's own credit policy (Eqn. 3.3). The weight w(I) of the "
  "controlling clause is carried onto the certificate, so that a reviewer can "
  "see when an outcome rests only on the weaker footing of an advisory.",
  indent=True)
EQN(ch, "weight", MR("w"), MPAREN(MR("binding", plain=True)), MR(" = 3 > "), MR("w"),
    MPAREN(MR("advisory", plain=True)), MR(" = 2 > "), MR("w"),
    MPAREN(MR("policy", plain=True)), MR(" = 1"))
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
  "technical standards it implements.", indent=True)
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
  "The ten endpoints exposed to a caseworker and to a verifier"],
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

