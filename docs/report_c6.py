# ########################### CHAPTER 6 ######################################
ch = CHAPTER(6, "Project Demonstration")

H("6.1  Running the System", before=0)
P("The system runs from a single script. A preflight command executes the test "
  "suite, the six evaluation tracks and the reconstructed real cases, and "
  "reports the figures a demonstrator should expect to see. A second command "
  "starts the service on port 8077 and opens both interfaces.")
CODE([
 "./demo.sh check      # suite, six tracks, real cases",
 "./demo.sh serve      # start the API and both interfaces",
 "./demo.sh data       # the NSS table that motivates the project",
 "./demo.sh defect     # the date-format defect, reproduced live",
 "./demo.sh real       # the eight reconstructed incidents",
])

H("6.2  The Flagship Case")
P("The demonstration case is a tenant farmer in Bihar with no land in his own "
  "name, applying for Rs 1,20,000 of crop credit. The bank refuses and records "
  "the ground as no_land_title. The applicant is registered under the scheme, "
  "the loan is below the collateral-free ceiling, and the rate charged is "
  "9.5 per cent against a concessional 7 per cent.", indent=True)
P("The auditor returns a mandatory review rather than a refusal. Paragraph 4 "
  "of the Kisan Credit Card Master Circular covers tenant farmers explicitly, "
  "so absence of land title is not a lawful ground, and the refusal is stopped "
  "before issuance. Two further breaches are detected that have nothing to do "
  "with the ground given. Collateral was demanded below the ceiling, and "
  "interest was charged above the concessional rate. Figure 6.1 shows the "
  "console.", indent=True)
FIG(ch, os.path.join(SHOT, "shot1_console.png"),
    "Caseworker Console Showing the Flagship Case and Three Detected Breaches",
    width=5.9)

H("6.3  The Same Facts on Two Dates")
P("The most distinctive behaviour of the system is demonstrated by judging one "
  "application twice. A loan of Rs 1,80,000 with security taken is lawful when "
  "judged on 1 June 2024, because the collateral-free ceiling then in force "
  "was Rs 1,60,000 and the loan sat above it. The same facts judged on "
  "1 September 2026 produce a breach, because the ceiling had risen to "
  "Rs 2,00,000 and the loan now sits below it. Same conduct, opposite answers, "
  "and the certificate records which instrument decided each.", indent=True)
P("The registry can also be inspected as at any date. On 1 January 2018 only "
  "four of the fourteen instruments were in force, and no Kisan Credit Card "
  "eligibility rule existed in the registry at all. The system reports that "
  "rather than silently borrowing a rule that did not govern. This shows the "
  "extent of the registry, not a change in the law. The earlier Master "
  "Circular of July 2017 carries the same eligibility paragraph and is not "
  "encoded. Figure 6.2 shows the registry view.", indent=True)
FIG(ch, os.path.join(SHOT, "shot3_registry_2018.png"),
    "The Instrument Registry as at 1 January 2018, With Four of Fourteen "
    "Instruments in Force", width=5.9)

H("6.4  Tamper Detection")
P("A certificate is verified from the console, returning intact. One field of "
  "the stored record is then altered, changing the decision from review to "
  "approve, and verification is repeated. The verifier returns altered with a "
  "hash mismatch. Because each record's digest covers the previous record's, "
  "the alteration breaks the chain from that point forward and also "
  "invalidates the record's own signature.", indent=True)

H("6.5  The Farmer's Certificate")
P("The same assessment is then opened as the farmer would receive it: a "
  "phone-width page in his own language. Figure 6.3 shows the Tamil rendering, "
  "presented as three columns for reproduction here. The bank's reason appears "
  "in words, the rule is stated in plain language, the redressal channel is "
  "named, and a QR code allows an officer to verify the record. The citation "
  "KCC-MC/4 and the full circular number remain in English.", indent=True)
FIG(ch, os.path.join(SHOT, "shot2_farmer_tamil_3col.png"),
    "The Farmer's Certificate Rendered in Tamil at Phone Width", width=5.9)
P("The amber notice at the head of the page states that the translation has "
  "not been verified by a native speaker and that the English text is "
  "authoritative. That notice is shown in every non-English rendering. It is "
  "better to state the limitation than to let a farmer rely on an "
  "unchecked translation of a legal finding.", indent=True)
