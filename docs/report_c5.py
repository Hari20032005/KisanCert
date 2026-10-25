# ########################### CHAPTER 5 ######################################
ch = CHAPTER(5, "System Implementation")

P("The system is implemented in 11,487 lines of Python and Prolog across "
  "application and test code. This chapter describes each of the six layers in "
  "turn, along with the parts of the implementation that carry the design's "
  "guarantees. Code listings are extracts rather than complete modules. "
  "Appendix A contains further samples.")

H("5.1  Layer 1 \u2014 Ground Resolution")
P("The ground is the fact on which the refusal rests. Resolution follows a "
  "strict order of preference, and the order is itself part of the claim. What "
  "the lender said is tested before anything the system infers.", indent=True)
NUMBERED([
 "A recorded adverse-action code the exact-string map recognises. This always "
 "wins.",
 "The lender's free text, read by a classifier, but only where the classifier "
 "clears its confidence floor. The result is marked inferred.",
 "Where the classifier abstains, the unrecognised code passes through "
 "unchanged, as it did before the classifier existed. Abstention never falls "
 "through to model attribution, because the lender did record a reason.",
 "Model attribution, used only where no reason was recorded at all, and marked "
 "inferred on the face of the certificate.",
])
CODE([
 "if deny_reason_code:",
 "    code = str(deny_reason_code).strip().lower()",
 "    if code in REASON_CODE_MAP or code in KNOWN_GROUNDS:",
 "        return REASON_CODE_MAP.get(code, code), 'recorded_reason_code', False",
 "    if classifier is not None:",
 "        verdict = classifier.classify(str(deny_reason_code))",
 "        if verdict.ground is not None:          # cleared the floor",
 "            return verdict.ground, 'classified_from_text', True",
 "    return code, 'recorded_reason_code', False  # abstained: unchanged",
 "if model_top_driver:",
 "    ground = MODEL_FEATURE_TO_GROUND.get(model_top_driver, model_top_driver)",
 "    return ground, 'model_attribution', True",
 "return None, 'none', False",
], caption="Ground Resolution with the Classifier Strictly Subordinate",
   chapter=ch)
P("The classifier's rule in step 2 is a single comparison. Let x be the "
  "lender's free text, P(c | x) the probability the classifier gives class c, "
  "ĉ the class it ranks first, and G the grounds the system may act on: "
  "landholding and credit_score. The ground g is taken from the text only when "
  "Eqn. 5.1 holds. The floor τ is 0.99, the lowest threshold at which no "
  "unsafe decision survives leave-one-group-out validation (Section 7.2.1). "
  "Otherwise the classifier abstains and the code passes through unchanged.",
  indent=True)
EQN(ch, "ground", MR("g"), MR(" = "), MHAT(MR("c")), MR("   if   ", plain=True),
    MHAT(MR("c")), MR(" \u2208 "), MR("G"), MR("   and   ", plain=True), MR("P"),
    MPAREN(MHAT(MR("c")), MR(" | "), MR("x")), MR(" \u2265 "), MR("\u03C4"))
P("Step 4 needs one translation. The risk model names its inputs by column and "
  "the rule base names grounds by fact, and the two differed for one input. "
  "The model's landholding_acres is the rule base's landholding. A small map, "
  "MODEL_FEATURE_TO_GROUND, aligns them, and every other column passes through "
  "unchanged. Without it a tenant farmer refused with no reason recorded "
  "reached the rules under a ground none of them tests, and the refusal stood "
  "(defect E, Section 7.3.2).", indent=True)
P("The statistical model behind step 4 is an XGBoost classifier (Chen and "
  "Guestrin, 2016) over twelve "
  "features, with SHAP attribution supplying the largest contributing factor. "
  "It stands in for the risk engine a lender already operates, and nothing is "
  "claimed for it. Its benchmark on real repayment outcomes is reported in "
  "Section 7.2.", indent=True)

H("5.2  Layer 2 \u2014 The Dated Instrument Registry")
P("Each instrument is a fact carrying seven fields: a tag, the full citation, "
  "the issue date, the date from which it was in force, the date until which "
  "it was in force, its legal weight and the status of its source. Fourteen "
  "instruments are encoded, spanning 2010 to 2027. All seven rule families "
  "have at least two versions, with a supersession chain between them.",
  indent=True)
