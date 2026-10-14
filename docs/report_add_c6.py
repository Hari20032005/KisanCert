
H("6.8  The Demonstration in Seven Steps")
P("A demonstration of roughly twelve minutes covers the system end to end. "
  "Table 6.2 gives the sequence with the output a viewer should expect at each "
  "step, so that a deviation is visible rather than glossed over.", indent=True)
TABLE(ch, "The Demonstration Sequence and Expected Output", [
 ["Step", "Action", "Expected output"],
 ["1", "./demo.sh data",
  "The NSS table: 28.0 per cent institutional for the smallest class against "
  "80.5 per cent for four to ten hectares"],
 ["2", "Audit the tenant-farmer case in the console",
  "Mandatory review under KCC-MC/4, with three breaches listed"],
 ["3", "Compare the Rs 1,80,000 case on two dates",
  "Approved with no breach in June 2024; a collateral breach in September 2026"],
 ["4", "Open the registry as at 1 January 2018",
  "Four of fourteen instruments in force; no eligibility rule yet"],
 ["5", "Verify, then alter one field and verify again",
  "Intact, then altered with a hash mismatch"],
 ["6", "./demo.sh defect",
  "An ISO date is protected; 01/09/2026 is refused as not an ISO date"],
 ["7", "./demo.sh real",
  "Six of eight addressed, two documented gaps, no unexpected misses"],
], [0.5, 2.3, 2.8])

H("6.9  Interpreting the Flagship Result")
P("The flagship case repays closer reading, because three separate findings "
  "appear in one assessment and they are of different kinds.", indent=True)
P("The first is the gated outcome. The refusal is stopped and replaced by a "
  "mandatory review, because the ground recorded is impermissible under a "
  "provision in force. The certificate names KCC-MC/4, gives the full circular "
  "number, states the legal weight as binding and records the date of law "
  "applied. This is the finding the farmer carries to a grievance forum.",
  indent=True)
P("The second and third are breaches detected independently of the ground. "
  "Collateral was demanded on a loan below the ceiling then in force, and "
  "interest was charged above the concessional rate. Neither has anything to "
  "do with the reason the bank gave. They are reported because the system "
  "checks every provision that applies to the facts, not only the one the "
  "lender invoked, and because a breach alongside an approval is still a "
  "breach. Case G02 in Table 7.7 exists to assert exactly that behaviour.",
  indent=True)
P("The certificate also records where the ground came from. In this case the "
  "source is the lender's own recorded code, so the finding carries full "
  "weight. Had the ground been read from free text or attributed from the "
  "model, the certificate would say so and a reader could discount it "
  "accordingly.", indent=True)

H("6.10  Behaviour the Demonstration Deliberately Shows")
P("Three behaviours are included in the demonstration because they are what "
  "distinguish this system from a rule engine that happens to run.",
  indent=True)
BULLETS([
 [("A refusal that is allowed to stand. ", True), ("A farmer with a genuine "
  "prior default, refused on that ground, is not protected. Entitlement does "
  "not make a farmer unrefusable; it makes certain grounds unavailable to the "
  "lender. A system that blocked every refusal of an entitled farmer would be "
  "useless to a bank and was in fact defect 6.", False)],
 [("A date before the law existed. ", True), ("A decision dated before any "
  "priority-sector instrument was issued returns a statement that nothing in "
  "the registry governed, rather than borrowing whichever rule happened to "
  "match. That behaviour was added after defect 11.", False)],
 [("A failure reported as a failure. ", True), ("Submitting something that is "
  "not a certificate to the verifier returns a clear rejection rather than a "
  "server fault. Reporting “this cannot be checked” as a crash was "
  "defect 17.", False)],
])
