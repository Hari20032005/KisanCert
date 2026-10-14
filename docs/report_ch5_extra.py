
H("5.7  The Instrument Registry in Full")
P("Table 5.1 lists every instrument encoded, with the window during which it "
  "governed and its legal weight. Four of the fourteen were added during the "
  "work without any change to derivation code, which is the property the "
  "registry exists to provide.", indent=True)
TABLE(ch, "The Fourteen Encoded Instruments and Their Validity Windows", [
 ["Tag", "Instrument", "In force", "Weight"],
 ["KCC-MC", "Master Circular — Kisan Credit Card Scheme, RBI/2018-19/10",
  "2018-07-04 to 2027-01-01", "Binding"],
 ["KCC-D26", "Kisan Credit Card Directions, successor to the Master Circular",
  "From 2027-01-01", "Binding"],
 ["PSL-16", "Priority Sector Lending, 2016 classification",
  "2016-07-07 to 2020-09-04", "Binding"],
 ["PSL-20", "Master Directions — Priority Sector Lending, 2020",
  "2020-09-04 to 2025-03-24", "Binding"],
 ["PSL-25", "Priority Sector Lending Directions, 2025 revision",
  "From 2025-03-24", "Binding"],
 ["COLL-10", "Waiver of margin and security requirements, 2010",
  "2010-06-18 to 2019-02-07", "Binding"],
 ["COLL-19", "Collateral free agricultural loans, Rs 1,60,000",
  "2019-02-07 to 2025-01-01", "Binding"],
 ["COLL-24", "Collateral free agricultural loans, Rs 2,00,000",
  "From 2025-01-01", "Binding"],
 ["MISS-2425", "Modified Interest Subvention Scheme, FY 2024-25",
  "2024-04-01 to 2025-04-01", "Binding"],
 ["MISS-2526", "Modified Interest Subvention Scheme, FY 2025-26",
  "From 2025-04-01", "Binding"],
 ["KA-ADV", "Karnataka state advisory on credit-score insistence",
  "From 2024-06-25", "Advisory"],
 ["MH-ADV", "Maharashtra state direction on credit-score insistence",
  "From 2024-06-25", "Advisory"],
 ["LENDER", "The lender's own credit policy",
  "Always", "Policy"],
 ["REGISTRY", "The registry's own statement that no instrument governed",
  "Always", "None"],
], [0.85, 2.35, 1.5, 0.85])
P("The last two entries deserve comment. LENDER carries the lender's own "
  "policy, ranked below every binding direction and every state advisory, so "
  "that a refusal resting only on internal policy is reported as such. "
  "REGISTRY is the system's way of saying that no instrument in the registry "
  "governed the question on that date. Without it, an unanswered query would "
  "fall through to whatever rule happened to match, which is how defect 11 "
  "arose.", indent=True)

H("5.8  The Ranking of Authorities")
P("Where two instruments speak to the same question, the one carrying greater "
  "legal weight governs. Three weights are defined. A binding direction issued "
  "by the Reserve Bank overrides a state advisory, which overrides the "
  "lender's internal policy. The ranking is carried as an attribute of the "
  "instrument rather than hard-coded into the rules, so that adding an "
  "instrument of any weight requires no change to the derivation.", indent=True)
P("The practical consequence appears in the Karnataka and Maharashtra "
  "advisories. Both discourage insistence on a credit score for agricultural "
  "borrowers. Neither is binding. A refusal on credit-score grounds in those "
  "states is therefore reported with the advisory named and its weight stated, "
  "rather than being treated as a breach of a binding rule. The certificate "
  "records the weight so that a grievance officer can judge how much the "
  "finding is worth, which is a different thing from the system judging it for "
  "them.", indent=True)

H("5.9  The Application Programming Interface")
P("Ten endpoints are exposed, besides an unauthenticated health check. Table "
  "5.2 lists them with their purpose. All ten carry key authentication read "
  "from the environment, per-caseworker token-bucket rate limiting and an "
  "entry in the append-only audit log.", indent=True)
TABLE(ch, "Endpoints Exposed by the Service", [
 ["Endpoint", "Purpose"],
 ["POST /api/audit", "Audit one decision and issue a certificate"],
 ["GET /api/certificate/{seq}", "Retrieve a certificate, its verification "
  "state and its plain-language rendering in five languages"],
 ["POST /api/verify", "Verify a supplied certificate against a registry key "
  "or a public key the reader pins; never against a key the certificate "
  "carries"],
 ["GET /api/qr/{seq}", "A QR code, as SVG, that points a phone at the "
  "certificate's page"],
 ["GET /api/ledger/verify", "Re-walk the whole chain and report the first "
  "broken link"],
 ["GET /api/instruments", "The registry as it stood on a given date"],
 ["GET /api/reason-codes", "The adverse-action vocabulary the auditor "
  "recognises"],
 ["GET /api/calibration", "How closely the corpus reproduces the published "
  "marginals"],
 ["GET /api/keys", "The key registry with validity windows and revocations"],
 ["GET /api/audit-log", "Who asked what, and what the auditor answered"],
], [1.95, 3.65])

H("5.10  Plain-Language Rendering and Translation")
P("The farmer's certificate is rendered in English, Hindi, Kannada, Marathi "
  "and Tamil. Rendering is not a translation of the caseworker's view. It is a "
  "separate presentation that states the outcome, the bank's recorded reason "
  "in words, what the rule says, the breaches found, where to take the matter "
  "and how to verify the record.", indent=True)
P("Three decisions govern the translation layer and each is a judgement about "
  "what serves the reader.", indent=True)
BULLETS([
 [("Citations are never translated. ", True), ("The clause identifier and the "
  "full circular number stay in English in every rendering, because the "
  "officer who must look the circular up will search for it in English.",
  False)],
 [("Every non-English rendering carries a notice. ", True), ("The notice "
  "states that the translation has not been checked by a native speaker and "
  "that the English text is authoritative. Four of the five languages carry "
  "it.", False)],
 [("The reading is separated from the reason. ", True), ("Where the ground was "
  "read by the classifier rather than taken from a code, the page says so in "
  "the reader's language, shows the bank's own words, and states that the "
  "reading is automated and may be wrong.", False)],
])

H("5.11  Concurrency and Thread Safety")
P("The Prolog engine is a single shared object, and every audit asserts its "
  "facts under the same application name. That design is efficient and it was "
  "unsafe. Under concurrent requests two threads produced a nested-query error "
  "on 299 of 300 audits, and with four or more threads some audits never "
  "returned at all. A run on one platform produced wrong controlling clauses "
  "on between a quarter and two-fifths of concurrent audits.", indent=True)
P("The fix is a single re-entrant lock around every engine call, and a second "
  "lock around the read, sign and insert sequence that allocates a ledger "
  "number. Both are pinned by tests that drive concurrent audits and assert "
  "that every one returns the correct clause and a distinct sequence number. "
  "The cost is that audits serialise at the engine, which the latency "
  "measurement in Section 7.2 reflects.", indent=True)
