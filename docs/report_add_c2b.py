
H("2.10  Summary of the Literature Review")
P("The review establishes four things that shaped the design, and it is worth "
  "stating them compactly before moving to the design itself.", indent=True)
NUMBERED([
 "Encoding statute as executable logic is established practice with a "
 "forty-year history, and its central methodological commitment, isomorphism "
 "between source and encoding, is directly applicable here.",
 "Representing a provision's versions over time is solved as a document "
 "problem by Akoma Ntoso, and separately as a data problem by effective-dated "
 "records in enterprise software, but neither line binds a live adjudication "
 "to the version it applied.",
 "Neuro-symbolic architectures supply a division of labour between learning "
 "and reasoning, but supply no constraint on the direction in which the two "
 "may disagree, which is the property a compliance auditor most needs.",
 "The explanation literature has converged on the view that a specific, "
 "actionable statement serves a data subject better than a feature "
 "attribution, and that post-hoc explanation of a black box is the wrong tool "
 "for consequential decisions.",
])
P("Taken together these four points determine the architecture described in "
  "Chapter 3 almost completely. The symbolic layer is authoritative because "
  "the fourth point says a citation beats an attribution. The registry is "
  "dated because the second point shows that versioning is necessary and that "
  "existing work stops short of binding a decision to a version. The gate is "
  "one-directional because the third point identifies the missing constraint. "
  "And the provenance check in Section 3.2.1 exists because the first point "
  "makes isomorphism the discipline on which the whole encoding rests.",
  indent=True)
