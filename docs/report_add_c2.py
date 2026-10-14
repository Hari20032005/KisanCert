
H("2.8  Adjacent Work Not Treated as Prior Art")
P("Four bodies of work sit close enough to this project that a reader will "
  "reasonably ask about them. None is prior art to the claim, and the reason "
  "differs in each case.", indent=True)
BULLETS([
 [("Verifiable credentials. ", True), ("The W3C data model provides "
  "cryptographically signed, independently verifiable claims about a subject, "
  "and the certificate issued here resembles one in form. The difference is "
  "what is attested. A verifiable credential attests that a fact is true. This "
  "certificate attests that a decision was adjudicated against a named "
  "provision in force on a named date, and records how much authority that "
  "provision carried.", False)],
 [("India's digital lending rails. ", True), ("The Unified Lending Interface, "
  "the Open Credit Enablement Network, the Account Aggregator framework and "
  "AgriStack are the plumbing through which such a certificate would travel. "
  "They move data and consent; none of them adjudicates a provision or records "
  "which version governed.", False)],
 [("Effective-dated records in enterprise software. ", True), ("Payroll, "
  "insurance and resource-planning systems have carried effective-dated rows "
  "for decades, and benefits administration systems answer questions of the "
  "form what was this person entitled to as at a given date. This is the "
  "closest adjacent practice and it is named here rather than left unstated. "
  "What it lacks is an external instrument with a public identifier, a ranking "
  "between conflicting authorities, a third-party decision under audit, and a "
  "signed record issued to the affected person.", False)],
 [("Regulatory technology for banking supervision. ", True), ("A substantial "
  "commercial literature addresses compliance monitoring at portfolio level: "
  "whether a bank met a target, whether a portfolio drifted. That work "
  "operates on aggregates, which is precisely the level at which the problem "
  "in Section 1.8 is invisible.", False)],
])

H("2.9  Method of the Survey")
P("The survey was conducted in three passes rather than as a single search, "
  "and the method is recorded because it affects what the survey can be "
  "relied upon to have found.", indent=True)
P("The first pass searched the legal-informatics and artificial-intelligence "
  "and law literature for work encoding statute as executable logic, following "
  "citations backward from recent surveys. The second searched the "
  "explainable-machine-learning literature for work on explanation in "
  "consequential decisions, with particular attention to the question of who "
  "can verify an explanation. The third searched official Indian sources: the "
  "regulator's own reports, the national statistical office, and the "
  "agricultural census.", indent=True)
P("Two limitations of the method should be stated. The survey covers published "
  "academic and official literature and does not cover the patent literature "
  "systematically, although a separate prior-art review was carried out for "
  "that purpose. And it was conducted by one reader, so a body of work using "
  "vocabulary the reader did not search for could have been missed. The "
  "strands identified are therefore the ones that bound the design space as "
  "far as a single reader could establish it.", indent=True)