CODE([
 "% An instrument carries its own validity window.",
 "instrument('COLL-19',",
 "   'Credit Flow to Agriculture - Collateral free agricultural loans,",
 "    RBI/2018-19/118, FIDD.CO.FSD.BC.No.13/05.05.010/2018-19',",
 "   '2019-02-07', '2019-02-07', '2025-01-01', binding, verified).",
 "",
 "instrument('COLL-24',",
 "   'Credit Flow to Agriculture - Collateral free agricultural loans,",
 "    RBI/2024-2025/96, FIDD.CO.FSD.BC.No.10/05.05.010/2024-25',",
 "   '2024-12-06', '2025-01-01', open, binding, verified).",
 "",
 "collateral_free_ceiling(D, 200000) :- in_force('COLL-24', D), !.",
 "collateral_free_ceiling(D, 160000) :- in_force('COLL-19', D), !.",
 "collateral_free_ceiling(D, 100000) :- in_force('COLL-10', D), !.",
], caption="The Instrument Registry and a Date-Resolved Ceiling", chapter=ch)
P("A derivation rule never names a circular. It names a clause family, and "
  "active_clause/3 resolves which instrument governed on the decision date. "
  "That single level of indirection is what makes the system temporally "
  "correct. It is also what allows a later circular to be added as a "
  "registry entry rather than as a code change. Because the registry is "
  "declared dynamic, it can be extended at run time without altering the "
  "payload hash of any certificate already issued. That is the property "
  "measured by evaluation track F.", indent=True)
CODE([
 "% Collateral demanded at or below the ceiling in force on the date.",
 "violation(F, Clause, 'Collateral demanded on an agricultural loan at or",
 "                      below the collateral-free ceiling') :-",
 "    collateral_demanded(F, 1),",
 "    decision_date(F, Date),",
 "    collateral_free_ceiling(Date, Ceil),",
 "    loan_amount(F, Amt), Amt =< Ceil,",
 "    active_clause(collateral_breach, Date, Clause).",
], caption="A Violation Rule Bound to a Clause Family, Not a Circular",
   chapter=ch)

H("5.3  Layer 3 \u2014 The One-Directional Gate")
P("The gate takes the lender's decision and the lawful outcome and returns the "
  "final outcome. Where the lender approved, the approval stands regardless of "
  "what the rule base concluded. Where the lender refused and the recorded "
  "ground is impermissible under a provision in force, the refusal becomes a "
  "mandatory human review. There is no branch that returns a refusal where the "
  "lender approved. The property is therefore structural rather than "
  "probabilistic.", indent=True)
CODE([
 "def apply_gate(bank_decision, lawful_decision, unlawful_denial, clause):",
 "    \"\"\"One-directional by construction: a refusal may be stopped,",
 "    an approval may never be turned into a refusal.\"\"\"",
 "    if bank_decision == 'approve':",
 "        return GateResult('approve', gated=False,        # untouchable",
 "                          rationale='Lender approved; the auditor does",
 "                                     not disturb an approval.')",
 "    if unlawful_denial:",
 "        return GateResult('mandatory_review', gated=True,",
 "                          rationale=f'Ground impermissible under {clause}.')",
 "    return GateResult('deny', gated=False,",
 "                      rationale='Refusal rests on a permitted ground.')",
], caption="The Gate: No Control Path Leads from Approve to Deny", chapter=ch)

H("5.4  Layer 4 \u2014 The Certificate Ledger")
P("Each assessment is serialised to a payload carrying the final decision, the "
  "controlling clause, its citation and date, the legal weight, the ground and "
  "its provenance, the breaches found, the date of law applied and the "
  "redressal channel. The payload is hashed together with the previous "
  "record's hash and signed with Ed25519. Records are appended to a ledger "
  "that is never rewritten. Figure 5.1 shows the structure, and what happens "
  "when a stored record is altered.", indent=True)
FIG(ch, os.path.join(DIAG, "fig3_certificate.png"),
    "Certificate Structure and the Hash Chain That Makes Alteration "
    "Detectable", width=5.5)
