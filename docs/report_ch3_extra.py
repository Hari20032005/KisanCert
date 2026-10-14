
H("3.5  Software Requirements")
P("Fifteen requirements were declared at the proposal stage, eight functional "
  "and seven non-functional. Each is stated with the evidence that "
  "demonstrates it, so that a reader can check the claim rather than accept "
  "it. Table 3.4 gives the functional requirements and Table 3.5 the "
  "non-functional ones.", indent=True)
TABLE(ch, "Functional Requirements and Their Evidence", [
 ["No.", "Requirement", "Evidence", "State"],
 ["FR1", "Accept an application, the lender's decision, and the ground given "
  "for a refusal", "KisanCert.audit(); POST /api/audit", "Met"],
 ["FR2", "Derive scheme eligibility, priority-sector entitlement, "
  "collateral-free status, subvention eligibility and the effective rate",
  "kcc_psl.pl; 100 per cent agreement on all four flags over n = 1000", "Met"],
 ["FR3", "Identify the controlling provision and return its citation, date and "
  "legal weight", "Clause binding 100 per cent (1000/1000); golden cases 22/22",
  "Met"],
 ["FR4", "Detect every breach that holds, including breaches alongside an "
  "approval", "violation/3; golden cases G02, G05 and G17", "Met"],
 ["FR5", "Block a refusal resting on an impermissible ground, substitute the "
  "lawful outcome and escalate", "apply_gate; 56 of 56 protections fired",
  "Met"],
 ["FR6", "Issue a hash-chained, digitally signed certificate for every audited "
  "decision", "SHA-256 chain with Ed25519; 100 of 100 tamper detections (edits made without the key)",
  "Met"],
 ["FR7", "Verify a certificate and re-walk the ledger, reporting the first "
  "broken link", "verify_certificate and verify_chain; three-state result",
  "Met"],
 ["FR8", "Expose audit, verify and ledger-verify through an interface usable "
  "by a caseworker", "FastAPI with ten endpoints; browser console", "Met"],
], [0.5, 2.0, 2.15, 0.6])
TABLE(ch, "Non-Functional Requirements and Their Evidence", [
 ["No.", "Requirement", "Evidence", "State"],
 ["NFR1", "Correctness: identical facts always yield the same controlling "
  "provision", "Deterministic derivation; track F byte-identical on re-run",
  "Met"],
 ["NFR2", "Auditability: verification needs neither the lender's model nor its "
  "data", "verify.py takes a certificate and a 32-byte key", "Met"],
 ["NFR3", "Integrity: any alteration to a stored certificate is detectable",
  "100 per cent detection across six mutated fields, edited without the key", "Met"],
 ["NFR4", "Traceability: every clause emitted resolves to a named instrument",
  "An automated test walks every clause identifier in the rule base", "Met"],
 ["NFR5", "Performance: a single audit completes within interactive time",
  "5.6 ms median, 6.0 ms at p95, warm engine, 200 runs", "Met"],
 ["NFR6", "Maintainability: regulatory constants are declared in one place",
  "The registry at the head of kcc_psl.pl; extensible at run time", "Met"],
 ["NFR7", "Portability: open-source components on a standard workstation",
  "SWI-Prolog, XGBoost, scikit-learn, FastAPI, cryptography, poppler", "Met"],
], [0.6, 2.0, 2.05, 0.6])

H("3.6  Process Flow of an Audit")
P("An audit proceeds through eight steps. The order matters, and two of the "
  "steps exist specifically to prevent failures described in Chapter 7.",
  indent=True)
NUMBERED([
 "The decision date is validated. Anything that is not an ISO calendar date is "
 "rejected rather than coerced, because a lexical comparison against the "
 "registry would otherwise select the wrong law silently.",
 "The application's facts are asserted into the rule base through an escaping "
 "function, so that an apostrophe in a place name cannot terminate a quoted "
 "atom.",
 "The ground is resolved by the order of preference given in Section 5.1.",
 "The registry is consulted to determine which instruments were in force on "
 "the decision date, and which clause of each family governs.",
 "Entitlements are derived: scheme eligibility, priority-sector status, "
 "small-and-marginal classification, collateral-free status and the effective "
 "rate.",
 "Every violation that holds is collected, including those unrelated to the "
 "ground the lender recorded.",
 "The gate reconciles the lender's decision with the lawful outcome, in one "
 "direction only.",
 "The payload is serialised, hashed with the previous record's digest, signed "
 "and appended to the ledger.",
])
P("Steps one and two were added after defects were found. Step one followed "
  "defect 16, in which an Indian-format date selected no law at all. Step two "
  "followed defect 15, in which Prolog facts and queries were built by string "
  "interpolation and a state recorded as a possessive left an unterminated "
  "atom. Neither defect ever produced a forged outcome, but a legal-record "
  "system must not break on an apostrophe in a place name.", indent=True)

H("3.7  Technology Selection")
P("Table 3.6 records each major technology choice, the alternatives "
  "considered, and the reason for the selection. The choices were made for "
  "properties the problem demands rather than for familiarity.", indent=True)
TABLE(ch, "Technology Choices and the Alternatives Considered", [
 ["Component", "Chosen", "Alternatives considered", "Reason"],
 ["Rule engine", "SWI-Prolog via pyswip",
  "Drools, a hand-written Python rule set, Datalog",
  "Declarative rules sit close to the sentence they encode, which makes the "
  "provenance check in Section 3.2.1 possible at all"],
 ["Risk model", "XGBoost",
  "Logistic regression, a neural network",
  "Tabular data of this size favours gradient-boosted trees; the model is a "
  "stand-in and nothing is claimed for it"],
 ["Attribution", "SHAP (TreeExplainer)", "LIME, permutation importance",
  "Native support in XGBoost and additive attributions; used only to name a "
  "fallback ground, never to justify a legal conclusion"],
 ["Signature", "Ed25519", "RSA-2048, ECDSA P-256",
  "A 32-byte public key is small enough to print beside a QR code, and "
  "verification needs no certificate chain"],
 ["Ledger", "Append-only SQLite with a SHA-256 chain",
  "A permissioned blockchain, a signed flat file",
  "A chain gives tamper evidence without a distributed consensus the problem "
  "does not require"],
 ["Interface", "FastAPI with server-rendered pages",
  "Django, a single-page application",
  "The farmer's page must work on a weak connection and print cleanly; a "
  "server-rendered page does both"],
 ["Text classifier", "TF-IDF character n-grams with logistic regression",
  "A sentence transformer, a fine-tuned language model",
  "The training set is 274 rows. A larger model would fit the author's own "
  "phrasing rather than generalise"],
], [1.0, 1.35, 1.45, 2.45], size=9.5)
