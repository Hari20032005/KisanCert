
H("5.15  Failure Modes and Error Handling")
P("A compliance system fails in two ways, and they are not equally bad. It can "
  "refuse to answer, which is inconvenient, or it can answer wrongly, which is "
  "dangerous. The design consistently prefers the first, and six situations "
  "make that preference explicit.", indent=True)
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
 ["Text or a number no loan could carry: a NUL byte, an unpaired surrogate, "
  "1e308 acres, a malformed body",
  "A NUL byte left a query unterminated, and the error that followed froze or "
  "killed the whole service; the others returned HTTP 500",
  "Control characters are escaped, unencodable text is refused, fields are "
  "bounded and a malformed body returns 422 without echoing it; the debugger "
  "is off, so an error is only an error"],
], [1.6, 1.95, 2.05])
P("Each row of that table was a defect before it was a design decision. The "
  "pattern is consistent enough to be worth naming: four of the twenty-five "
  "defects were a silent fallback where a refusal was required. A fallback is "
  "attractive to write because it keeps the system responding. It is dangerous "
  "precisely because it keeps the system responding with an answer nobody "
  "asked it to guess.", indent=True)