P("Let n be a record's position in the ledger, a_{n} its application "
  "identifier, t_{n} its issue time and π_{n} its payload. The record's hash "
  "h_{n} is the SHA-256 digest of the canonical JSON encoding of those fields "
  "together with the previous hash (Eqn. 5.2). The first record chains to h_{0}, "
  "a string of sixty-four zeros. The issuer signs the hash and not the payload "
  "(Eqn. 5.3), so a reader holding the certificate and the public key pk can "
  "check both the record and its place in the chain. Altering any field of "
  "record n changes h_{n}. It then no longer matches the hash stored in "
  "record n + 1 or the signature on record n, and the verifier reports the "
  "first link that fails.", indent=True)
EQN(ch, "hash", MSUB([MR("h")], [MR("n")]), MR(" = "), MR("H"),
    MPAREN(MR("canon", plain=True),
           MPAREN(MR("n"), MR(", "), MSUB([MR("a")], [MR("n")]), MR(", "),
                  MSUB([MR("t")], [MR("n")]), MR(", "), MSUB([MR("\u03C0")], [MR("n")]), MR(", "),
                  MSUB([MR("h")], [MR("n"), MR("\u2212"), MR("1")]))),
    MR(",     "), MSUB([MR("h")], [MR("0")]), MR(" = "), MSUP([MR("0")], [MR("64")]))
EQN(ch, "sign", MSUB([MR("\u03C3")], [MR("n")]), MR(" = "),
    MSUB([MR("Sign", plain=True)], [MR("sk", plain=True)]),
    MPAREN(MSUB([MR("h")], [MR("n")])), MR(",     "), MR("valid iff   ", plain=True),
    MSUB([MR("Verify", plain=True)], [MR("pk", plain=True)]),
    MPAREN(MSUB([MR("\u03C3")], [MR("n")]), MR(", "), MSUB([MR("h")], [MR("n")])))
P("A dated key registry supports rotation and revocation with the same shape "
  "as the instrument registry: an identifier, a validity window and a status. "
  "The key identifier sits inside the signed payload, so a record cannot later "
  "be re-attributed to a different key. A revoked key does not invalidate past "
  "records. The signature still verifies and the verifier reports the "
  "revocation, which is what a grievance officer needs rather than a bare "
  "failure.", indent=True)

H("5.5  Layer 5 \u2014 Verification")
P("Verification takes a certificate and a public key and returns one of three "
  "answers: intact, altered, or unattributable. The third state carries real "
  "weight. A record signed by a key the verifier does not hold is not the same "
  "thing as a record that has been tampered with. Collapsing the two into a "
  "single failure would tell a grievance officer that a record was altered "
  "when it was not. The distinction was added after an earlier version "
  "conflated them.", indent=True)
P("Verification is deliberately separable from the rest of the system. It "
  "requires the certificate and a 32-byte public key, and nothing else: not "
  "the lender's model, not the lender's data, not the lender's cooperation and "
  "not a network connection. That separability is what makes the certificate "
  "useful to a party outside the bank.", indent=True)

H("5.6  Layer 6 \u2014 Interfaces")
P("Two readers consume the output, and they need different things. The "
  "caseworker console is dense on purpose: clause identifiers, the instrument "
  "registry as at any date, the ledger and the audit log. The farmer's page is "
  "the other reader. It is rendered for a phone in five languages, with the "
  "bank's reason in words rather than a code, the rule in plain language, the "
  "redressal channel and a QR code an officer can scan.", indent=True)
P("The citation is deliberately left in English in every language. A "
  "translated circular number is useless to the officer who has to look it up. "
  "Every non-English rendering carries a notice that the translation has not "
  "been checked by a native speaker, and that the English text is "
  "authoritative. Figure 5.2 shows the use cases the two interfaces serve, and "
  "Figure 5.3 the classes behind them.", indent=True)
FIG(ch, os.path.join(DIAG, "fig4_usecase.png"),
    "Use Case Diagram of the Three Actors", width=5.6)
FIG(ch, os.path.join(DIAG, "fig5_class.png"), "Class Diagram of the System",
    width=5.9)
P("The API carries key authentication read from the environment rather than "
  "from any file, per-caseworker token-bucket rate limiting, and an "
  "append-only audit log recording who asked what and what the auditor "
  "answered. A test fails the build if a literal key is ever committed.",
  indent=True)
