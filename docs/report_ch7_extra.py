
H("7.6  The Complete Defect Record")
P("Table 7.4 lists all twenty-five defects. The column headed Found by is the "
  "useful one. It records which kind of evidence surfaced each defect, and it "
  "shows that no single technique would have found them all.", indent=True)
TABLE(ch, "The Twenty-Five Defects Found and Fixed", [
 ["No.", "Defect", "Found by"],
 ["1", "The small-and-marginal ceiling compared acres against 2.0 as though "
  "acres were hectares, excluding every farmer between 2 and 4.94 acres",
  "Re-reading the circular"],
 ["2", "Priority-sector entitlement was capped at the subvention ceiling, "
  "conflating two unrelated provisions", "Re-reading the circular"],
 ["3", "Entitlement required a registered card, which paragraph 4 does not "
  "demand", "Re-reading the circular"],
 ["4", "Collateral-free status tested loan size alone, so non-farmers were "
  "reported protected", "Re-reading the circular"],
 ["5", "The gate set the outcome to the lawful outcome unconditionally, so an "
  "approval could be converted into a refusal", "Re-reading the circular"],
 ["6", "Any refusal of an entitled farmer was treated as unlawful, removing "
  "the lender's prudential discretion", "Re-reading the circular"],
 ["7", "A state credit-score advisory was applied nationwide",
  "Re-reading the circular"],
 ["8", "Prudential refusals cited a provision that does not exist",
  "Re-reading the circular"],
 ["9", "Clause identifiers were invented rather than taken from the instrument",
  "Re-reading the circular"],
 ["10", "Instruments were scheme names with no validity window at all",
  "Re-reading the circular"],
 ["11", "A cut fired before the clause lookup, so a decision dated before any "
  "priority-sector instrument existed failed the derivation instead of "
  "reporting that nothing governed", "Boundary testing the registry"],
 ["12", "The corpus labeller applied a state direction of June 2024 to "
  "refusals dated 2020 and 2021, because the advisory carried no validity "
  "window", "Giving the corpus real decision dates"],
 ["13", "Clause detail matched whole identifiers against a hardcoded list, so "
  "every newly added instrument fell through to a credit-score predicate",
  "Auditing what happens when the registry grows"],
 ["14", "Key rotation wrote to the module-level directory rather than the "
  "instance's, so an isolated authority overwrote the project's signing key",
  "Running the interface against a real ledger"],
 ["15", "Prolog facts and queries were built by string interpolation. A state "
  "recorded as a possessive left an unterminated atom; a date carrying a "
  "bracket turned a lookup into a conjunction. No attempt ever forged an "
  "outcome, but the reader must not break on an apostrophe",
  "Fuzzing the string fields"],
 ["16", "A malformed decision date silently selected the wrong law. The "
  "ordinary Indian date format sorted before every instrument: nothing in "
  "force, no protection, and a protected farmer left refused",
  "Adversarial pass over the inputs"],
 ["17", "Submitting a non-certificate to the verifier raised an unhandled "
  "error and returned a server fault, reporting \"this cannot be "
  "checked\" as a crash", "Adversarial pass over the inputs"],
 ["18", "Paragraph 9.4(iii) as published covers landless categories only whose "
  "share of landholding is within the prescribed limits. The qualifier had "
  "been dropped, so a share cropper farming twenty hectares was classified "
  "small or marginal", "Word-by-word provenance check"],
 ["19", "The subvention allied sub-limit was applied to two named activities "
  "only, where the circular leaves the list open",
  "Word-by-word provenance check"],
 ["A", "The shared Prolog engine produced nested-query errors on 299 of 300 "
  "concurrent audits, and some never returned", "Concurrency testing"],
 ["B", "The verifier fell back on the public key printed on the certificate, "
  "so a certificate signed with an outsider's key returned intact",
  "Trust-boundary review"],
 ["C", "Concurrent audits collided on the ledger sequence number; two of "
  "thirty live audits returned a server error", "Concurrency testing"],
 ["D", "Newer Python versions accept compact and week-numbered dates, leaving "
  "the lexical comparison unprotected", "Property testing"],
 ["E", "The fallback ground used the model's feature name while the rule base "
  "tests a different name, so an inferred landholding ground could never "
  "trigger the tenant-farmer rule", "Reading the two vocabularies side by side"],
 ["F", "One hostile request could freeze or kill the service: a NUL byte left a "
  "query unterminated, and the error put the embedded Prolog into its "
  "interactive debugger on the next call", "Fuzzing the live API with hostile "
  "input"],
], [0.4, 3.45, 1.75], size=9.5)
P("Ten of the twenty-five came from re-reading the circulars against the code, "
  "which is the single most productive technique in the project, and the "
  "cheapest. Two came from the word-by-word provenance check, two from an "
  "adversarial pass over the inputs, and two from concurrency testing. Two came "
  "from fuzzing: defect 15 from the string fields and defect F from the live "
  "interface. The remaining seven each came from a different technique: "
  "boundary testing the registry, giving the corpus real decision dates, "
  "auditing what happens when the registry grows, running the interface "
  "against a real ledger, a trust-boundary review and property testing. The "
  "last, defect E, came from neither testing nor reading the law, but from "
  "comparing two vocabularies that had drifted apart.", indent=True)

