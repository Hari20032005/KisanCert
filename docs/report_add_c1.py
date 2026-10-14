
H("1.6  The Regulatory Landscape in Brief")
P("A reader outside banking may reasonably ask what body of rule the system "
  "encodes. Four instruments carry most of the weight, and they interlock.",
  indent=True)
BULLETS([
 [("The Kisan Credit Card Scheme. ", True), ("Introduced in 1998 and "
  "consolidated in a Master Circular, the scheme provides short-term crop "
  "credit through a revolving facility. Paragraph 4 sets eligibility and "
  "names, beyond owner-cultivators, tenant farmers, oral lessees and share "
  "croppers, along with self-help and joint-liability groups. Landholding is "
  "not a condition.", False)],
 [("Priority Sector Lending. ", True), ("Master Directions require every "
  "scheduled commercial bank to lend a defined share of adjusted net bank "
  "credit to priority sectors, of which agriculture is one, with a sub-target "
  "specifically for small and marginal farmers. Paragraph 9.4 defines who "
  "counts as small or marginal, including landless categories whose share of "
  "holding falls within prescribed limits.", False)],
 [("Collateral-free lending. ", True), ("A separate line of circulars fixes "
  "the ceiling below which no collateral or margin may be demanded on an "
  "agricultural loan. The ceiling has moved three times in the period "
  "encoded, which is what makes the date of a decision material.", False)],
 [("Interest subvention. ", True), ("The Modified Interest Subvention Scheme "
  "is notified annually and fixes the concessional rate payable on short-term "
  "crop credit, with an additional incentive for prompt repayment and a "
  "sub-limit for allied activities.", False)],
])
P("Two state instruments are also encoded, from Karnataka and Maharashtra, "
  "both discouraging insistence on a credit score for agricultural borrowers. "
  "Neither is binding, and the difference in weight is carried explicitly "
  "rather than flattened, for the reason given in Section 5.8.", indent=True)

H("1.7  Stakeholders and Their Different Needs")
P("Three parties read the output of this system and they need different things "
  "from it. Designing for one of them alone produces something the other two "
  "cannot use, which is a failure mode visible in much of the explainable-AI "
  "literature surveyed in Chapter 2.", indent=True)
TABLE(ch, "Stakeholders and What Each Requires", [
 ["Stakeholder", "What they need", "How the system serves it"],
 ["The farmer", "To know whether the refusal was permitted, in a language they "
  "read, and to be able to take it somewhere",
  "A phone-width certificate in five languages naming the rule in plain words, "
  "the redressal channel and a QR code for verification"],
 ["The grievance-desk caseworker",
  "The clause, the circular, the legal weight, the breaches and the derivation, "
  "so the case can be assessed",
  "A dense console showing the controlling provision, the registry as at the "
  "decision date, the ledger and the audit log"],
 ["The ombudsman or auditor",
  "To confirm that a record is genuine and unaltered, without depending on the "
  "bank",
  "Offline verification from the certificate and a 32-byte public key; a "
  "whole-chain re-walk reporting the first broken link"],
], [1.35, 2.1, 2.15])

H("1.8  Statement of the Problem")
P("The problem this project addresses can be stated in one sentence. No "
  "mechanism exists by which an individual agricultural-credit refusal in "
  "India can be checked, at the time it is made, against the specific "
  "regulatory provision in force on that date, in a form the applicant can "
  "carry to a grievance forum and a third party can verify without the "
  "lender's cooperation.", indent=True)
P("That statement decomposes into four deficiencies, each of which the design "
  "in Chapter 3 answers directly.", indent=True)
NUMBERED([
 "No provision-level binding. Credit-decisioning and loan-origination software "
 "records an outcome and an internal reason code. It does not identify the "
 "instrument, the clause and the date that settle whether the outcome was "
 "lawful.",
 "No temporal correctness. Rule engines in production encode the current rule. "
 "A decision taken in June 2024 must be judged against the ceiling that "
 "applied in June 2024, not against today's.",
 "No independent verifiability. Where an explanation is produced at all, "
 "confirming it requires access to the lender's model and data, which neither "
 "the farmer nor the ombudsman has.",
 "No asymmetry guarantee. A naive reconciliation of a statistical score with a "
 "rule base can leave an applicant worse off than the lender's own decision. A "
 "compliance auditor that can convert an approval into a refusal is unsafe at "
 "any accuracy.",
])
