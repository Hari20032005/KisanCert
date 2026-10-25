
H("2.10  Summary of the Literature Review")
P("The review establishes four things that shaped the design. They are worth "
  "stating before the design itself.", indent=True)
NUMBERED([
 "Encoding statute as executable logic is established practice with a "
 "forty-year history. Its central commitment, isomorphism between source and "
 "encoding, applies directly here.",
 "Representing a provision's versions over time is solved as a document "
 "problem by Akoma Ntoso, and separately as a data problem by effective-dated "
 "records in enterprise software. Neither line binds a live adjudication to "
 "the version it applied.",
 "Neuro-symbolic architectures supply a division of labour between learning "
 "and reasoning, but no constraint on the direction in which the two may "
 "disagree. That constraint is the property a compliance auditor most needs.",
 "The explanation literature has converged on two views. A specific, "
 "actionable statement serves a data subject better than a feature "
 "attribution, and post-hoc explanation of a black box is the wrong tool for "
 "consequential decisions.",
])
P("These four points determine the architecture in Chapter 3 almost "
  "completely. The symbolic layer is authoritative because a citation beats an "
  "attribution. The registry is dated because versioning is necessary and "
  "existing work stops short of binding a decision to a version. The gate is "
  "one-directional because nothing else supplies the missing constraint. And "
  "the provenance check in Section 3.2.1 exists because isomorphism is the "
  "discipline on which the whole encoding rests.", indent=True)