H("7.7  What Each Track Can and Cannot Detect")
P("A reader is entitled to know what a passing track rules out. Table 7.5 "
  "states the limit of each.", indent=True)
TABLE(ch, "The Detection Limits of Each Evaluation Track", [
 ["Track", "Detects", "Cannot detect"],
 ["A. Golden cases", "A misreading of a circular, because the expected "
  "outcomes were written from the instrument text independently of the engine",
  "A misreading shared between the author of the cases and the author of the "
  "rules, since both are the same person"],
 ["B. Corpus consistency", "A disagreement between two implementations of one "
  "reading; it caught defect 12",
  "A shared misreading, which passes silently through both implementations"],
 ["C. Integrity", "Any alteration to a stored field, and any break in the "
  "chain", "Whether the facts entered were true in the first place"],
 ["D. Temporal", "An off-by-one at a validity boundary, and a wrong "
  "instrument selected for a date", "An instrument whose window is itself "
  "recorded wrongly"],
 ["E. Calibration", "A corpus that does not resemble the published population",
  "Anything about the decision layer, which is modelled rather than measured"],
 ["F. Reproducibility", "Drift in a stored payload when the registry grows",
  "Whether the original assessment was correct"],
], [1.25, 2.3, 2.65])

H("7.8  Comparison with the Reviewed Literature")
P("Table 7.6 places this work against the three properties identified as the "
  "gap in Section 2.6. No reviewed work supplies all three, and the table "
  "states which each supplies.", indent=True)
TABLE(ch, "The Three Properties Against the Reviewed Work", [
 ["Work", "Bound to a dated provision", "Cannot worsen the applicant",
  "Verifiable by a third party"],
 ["Sergot et al. (1986)", "Provision, not dated", "Not applicable", "No"],
 ["Palmirani and Vitali (2011)", "Dated, but adjudicates nothing",
  "Not applicable", "No"],
 ["Governatori and Rotolo (2010)", "Provision, not dated",
  "Ranking only, no guarantee", "No"],
 ["Besold et al. (2017)", "No", "No guarantee", "No"],
 ["Ribeiro et al. (2016); Lundberg and Lee (2017)", "No", "No",
  "No: needs the model"],
 ["Wachter et al. (2018)", "No", "No", "No: generated from the model"],
 ["RBI Working Group (2019)", "Policy recommendation", "Not applicable", "No"],
 ["This work", "Yes, selected by decision date",
  "Yes, by construction of the gate", "Yes, certificate and a 32-byte key"],
], [1.9, 1.3, 1.25, 1.35], size=9.5)
