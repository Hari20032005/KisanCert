
H("3.8  Testing Strategy")
P("Testing is organised in six layers, each able to detect a different class "
  "of fault. The distribution across the 718 collected cases is given in "
  "Table 7.2; what follows is why each layer exists.", indent=True)
TABLE(ch, "The Six Layers of the Testing Strategy", [
 ["Layer", "Method", "The fault class it detects"],
 ["Unit and regression", "One test per module and one per fixed defect",
  "A regression that reintroduces a defect already fixed"],
 ["Independent golden cases", "Expected outcomes written by hand from "
  "instrument text before the engine was run",
  "A misreading of a circular, which no amount of internal consistency would "
  "reveal"],
 ["Property", "Invariants asserted over generated inputs rather than fixed "
  "examples", "An input shape the author did not think to write a case for"],
 ["Boundary", "Every registry date boundary and every threshold edge",
  "An off-by-one that selects the wrong instrument or the wrong side of a "
  "ceiling"],
 ["Concurrency", "Many simultaneous audits against one engine and one ledger",
  "A race that single-threaded tests cannot express"],
 ["Adversarial", "Deliberate attempts to break the inputs: injection, "
  "malformed dates, malformed certificates",
  "A silent wrong answer where a refusal was required"],
], [1.3, 2.1, 2.2])
P("The adversarial layer earns its place by what it found. Defect 15 showed "
  "that Prolog facts and queries were built by string interpolation, so a "
  "state recorded with an apostrophe left an unterminated atom. Thirty-six "
  "injection attempts were then run across five fields and the refusal ground. "
  "No attempt ever forged an outcome or left a fact behind, but a "
  "legal-records system must not break on a place name, and it now does not.",
  indent=True)
P("The property layer was added late and immediately found defect D, in which "
  "newer Python releases accept compact and week-numbered date strings that "
  "the lexical comparison against the registry was never designed to handle. "
  "A fixed set of examples would not have found it; a generated one did.",
  indent=True)

H("3.9  Threat Model")
P("A compliance auditor is a target in a way that an ordinary application is "
  "not, because a party with an interest in the outcome also has access to the "
  "record. Four threats were considered in the design.", indent=True)
TABLE(ch, "Threats Considered and the Design Response", [
 ["Threat", "Design response"],
 ["A stored certificate is altered after issue to change the outcome",
  "Each record's digest covers the previous record's, so an alteration breaks "
  "the chain from that point forward as well as invalidating the record's own "
  "signature. Detection measured at 100 of 100 edits made without the key"],
 ["A record is forged and presented as genuine",
  "Verification takes the key from the registry or from one the reader pins, "
  "never from the certificate. A record signed with an outsider's key returns "
  "unattributable rather than intact"],
 ["A record is re-attributed to a different signing key after the fact",
  "The key identifier sits inside the signed payload, so it cannot be changed "
  "without invalidating the signature"],
 ["Input is crafted to make the reasoner produce a chosen outcome",
  "Every value reaching a Prolog term passes through an escaping function. "
  "Thirty-six injection attempts across five fields produced no forged "
  "outcome and left no fact behind"],
], [1.9, 3.7])
P("One threat is explicitly not addressed, and it is the most important. A "
  "lender that wishes to refuse unlawfully can record a permitted reason code "
  "instead of the true one. The system tests what the lender says, not what it "
  "did. A partial mitigation reports whether the recorded ground is borne out "
  "by the applicant's own file, and the certificate states when it is not, but "
  "this is a mitigation and Section 7.5 describes it as one.", indent=True)
