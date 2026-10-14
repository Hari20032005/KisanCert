"""Part 2 (the website), Part 3 (reference)."""
from gl_common import *  # noqa: F401,F403
from gl_common import fx


def part3():
    s = []
    # ------------------------------------------------------------------ site map
    s += H1("The website at a glance")
    s.append(P("KisanCert serves two pages from one backend. The <b>caseworker console</b> at <font name='Mono'>/</font> has four tabs and is where an audit is run. "
               "The <b>farmer's certificate page</b> at <font name='Mono'>/certificate/&lt;n&gt;</font> is what the person the decision is about opens. "
               "Start the server with <font name='Mono'>python3 -m uvicorn src.api.main:app --port 8077</font> (or <font name='Mono'>./demo.sh serve</font>) and open "
               "<font name='Mono'>http://127.0.0.1:8077</font>.", "lead"))
    s += H2("The top bar (on every tab)")
    s += fig("c_header.png", 170, "Figure 6. The console's top bar: brand, the four tabs, and the theme button.")
    s.append(T([["Element", "What it is"],
                ["KisanCert — Entitlement-compliance auditor for agricultural credit", "The product name and its one-line description."],
                ["Audit  |  Evidence  |  Registry  |  Ledger", "The four tabs, explained one by one below. Audit is open by default. Evidence and Registry fetch their data when first opened."],
                ["◐ (the round button, far right)", "Switches between the light (green) and dark theme. The choice is remembered in the browser. The page also follows your device's own light/dark setting until you choose."]],
               [64, 110], bold_first=True))
    s += H3("The yellow banner (appears only when something is wrong)")
    s += Bl(["<b>“Authentication required”.</b> The server was started with API keys set. The page asks you to paste the secret part of a key (kept only for this browser session, never written to disk) and retries. Cancel it and requests keep failing.",
             "<b>“Rate limit exceeded”.</b> The server allows 60 requests a minute per caseworker (burst of 20). Wait a moment.",
             "<b>“Request failed: …”.</b> The server rejected something, for example a decision date that is not <font name='Mono'>YYYY-MM-DD</font>."])
    s += Callout("note", ["With no keys configured the service runs open and attributes every request to “anonymous”. That is what you will see in the audit log on a demo machine."])

    # ------------------------------------------------------------------ audit tab
    s += H1("Tab 1: Audit", hard=True)
    s.append(P("The tab is two cards side by side. On the left, <b>The decision under audit</b>: an application, what the lender did, and the ground it recorded. "
               "On the right, <b>Result</b>: the lawful outcome, the provision that settles it, and a signed certificate a reader can check. Click <b>Audit decision →</b> to run it. "
               "The right card starts with: “Pick a preset, or fill the form, then Audit decision.”", "lead"))
    s += H2("The six presets")
    s += fig("c_presets.png", 100, "Figure 7. The preset buttons. Each one fills the whole form with a known case. Click one, then Audit decision.")
    s.append(T([["Preset", "What it loads", "What you will see"],
                ["Tenant farmer + collateral", "Tenant farmer in Bihar, 0 acres, ₹1,20,000, <b>denied</b>, code <i>no_land_title</i>, collateral demanded, 9.5% charged", "<b>MANDATORY REVIEW</b> under KCC-MC/4, and two more breaches (collateral, interest rate). Ramesh's case"],
                ["Thin file, Karnataka", "Owner cultivator, 1.2 acres, Karnataka, credit score 410, denied, code <i>low_credit_score</i>", "<b>MANDATORY REVIEW</b> under KA-ADV: Karnataka told banks not to refuse on a score"],
                ["Genuine prior default", "Owner, 3 acres, Punjab, prior default = yes, denied, code <i>prior_default</i>", "<b>DENY</b> stands under PRUDENTIAL/repayment-capacity: a lawful refusal is left alone"],
                ["Same facts, judged in 2024", "Owner, 1.5 acres, Punjab, ₹1,80,000 loan, <b>approved</b>, collateral demanded, date 2024-06-01", "<b>APPROVE</b>, no breach (ceiling was ₹1,60,000). Press <i>Compare on another date</i> with 2026-09-01 and a breach appears"],
                ["Refusal in the bank's own words", "The Bihar tenant again, but the reason is the sentence <i>“Applicant could not furnish land ownership documents”</i>", "<b>MANDATORY REVIEW</b>: the classifier reads it as landholding. Ground tested says “read from free text by the classifier”, and an amber note explains it"],
                ["Before the registry's KCC rules (2018) (older screenshots show this button as “Before the KCC circular existed”)", "The Bihar tenant, <i>no_land_title</i>, date <b>2018-01-01</b>", "<b>DENY</b> stands, bound to PSL-16: the registry holds no KCC rule on that date (a 2017 circular had the same paragraph 4 but is not encoded). Press <i>Compare</i> with 2026-09-01 and the <i>outcome</i> flips"]],
               [34, 74, 66], bold_first=True))
    s.append(PageBreak())
    s += H2("The left card: every field")
    s += fig("c_form_tenant.png", 90, "Figure 8. The form, with the “Tenant farmer + collateral” preset loaded.", max_h_mm=235)
    s += H3("Applicant")
    s.append(T([["Field", "Choices", "What it means, and what uses it"],
                ["Occupation", "farmer, non_farmer", "Whether the applicant is a farmer at all. Non-farmers get no farm entitlement; the auditor must leave their decisions alone (the control group). <b>Rule base: eligibility.</b>"],
                ["Category", "owner_cultivator, tenant_farmer, oral_lessee, share_cropper, shg_member, jlg_member, none", "The categories in KCC Master Circular para 4. <i>tenant_farmer</i>, <i>oral_lessee</i> and <i>share_cropper</i> are the “landless” ones that rule V2 protects. <i>shg_member</i>/<i>jlg_member</i> belong to a self-help or joint-liability group. <b>Eligibility, V2.</b>"],
                ["Activity", "crop_production, animal_husbandry, fisheries, allied, none", "What the loan is for. The first four count as agriculture for priority-sector entitlement; the last three (all but crops) are “allied”, which changes the small-farmer test and the interest-subvention ceiling. <b>Entitlement, SMF, MISS.</b>"],
                ["Crop", "paddy, wheat, cotton, sugarcane, groundnut, pulses, maize, horticulture, none", "<b>Used only by the risk model.</b> The rule base records it, but no rule reads it."],
                ["Landholding (acres)", "a number", "Land held. Converted to hectares (÷ 2.47105) for the small/marginal test. <b>Not</b> a condition of KCC eligibility, which is the whole point. <b>SMF.</b>"],
                ["State", "28 States; Karnataka and Maharashtra are labelled “— credit-score advisory”", "Where the farmer is. Only Karnataka and Maharashtra have advisories against refusing on a credit score. Default Karnataka. <b>State overlay (V3).</b>"],
                ["KCC registered", "yes, no", "Whether the applicant already holds a Kisan Credit Card. Makes the loan a “KCC scheme loan”, a precondition of <b>interest subvention only</b>, not of priority-sector entitlement."],
                ["Prior default", "no, yes", "Whether the applicant defaulted before. A genuine default is a lawful reason to refuse. <b>Prudential grounds.</b>"]],
               [32, 48, 94], bold_first=True))
    s += H3("Loan")
    s.append(T([["Field", "What it means, and what uses it"],
                ["Amount (₹)", "The loan requested. Compared with the collateral-free ceiling (V1), the interest-subvention ceiling, and used in debt-to-income."],
                ["Credit score", "The bureau score (CIBIL-style, 300–900). Below 600 is the lender's own cutoff. Used by the risk model, the ground check, and the retail fallback rule."],
                ["Annual income (₹)", "Yearly income. The denominator of debt-to-income."],
                ["Existing EMI (₹/mo)", "Monthly instalments the applicant already pays. Used in debt-to-income: (EMI × 12 + 10% of the loan) ÷ income. Above 0.60 counts as a prudential ground."],
                ["Collateral demanded", "Did the bank ask for security? On a loan at or below the ceiling this is breach V1 <b>whether or not the loan is approved</b>."],
                ["Rate charged (%)", "Interest charged. Above 7% on a subvention-eligible loan is breach V4."],
                ["Repaid on time", "Whether the borrower repays on time. Decides whether the effective rate is 4% (with the 3% prompt-repayment incentive) or 7%."]],
               [34, 140], bold_first=True))
    s += H3("What the lender did")
    s.append(T([["Field", "What it means"],
                ["Decision", "<b>approve</b> or <b>deny</b>: the lender's own decision. Leave it on “(let the bundled model decide)” and the risk model stands in for the lender, and the result says so."],
                ["Recorded reason code", "The reason the lender recorded for a refusal. <b>Pick one of the sixteen codes from the drop-down suggestions, or type the bank's own words.</b> It is a suggestion list, not a closed list: typing a sentence is how you reach the free-text classifier. <b>Leave it empty</b> to see what the auditor does without one (it falls back to the risk model, and says so)."],
                ["Decision date", "<b>The rules are applied as they stood on this day.</b> It must be a real date. This one field drives the whole dated registry."]],
               [34, 140], bold_first=True))
    s += H3("The two buttons")
    s += Bl(["<b>Audit decision →</b>: runs the audit, issues a certificate and fills the right-hand card.",
             "<b>Compare on another date</b>: asks for a second date (it suggests 2024-06-01, or 2026-09-01 if you are already on 2024-06-01), re-runs <i>the identical facts</i> on both dates and adds a comparison table. "
             "It issues two certificates (the second is tagged <font name='Mono'>-B</font>)."])

    # ------------------------------------------------------------------ result anatomy
    s += H2("The right card: reading a result")
    s.append(P("A result is built in a fixed order, from “what happened” to “the proof”. The previous version put fourteen items in one flat list with a badge on each; this one gives "
               "the verdict and the deciding provision their own weight. Here is Ramesh's result, piece by piece."))
    s += H3("1  The verdict")
    s += fig("c_verdict_blocked.png", 150, "Figure 9. A blocked refusal.")
    s.append(T([["You see", "It means"],
                ["<b>APPROVE</b> (green)", "The lender approved, and the auditor leaves it alone. Any breach found alongside is still listed."],
                ["<b>DENY</b> (red)", "The lender refused and the refusal <b>stands</b>: the rules do not forbid refusing on this ground. This is <i>not</i> a finding that the bank was right."],
                ["<b>MANDATORY REVIEW</b> (amber)", "The refusal rested on a forbidden ground, so it was <b>blocked before issuance</b> and sent to a human. The white strip underneath says so and names the clause."],
                ["“The lender decided deny — the lender's own decision.”", "You supplied the decision. If you left it blank it reads “simulated by the bundled risk model”."]],
               [56, 118], zebra=False))
    s += H3("2  The provision that settles it")
    s += fig("c_provision.png", 150, "Figure 10. The controlling provision: the clause, the real circular behind it, and the date it was applied.")
    s += Bl(["<b>The clause code</b> (<font name='Mono'>KCC-MC/4</font>) is the instrument tag, a slash, and a paragraph or rule name: Master Circular, paragraph 4. Where the project never verified a paragraph number it says so in the name, for example <font name='Mono'>KCC-D26/eligibility</font>.",
             "<b>The citation</b> below it is the real circular: its title, RBI circular number and file number. This is what a grievance officer looks up.",
             "<b>“applied as at 2026-09-01”</b> is the date whose law was used.",
             "<b>A coloured mark</b> appears next to the clause only when the provision is <i>not</i> an ordinary binding RBI direction (see next table). Binding is the silent default."])
    s.append(T([["Mark", "Meaning"],
                ["STATE ADVISORY", "A State government letter or direction, not an RBI rule. Lower legal weight. Shown for KA-ADV and MH-ADV."],
                ["LENDER POLICY", "The lender's own credit policy (PRUDENTIAL, RETAIL). No statute is cited."],
                ["NONE", "Nothing in the registry was in force on that date (REGISTRY/no-instrument-in-force). The record says so instead of borrowing a rule."],
                ["· date approximate", "The instrument's issue date was never independently verified (the two State advisories). Carried onto every certificate that cites them."],
                ["· outside the registry's date range", "The decision date is outside the dates the registry covers."]],
               [48, 126], mono_cols=(0,)))
    s += H3("3  The facts grid")
    s += fig("c_facts.png", 160, "Figure 11. The six facts. Their labels are the same on every result.")
    s.append(T([["Label", "What it shows"],
                ["Ground tested", "The ground that was checked against the rules (<font name='Mono'>landholding</font>), and where it came from: <b>“lender's recorded code”</b>, <b>“read from free text by the classifier”</b> (the lender wrote words, not a code) or <b>“inferred from the model”</b> (the lender recorded nothing)."],
                ["Test applied", "In words, the test the controlling provision applied. For KCC-MC/4: the category is covered by the scheme, and landholding is not a condition."],
                ["Observed", "The value the test looked at. It can be a number, a number <i>against</i> a threshold, with a <b>margin</b> (how far past the line), or a land figure such as “0.0 acres”. Example: <font name='Mono'>120000 against 200000 · margin 80000</font> means the loan is ₹80,000 under the ₹2,00,000 collateral-free ceiling."],
                ["Priority sector", "<b>Entitled</b> or <b>Not entitled</b> to priority-sector classification, plus “· 4% effective” where the loan qualifies for interest subvention (4% with prompt repayment, otherwise 7%)."],
                ["Small / marginal", "<b>marginal</b> (up to 1 ha), <b>small</b> (1–2 ha), “yes — landless or allied-activity route”, or <b>no</b>, followed by the area in hectares."],
                ["Redressal", "Where the farmer can take the certificate. Always the RBI Ombudsman under the Reserve Bank - Integrated Ombudsman Scheme, 2026; some provisions add a second forum. It names a channel and promises nothing."]],
               [32, 142], bold_first=True))
    s += H3("4  Breaches")
    s += fig("c_breaches.png", 160, "Figure 12. Every breach that holds, each with its clause and a plain description.")
    s.append(P("Only shown when there are breaches. It lists <b>all</b> of them, not just the one that controls the outcome: here, the collateral demand (V1), the refusal on landholding (V2) and the interest rate (V4). "
               "A pricing or collateral breach is reported even on an approval."))
    s += H3("5  Derivation")
    s += fig("c_derivation.png", 160, "Figure 13. The “Derivation” fold, opened. Click the line to open or close it.")
    s.append(P("“Derivation — 7 facts established” lists the conclusions the rule base reached, so a reviewer can see <i>how</i> it got there. The possible atoms are:"))
    s.append(T([["Atom", "Meaning"],
                ["kcc_eligible", "A farmer in one of the six para-4 categories"],
                ["kcc_scheme_loan", "Eligible <i>and</i> holds a KCC (needed for interest subvention)"],
                ["psl_entitled", "Eligible and in an agricultural activity: priority-sector farm credit"],
                ["collateral_free", "Eligible and the loan is at or below the collateral-free ceiling for that date"],
                ["subvention_eligible", "Entitled, KCC loan, a scheme year in force, and under the MISS ceiling"],
                ["marginal_farmer / small_farmer", "Up to 1 hectare / over 1 up to 2 hectares"],
                ["small_or_marginal", "Marginal, small, a landless category within 2 hectares, or an allied loan up to ₹2,50,000"],
                ["bad_repayment_capacity", "Prior default, or debt-to-income above 0.60: the lender's prudential ground"]],
               [48, 126], mono_cols=(0,)))
    s += H3("6  The amber flags (only when they apply)")
    s.append(P("<b>“The recorded ground is not borne out by the application.”</b> The Layer-1 file-check failed: the stated reason contradicts the applicant's own data. It is "
               "reported, <b>never treated as unlawful on its own</b>: the lender may know something the record does not carry."))
    s += fig("c_flag_unsupported.png", 160, "Figure 14. The “not borne out” flag. Here the bank recorded a prior default against an applicant whose prior_default is 0.")
    s.append(P("<b>“The lender recorded its reason as free text, not as a code.”</b> Shown when the text classifier read the ground out of the lender's words. It says the classifier acted only because it "
               "cleared its confidence floor, that the lender did not record this category, and that below the floor the classifier abstains and the text passes through unchanged."))
    s += fig("c_flag_freetext.png", 160, "Figure 15. The free-text note, from the “Refusal in the bank's own words” preset.")
    s.append(P("<b>“No reason code was supplied, so the ground was read off the risk model… 74%”.</b> Shown only when the ground came from model attribution, that is, when the lender recorded nothing at all. It repeats the measured fact that "
               "such a ground matches the lender's recorded reason about 74% of the time, and that this flatters the fallback."))
    s += fig("c_flag_nocode.png", 160, "Figure 16. The fallback warning, from the “Thin file, Karnataka” preset with the reason code emptied.")
    s += H3("7  Identical facts, two dates (after “Compare on another date”)")
    s += fig("c_compare.png", 150, "Figure 17. The comparison table for “Before the registry's KCC rules (2018)” against 2026-09-01.")
    s.append(P("Four rows: <b>Lawful outcome</b>, <b>Controlling clause</b>, <b>Collateral-free</b> and <b>Breaches</b>, with one column per date. The footer says it all: <i>“Nothing about the application changed. "
               "Only the day it is judged on.”</i>"))
    s += H3("8  The certificate card")
    s += fig("c_cert.png", 160, "Figure 18. The certificate as issued, with its two buttons.")
    s += Bl(["<b>“Compliance certificate #N”</b> is the certificate's sequence number in the ledger; <b>key legacy</b> is the id of the signing key. It reads “legacy” here because the key file on the machine used for the screenshots predates the dated key registry, which adopts such a key under that name (see Layer 4); a fresh install shows a 12-character id.",
             "The box is the certificate as JSON: <font name='Mono'>seq</font>, <font name='Mono'>app_id</font>, <font name='Mono'>issued_at</font>, the whole <font name='Mono'>payload</font>, and the chain fields <font name='Mono'>prev_hash</font>, <font name='Mono'>hash</font> and <font name='Mono'>signature</font>, shortened to 20 characters followed by an ellipsis here (the real values are 64 and 128 hex characters). Long lines wrap, so nothing runs off the edge.",
             "<b>Verify</b>: sends the certificate to the server, which checks it against the ledger's key registry (never against the key printed on the certificate) and prints the verdict.",
             "<b>Tamper test — flip the decision</b>: changes the decision in a copy (approve ↔ deny) and verifies that. It is the live proof that altering one word is detected."])
    s += fig("c_verify_ok.png", 150, "Figure 19. Verify on an untouched certificate: the flagship tenant-farmer case, which used to be called Altered.")
    s += fig("c_verify_tampered.png", 150, "Figure 20. After the tamper test: the same record with one field changed.")
    s.append(T([["Message", "Colour", "Means"],
                ["Valid — the record has not been altered since issue.", "green", "Hash and signature both check out, under a key the verifier trusts"],
                ["Altered — hash mismatch — certificate contents were altered", "red", "The contents no longer match the hash"],
                ["Unverified — the contents match the hash, but no key this verifier trusts verifies the signature…", "amber", "Neither integrity nor origin is established. It may be a genuine record whose key is missing, or a forgery: anyone who edits a record can recompute its hash"]],
               [84, 18, 72]))
    s += Callout("bug", ["<b>This used to be wrong.</b> The first edition of this guide found that Verify reported <b>Altered</b> on an untouched certificate for the flagship case and two other runs, "
                         "because a whole-number decimal in the payload (<font name='Mono'>landholding_hectares: 0.0</font>) became <font name='Mono'>0</font> when the browser re-serialised it, "
                         "so the recomputed hash differed. The canonical encoding now folds whole-number decimals, so it no longer depends on which language wrote the certificate "
                         "(commit 25d61e2). Figure 19 is that very case, now reading Valid. The ledger-wide check and the farmer's page verify on the server from the stored text, so the browser's rewrite never touched them. "
                         "The same change would have made a ledger written before it fail those checks; the verifier now accepts the original encoding too (see Layer 4)."], "FOUND AND FIXED")

    s += H2("More results worth seeing")
    s.append(P("<b>A lawful refusal that stands.</b> The “Genuine prior default” preset. The provision is the lender's own policy, marked <b>LENDER POLICY</b>, and the verdict is DENY in red with no “blocked” strip."))
    s += fig("c_provision_lender.png", 150, "Figure 21. A prudential refusal: the provision is the lender's policy, not a statute.")
    s.append(P("<b>The classifier at work, and when it stays silent.</b> With the free-text preset the classifier reads the sentence and the refusal is blocked; typing <i>patta not available</i> instead makes it abstain, "
               "so the refusal stands and the ground is the text itself, still labelled “lender's recorded code”:"))
    s += fig("c_facts_patta.png", 160, "Figure 22. “patta not available”: the classifier ranks it landholding at 0.987, below the 0.99 floor, so it abstains. Ground tested shows the bank's own words.")
    s.append(P("<b>When the classifier does act</b> (the preset “Refusal in the bank's own words”), the screen now says so: Ground tested reads <b>“read from free text by the classifier”</b>, and the amber note in Figure 15 appears. "
               "The first edition of this guide found the console calling this “inferred from the model” and showing the risk-model warning, because it tested only whether the ground was <i>inferred</i>, which is true of both sources. "
               "The certificate was always right (<font name='Mono'>ground_source = classified_from_text</font>); the console now reads that field and tells the two apart (commit 25d61e2)."))
    s += fig("c_facts_freetext.png", 160, "Figure 23. Ground tested for the free-text preset. It now reads “read from free text by the classifier”.")

    # ------------------------------------------------------------------ evidence tab
    s += H1("Tab 2: Evidence", hard=True)
    s.append(P("This tab is the project's argument in one screen: <b>why the system exists</b>, then <b>what the test data is made of</b>.", "lead"))
    s += fig("c_evidence_gradient.png", 165, "Figure 24. Card 1, “Why this system exists”. NSS 77th round, Statement 5.8.", max_h_mm=200)
    s += H3("Card 1: Why this system exists")
    s += Bl(["<b>The legend.</b> Green = <i>Institutional</i> (banks, cooperatives, self-help groups). Orange = <i>Non-institutional</i>, with moneylenders shown at the right of each row.",
             "<b>The bars.</b> One row per size of landholding in hectares, from “&lt;0.01” (effectively landless) to “10.00+”. The green share is the part of a household's outstanding loans that came from institutions. The first and the “4.01-10.00” rows are bold: the two ends of the 52-point gap.",
             "<b>The green callout.</b> States the finding in words: 28.0% at the bottom, 80.5% at 4 to 10 hectares, rising steadily across every class, opposite to the 10%-of-ANBC sub-target set for small and marginal farmers.",
             "<b>“Show the numbers as a table”</b> opens the exact figures:"])
    s.append(T([["Column", "Meaning"],
                ["Size class (ha)", "Hectares of land held by the household"],
                ["Institutional / Non-institutional", "Shares of outstanding loan amount, from banks etc. versus everyone else"],
                ["Moneylenders", "Agricultural plus professional moneylenders: a part of non-institutional credit"],
                ["Mean loan (₹)", "Average outstanding loan per household that has one"],
                ["Indebted", "Share of households with any outstanding loan"],
                ["Monthly income (₹)", "Average total monthly household income"]],
               [48, 126], bold_first=True))
    s.append(P("Below the table, a small grey line lists the sources: <b>S1</b> the NSS report (58,035 households), <b>S2</b> the Agriculture Census (146.45 million holdings) and <b>S3</b> UCI German Credit (1,000 files)."))
    s += fig("c_evidence_calib.png", 165, "Figure 25. Card 2, “What the corpus is drawn from”.", max_h_mm=170)
    s += H3("Card 2: What the corpus is drawn from")
    s.append(P("A table of nine rows, one per field of the generated applicants, with four columns: <b>Field</b>, <b>Source</b> (the NSS statement), <b>Value</b>, <b>Status</b>."))
    s.append(T([["Status pill", "Colour", "Meaning"],
                ["drawn", "green", "Sampled from a published table"],
                ["independent check", "green", "Not used to build the corpus; used to check it (the Agriculture Census, at the 2-hectare line)"],
                ["modelled", "amber", "No source reports it, so it was modelled (credit score, lender decision, reason code). The credit score's one free parameter is fitted to a real measured quantity"]],
               [36, 20, 118], bold_first=True))

    # ------------------------------------------------------------------ registry tab
    s += H1("Tab 3: Registry", hard=True)
    s.append(P("Where the project's temporal idea becomes visible: <b>pick a day, and see which law was in force.</b>", "lead"))
    s += fig("c_registry_now.png", 170, "Figure 26. Card 1, “Instruments in force”, on 2026-09-01.", max_h_mm=215)
    s += H3("Card 1: Instruments in force")
    s += Bl(["<b>The date box and four buttons.</b> Type or pick any date; the buttons jump to <b>2018</b> (1 Jan 2018), <b>Jun 2024</b>, <b>Jun 2025</b> and <b>Jun 2027</b> (1 June of that year). Changing the date refreshes everything below.",
             "<b>The seven-line list</b> (kcc eligibility, psl farm credit, psl smf, collateral free, collateral breach, subvention, rate breach) shows <i>which version of each rule family governs</i> on that date. On 2026-09-01 the list reads KCC-MC/4, PSL-25/9.1(A)(v), PSL-25/9.4, COLL-24 … With 2018 pressed it shrinks to four lines, all PSL-16 or COLL-10, and there is no kcc eligibility line at all.",
             "<b>The table</b>: <b>Tag</b>; <b>Instrument</b> (the real circular); <b>In force from</b>; <b>Until</b> (a dash means still open); <b>Weight</b> (binding is silent, State advisory and Lender policy and None are marked); and <b>On &lt;date&gt;</b>, which says <b>in force</b> in green or <b>not in force</b> in grey with the whole row faded.",
             "REGISTRY and LENDER appear in every list: they are not law, but the engine needs them so that every outcome resolves to a named basis."])
    s += fig("c_registry_2018.png", 170, "Figure 27. The same card with “2018” pressed. Only PSL-16 and COLL-10 are rules; there is no KCC eligibility rule yet.", max_h_mm=215)
    s.append(P("If no rule family had anything in force on the date, a yellow note appears instead of the list: <i>“A decision taken that day resolves to REGISTRY/no-instrument-in-force — the record says so rather than borrowing a provision that did not govern it.”</i>"))
    s += fig("c_keys.png", 165, "Figure 28. Card 2, “Issuing keys”.", max_h_mm=100)
    s += H3("Card 2: Issuing keys")
    s.append(P("A certificate is checked years later by someone who was not there, so the signing keys are dated just like the instruments. Columns: <b>Key</b> (a 12-character id, or <i>legacy</i> for a key that predates the registry; “←” marks the one signing now), "
               "<b>Status</b> (green <i>active</i>, amber <i>superseded</i> after a routine rotation, red <i>revoked</i>), <b>Valid from</b>, <b>Until</b>, and <b>Reason</b> (why a key was superseded or revoked)."))

    # ------------------------------------------------------------------ ledger tab
    s += H1("Tab 4: Ledger")
    s.append(P("The accountability tab. Two cards: one proves the certificate record is intact, the other shows who has been using the system.", "lead"))
    s += fig("c_ledger_chain.png", 165, "Figure 29. Card 1, “Certificate chain”, after pressing Verify the whole chain.", max_h_mm=100)
    s += H3("Card 1: Certificate chain")
    s += Bl(["<b>Verify the whole chain</b> walks every certificate: each must link to the one before, each hash must match its contents, each signature must verify. It cannot notice records that were cut off the end of the ledger, or re-issued under the same number by whoever keeps it (see Layer 4).",
             "<b>CHAIN INTACT</b> (green): “N certificates, every link verified, every record's contents still match its hash.” Below it, <b>Signed under</b> lists the keys seen, with their status mark.",
             "<b>CHAIN BROKEN</b> (red): lists each problem, such as “seq 7: broken chain link”. Amber notes may add that a key was revoked or that some records predate the key registry. A count of records “that cannot be attributed to an issuer” means <b>unverified</b>: their hashes and links hold, but no key this ledger holds verifies the signature, so they are not shown to be unaltered."])
    s += fig("c_ledger_log.png", 165, "Figure 30. Card 2, “Who asked what”, after pressing Load audit log.", max_h_mm=200)
    s += H3("Card 2: Who asked what")
    s.append(T([["Column", "Meaning"],
                ["At", "UTC time of the request"],
                ["Caseworker", "The person the API key belongs to. “anonymous” when no keys are configured"],
                ["Application", "The application id (the console makes ids like KCC-UI-&lt;timestamp&gt;; a comparison's second run ends in -B)"],
                ["Judged as at", "The decision date whose law was applied"],
                ["Outcome", "approve, deny or mandatory review. A <b>gated</b> pill means a refusal was blocked"],
                ["Provision", "The controlling clause"],
                ["Cert", "The certificate number issued"]],
               [34, 140], bold_first=True))
    s.append(P("It shows the latest 50 entries. If nothing has been audited yet it says “Nothing recorded yet. Run an audit.”"))
    s += H3("The dark theme")
    s += fig("c_dark.png", 165, "Figure 31. The same console after pressing ◐. (The dark theme here is the page's own palette, not an inverted copy.)", max_h_mm=120)

    # ------------------------------------------------------------------ farmer page
    s += H1("The farmer's certificate page", hard=True)
    s.append(P("Open <font name='Mono'>/certificate/&lt;n&gt;</font> (for example <font name='Mono'>/certificate/1</font>). It is public: no key needed. "
               "Everything on it is built from certificate number <i>n</i>, in the language chosen at the top. One printable page, large type for a phone held outdoors.", "lead"))
    s += Callout("note", ["If the server has just started, <font name='Mono'>/certificate/1</font> says <i>“No certificate numbered 1.”</i> That is correct: the ledger starts empty. Run any audit in the console, then reload."])
    s += side_by_side([("f_en_recorded.png", (0.0, 0.362)), ("f_ta.png", (0.0, 0.402))], [68, 68],
                      "Figure 32. Top of the page for the same certificate, in English (left) and Tamil (right). The Tamil page carries an extra yellow notice at the very top.")
    s += H2("Block by block")
    s.append(T([["Block (top to bottom)", "What it says", "Where it comes from"],
                ["Header: seed icon, <b>KisanCert</b>, “Compliance certificate”, language buttons", "The product, in the chosen language. Buttons: English, Hindi, Kannada, Marathi and Tamil, each written in its own script. The choice is remembered in the browser and in the address (<font name='Mono'>?lang=ta</font>)", "explanations.LANGUAGES"],
                ["Yellow notice (non-English only)", "“This translation has not been checked by a language expert. The English text is authoritative.”", "UNVERIFIED_NOTICE"],
                ["The verdict box (icon + headline + sentence)", "<b>Green shield</b> “The bank's refusal was stopped”; <b>red stop sign</b> “The bank's refusal stands” (with “That does not mean the bank was right”); <b>green tick</b> “The loan was approved”", "OUTCOMES"],
                ["<b>Certificate number</b> and <b>Decision date</b>", "The ledger number and the day the law was applied for", "certificate"],
                ["<b>The reason the bank recorded</b>", "The bank's reason in plain words in quotation marks: from the 16 known codes, or <b>the bank's own sentence verbatim</b> if the classifier read it. Underneath: “The bank wrote this as: <code>no_land_title</code>”, or, for a classified reason, the note that this was an automated reading that may be wrong. A flag adds “This reason is not supported by your own application” when the file contradicts it", "GROUND_LABELS, GROUND_SOURCE_NOTES"],
                ["<b>What the rule says</b>", "One or two plain sentences on the controlling provision (for KCC-MC/4: the scheme covers tenant farmers, oral lessees and share croppers by name; no land in your name is not a lawful reason to refuse)", "CLAUSE_MEANING_BY_SUFFIX"],
                ["<b>Rule breaches found</b>", "Each breach in plain words with its clause code underneath (collateral, interest rate, the refusal itself)", "BREACH_MEANING_BY_SUFFIX"],
                ["<b>Where to take this</b> (green)", "The redressal channel: the RBI Ombudsman under the Reserve Bank - Integrated Ombudsman Scheme, 2026, and where relevant the DLCC, SLBC, NABARD cell or the lending bank's nodal officer. It names a place to go; it does not promise an outcome", "gate"],
                ["<b>Official rule reference (keep in English)</b> (dashed)", "Clause code, the full circular title and number, and “Law applied as at …”. <b>Never translated</b>, so an officer can look it up", "payload"],
                ["<b>Scan to check this certificate is genuine</b>", "A QR code to this very page, and a badge: <b>Verified — not altered</b> (green) or <b>Could not be verified</b> (red), with the address printed beside it for anyone who cannot scan. The server decides the badge, against its own key registry", "/api/qr, server-side verification"],
                ["<b>Print</b> button", "Prints the page. The language bar and button are hidden on paper", "browser"],
                ["Small grey paragraph at the foot", "“This certificate shows that this record has not been changed since it was issued. It does not prove that the facts the bank entered were correct.”", "UI.not_proof"]],
               [48, 88, 38], bold_first=True))
    s += H2("Two more views: a classified reason, and Hindi")
    s += side_by_side([("f_en_classified.png", (0.186, 0.334)), ("f_hi.png", (0.0, 0.386))], [64, 64],
                      "Figure 33 (left). The ground block for a classified reason: the bank's own words in quotation marks, then the caution that the category is an automated reading. "
                      "Figure 34 (right). The same certificate in Hindi.")
    s += Callout("limit", ["A few small phrases on the farmer's page are hard-coded in English and are not translated: <i>“The bank wrote this as:”</i>, <i>“This reason is not supported by your own application”</i>, "
                           "<i>“Verified — not altered”</i> / <i>“Could not be verified”</i>, and <i>“Law applied as at”</i>. You can see “The bank wrote this as: no_land_title” in English inside the Tamil page above."])
    return s


def part4():
    s = []
    # ------------------------------------------------------------------ glossary
    s += H1("Glossary")
    s.append(P("Every term the project, the code or the website uses, in plain words. Bold terms are the ones that appear on screen.", "lead"))
    G = [
        ("Abstain", "When the classifier says nothing, because it is not sure enough or the reason is outside what the rules test. The text then passes through unchanged."),
        ("Acre / hectare", "Units of land. 1 hectare = 10,000 m² = 2.47105 acres. The RBI's rules use hectares; farmers use acres."),
        ("Active (key)", "The signing key in use right now. Others are superseded or revoked."),
        ("Adverse-action reason code", "The code a lender records when it refuses an application, saying why."),
        ("ANBC", "Adjusted Net Bank Credit: the base on which banks' priority-sector targets are measured. 10% of it is the sub-target for small and marginal farmers."),
        ("<b>APPROVE</b>", "The lender approved; the auditor leaves it alone."),
        ("AUC", "A 0.5–1.0 score for how well a model ranks risky borrowers above safe ones. The risk model's 0.82 on German Credit is one favourable split of 1970s German data."),
        ("<b>Altered</b>", "A certificate's contents no longer match its hash: it was edited after issue. A finding about the bytes."),
        ("<b>Binding</b>", "An RBI direction. Outranks a State advisory, which outranks lender policy."),
        ("Breach", "A rule that was broken. A case can have several. They are all listed even when only one controls."),
        ("CIBIL", "India's best-known credit bureau; a CIBIL score is the credit score. Karnataka and Maharashtra told banks not to refuse farm loans on it."),
        ("<b>Category</b>", "The farmer type in KCC Master Circular para 4: owner cultivator, tenant farmer, oral lessee, share cropper, SHG member, JLG member."),
        ("Certificate", "The signed, hash-chained record of one audit."),
        ("<b>Citation</b>", "The full real circular behind a provision: title, RBI circular number, file number."),
        ("Clause", "One provision, named as <font name='Mono'>TAG/paragraph</font>, for example KCC-MC/4. 24 are registered."),
        ("classified_from_text", "A ground source: the lender wrote free text and the classifier read a ground from it above the floor. Always marked inferred."),
        ("<b>Collateral</b>", "Security a borrower pledges. Loans up to ₹2,00,000 (since 1 Jan 2025) are collateral-free; demanding it is a breach."),
        ("Confidence floor", "The probability (0.99 in the shipped model) below which the classifier abstains. An operating point chosen from held-out data, not a calibrated probability."),
        ("<b>Controlling clause</b>", "The single provision that settles a decision when several apply."),
        ("Corpus", "The 5,000 generated applications used for evaluation. Calibrated to real survey data."),
        ("Credit score", "A number (300–900) from a credit bureau. 600 is the lender's own cutoff in this project."),
        ("DLCC", "District Level Consultative Committee: a district forum of banks and officials. One redressal channel."),
        ("DTI (debt-to-income)", "(existing EMI × 12 + 10% of the new loan) ÷ annual income. Above 0.60 is the lender's prudential limit (not statutory)."),
        ("<b>Decision date</b>", "The day the lender decided. The rules are applied as they stood that day."),
        ("<b>DENY</b>", "The lender refused and the refusal stands: the rules do not forbid that ground."),
        ("<b>Derivation</b>", "The list of conclusions the rule base reached in a case."),
        ("Ed25519", "A modern digital-signature scheme. A certificate's signature is made with a private key and checked with a 32-byte public key."),
        ("<b>Entitled</b>", "Eligible for priority-sector farm-credit treatment. Not an unconditional right to be lent to."),
        ("EMI", "Equated monthly instalment: what a borrower pays each month on loans."),
        ("Gate / <b>gated</b>", "Layer 3. Gated means a refusal was blocked. It can stop a refusal but never create one: a design invariant."),
        ("Golden case", "One of 22 test cases hand-written from the circular text, independent of the generator."),
        ("<b>Ground</b>", "The reason for a refusal, put in a standard form the rules can reason about. Seven are known; two are tested by a blocking rule."),
        ("ground_inferred / ground_source", "Certificate fields: was the ground the lender's own recorded reason, or a guess, and from what source."),
        ("Hash", "A fingerprint of data that changes completely if the data changes at all. SHA-256 here."),
        ("<b>Instrument</b>", "A real circular or direction in the registry, with its dates in force."),
        ("<b>Intact</b>", "Contents match the hash and the signature verifies."),
        ("Interest subvention", "A government subsidy that lets banks lend short-term KCC loans at 7%. See MISS."),
        ("KA-ADV / MH-ADV", "The Karnataka and Maharashtra State advisories against using credit scores for farm loans. Marked STATE ADVISORY."),
        ("KCC", "Kisan Credit Card: the scheme through which banks lend to farmers."),
        ("KCC Master Circular", "RBI/2018-19/10, 4 July 2018. Para 4 lists who is eligible, including tenant farmers."),
        ("Land records (patta, chitta, adangal, pahani, RTC, 7/12, khatauni, jamabandi, record of rights)", "The documents that evidence who owns or cultivates land in different States (Tamil Nadu, Karnataka, Maharashtra, north India). A bank refusing for want of one is a landholding ground. An encumbrance certificate is different: it shows registered charges, which is security diligence."),
        ("Landless category", "tenant_farmer, oral_lessee, share_cropper. Rule V2 protects them."),
        ("Ledger", "The hash-chained, signed database of certificates (SQLite). The program only appends to it; nothing stops its keeper truncating it."),
        ("<b>Lender policy</b>", "The lender's own rules, not law. Used for prudential refusals."),
        ("<b>MANDATORY REVIEW</b>", "A refusal that was blocked and sent to a human."),
        ("MISS", "Modified Interest Subvention Scheme. Yearly: 7% concessional rate, 3% prompt-repayment incentive, effective 4%."),
        ("NABARD", "The National Bank for Agriculture and Rural Development. Its grievance cell is a redressal channel."),
        ("NOC", "No-objection certificate: a document some cooperatives demand. Not a <i>reason</i>, so a reason-based auditor cannot see it (case R8)."),
        ("NSS 77th round", "A 2019 Government of India survey of 58,035 rural households."),
        ("Ombudsman / RB-IOS", "The Reserve Bank - Integrated Ombudsman Scheme, 2026 (cms.rbi.org.in): where complaints against banks go. It replaced the 2021 scheme on 1 July 2026. The system names it, never promises an outcome."),
        ("PACS", "Primary Agricultural Credit Society: the village-level cooperative lender."),
        ("Priority-sector lending (PSL)", "RBI rules directing banks to lend a share of credit to sectors such as agriculture."),
        ("PRI", "Prompt repayment incentive: 3% off the interest for on-time repayment."),
        ("Prolog", "A logic-programming language. The rule base is written in it (SWI-Prolog)."),
        ("<b>Provision</b>", "A specific rule of an instrument that decides the case."),
        ("<b>Registry</b>", "The dated list of instruments."),
        ("<b>Revoked</b>", "A signing key marked untrustworthy. Certificates it signed still verify, with a warning."),
        ("Rule family", "The successive versions of one rule. Seven exist."),
        ("SHAP", "A method that splits one prediction into how much each input pushed it up or down."),
        ("SLBC", "State Level Bankers' Committee. Karnataka's and Maharashtra's advisories were addressed to it."),
        ("SMF", "Small and marginal farmer: up to 2 hectares (1 ha marginal, 1–2 ha small)."),
        ("State advisory", "A State government instruction to banks. Lower weight than an RBI direction."),
        ("Stands", "The refusal is not forbidden by the rules. Not the same as being right."),
        ("<b>Superseded</b>", "A signing key closed by routine rotation. Not a compromise."),
        ("TF-IDF", "A way to turn text into numbers by counting pieces of words and weighting rare ones more."),
        ("TRL", "Technology readiness level. The project says it is at TRL 4: validated in the lab, not yet on real bank records."),
        ("<b>Unattributable</b>", "The verdict name for UNVERIFIED: the contents match the hash, but no key the verifier trusts verifies the signature. Read it as “unverified”, not as “nothing was altered”."),
        ("<b>Weight</b>", "How strong a provision's authority is: binding, state advisory, lender policy or none."),
        ("XGBoost", "The tree-based model used as the stand-in risk engine."),
        ("Legacy encoding", "The way records were hashed before commit 25d61e2, which wrote a whole-number decimal as <font name='Mono'>0.0</font>. The verifier still recognises it, so old ledgers verify; nothing is signed that way now."),
        ("Canonical JSON", "A fixed way of writing a record as text (keys sorted, no spaces, whole-number decimals written as integers) so the same data always gives the same bytes, and so the same hash, in any language."),
        ("Design invariant", "A property that holds because of how the code is built, not because of a measurement. “No code path turns an approval into a refusal” is one. Counts like 665/665 only check it."),
        ("Exhaustive grid (plunit)", "A test that tries every combination of a stated, finite set of boundary values (537,600 of them) with SWI-Prolog's own test library. Complete over that abstraction, not over all inputs."),
        ("Hypothesis / property test", "A test that states a rule (“the gate never turns an approval into a refusal”) and lets a library try thousands of generated cases to break it. Randomised, not a proof."),
        ("Lock", "A guard that lets one thread at a time through a piece of code. Two exist: one around every Prolog call and one around ledger issuance."),
        ("Mutant / mutation test", "A copy of the rules edited the way a careless change would be. If no test fails on it, a boundary is unguarded. The boundary suite kills all 33 mutants."),
        ("Operating point", "A setting picked because of what it trades off, rather than a probability that is correct. The classifier's 0.99 floor is one."),
        ("Pinned key", "A public key the reader obtained separately and supplies to the verifier (<font name='Mono'>?pinned_pubkey=</font>). It is the reader's own trust anchor; the key printed on a certificate is never used."),
        ("Trust anchor", "The key (or authority) a verifier believes before it checks anything. A certificate cannot be its own: a forger signs with their own key and prints it on the forgery."),
        ("<b>Unverified</b>", "What the verifier says when no key it trusts verifies the signature. A genuine record with a missing key and a forgery look the same here."),
    ]
    import re
    G.sort(key=lambda t: re.sub(r"<[^>]+>", "", t[0]).lower())
    rows = [["Term", "Plain meaning"]] + [[a, b] for a, b in G]
    s.append(T(rows, [44, 130], bold_first=True))

    # ------------------------------------------------------------------ gaps
    s += H1("What the system cannot do, and problems found")
    s.append(P("The project's own documents are unusually blunt about limits, and this guide follows suit. First what the project itself records, then the problems found by running it, and what became of each.", "lead"))
    s += H2("Limits the project states itself")
    s += Nl(["<b>A bank can defeat it by recording a different reason.</b> It audits what the bank <i>says</i>, not what the bank <i>did</i>. Refuse Ramesh but record <i>insufficient_income</i>, and the refusal stands. (Partial answer: the file-check in 1.4.)",
             "<b>Procedural barriers are invisible.</b> A cooperative demanding a no-objection certificate (case R8) is not a recorded reason, and being sent away for another document may be the commonest way farmers are refused.",
             "<b>No Tamil Nadu direction is encoded</b> (case R3). Tamil Nadu issued no standing direction like Karnataka's, and inventing one from news reports alone would be an invented citation.",
             "<b>The <font name='Mono'>kcc_registered</font> ground is accepted but never tested</b> (see Layer 1).",
             "<b>It has never seen a real loan file.</b> TRL 4: validated in the lab. Reaching TRL 5 needs anonymised records through a bank or NABARD: a data-access problem, not a programming one.",
             "<b>Nobody runs it.</b> No bank is integrated, and a compliance auditor nothing is plugged into protects no farmer.",
             "<b>The certificate shows a record was not changed, not that its facts were true</b>, and only against a party who cannot re-sign the chain. Truncating the ledger or re-issuing a record under the same number is detectable only through copies kept elsewhere or a head hash published outside the lender's control. Neither exists, so if the lender runs the instance, the lender is the adversary it does not defend against.",
             "<b>Verification today means Python.</b> A reader needs the certificate and a public key they trust, and a caller who can run the Python verifier. Checking in another language would need a standard canonical JSON (RFC 8785): the encoding folds whole-number decimals as RFC 8785 does, but the full standard is planned, not done. The console verifies on the server.",
             "<b>The risk model is not evidence about Indian farm lending.</b> Its 0.82 AUC is a single favourable split of 1970s German credit data (about 0.78 over 100 splits), and its in-domain 0.65 is measured against a label this project generated.",
             "<b>The no-reason fallback rarely reaches the ground the project protects most.</b> It names the model's largest input. The model's name for land (<font name='Mono'>landholding_acres</font>) used to differ from the rule's (<font name='Mono'>landholding</font>), so it could never trigger the tenant-farmer rule; the names are now aligned and tested, and it names landholding for 8 of 118 landholding refusals. The lender's recorded code and the text classifier remain the paths that protect.",
             "<b>The signature is cryptographic, not statutory.</b> It is designed to support admissibility of an electronic record under section 63 of the Bharatiya Sakshya Adhiniyam, it is not claimed to be a statutory electronic signature under section 3A of the Information Technology Act, it makes no claim of non-repudiation, and none of this has been reviewed by counsel.",
             "<b>The classifier is safe and nearly silent.</b> It acts on 1 of 17 actionable real phrasings, there is no text a bank wrote to an applicant in its training data, and the regional land-record vocabulary is still author-written.",
             "<b>The translations are unverified</b>, and the reading of the law has been checked against the circulars but not reviewed by a second human.",
             "<b>Some facts were corrected from the final-review report and not re-read from the RBI's site.</b> The 2026 Ombudsman scheme and the PSL-25 direction number (<font name='Mono'>BC.No.13</font>) are pinned by tests, but the tests check the strings, not the source. The project's own evaluation record names SWI-Prolog 10.0.2; the suite now passes there (macOS, Python 3.10: 717 passed, 1 skipped) and on 9.0.4 (Linux, Python 3.11: 579 passed when last run there, before later tests were added); no other version has been tried."])
    s += H2("Problems found by running it, and what became of each")
    s.append(P("The first edition of this guide, written at commit b44c612, listed five problems found by running the project rather than reading its documents. "
               "This edition re-checked each at commit " + COMMIT + " and added two more."))
    s.append(T([["#", "Problem", "Evidence", "Status now"],
                ["1", "The console's <b>Verify</b> reported a genuine certificate as <b>Altered</b> when its payload held a whole-number decimal such as <font name='Mono'>landholding_hectares: 0.0</font>", "Reproduced in the browser on three presets, and outside it with a JavaScript JSON round trip", "<b>Fixed</b> (25d61e2): whole-number decimals are folded before hashing. This edition's Figure 19 is the flagship case, reading Valid. See #6 for its side effect, also fixed"],
                ["2", "The console labelled a ground read by the <b>text classifier</b> “inferred from the model” and showed the “No reason code was supplied… risk model” flag", "The certificate's own ground_source was always correct", "<b>Fixed</b> (25d61e2). Figures 15 and 23 show the new wording"],
                ["3", "On the <b>no-reason-code fallback</b>, the model's land input is named <font name='Mono'>landholding_acres</font> while rule V2 tests <font name='Mono'>landholding</font>; they never matched", "5,000-row corpus: 0 of 118 refusals recorded as landholding were named landholding; KCC000294, a tenant farmer in Karnataka with a clean file, was refused with no reason recorded and the refusal stood", "<b>Fixed</b> (pre-review defect E): <font name='Mono'>MODEL_FEATURE_TO_GROUND</font> aligns the names. Every evaluation figure is unchanged; the fallback now names landholding for 8 of 118. <font name='Mono'>tests/test_ground_vocabulary.py</font> pins it"],
                ["4", "On <b>Python 3.11+</b>, <font name='Mono'>date.fromisoformat</font> accepts <font name='Mono'>20260901</font>, so the strict-date guarantee silently weakened", "Two tests failed on 3.11 and passed on 3.10", "<b>Fixed</b> (pre-review defect D): the date must match <font name='Mono'>YYYY-MM-DD</font> exactly. the suite passed on both 3.10 and 3.11 when this was fixed"],
                ["5", "A few phrases on the farmer's page are English-only", "Visible in the Tamil and Hindi screenshots", "<b>Open</b>, cosmetic, and in the project's own caveat that translation is incomplete"],
                ["6", "<b>The canonical-form fix changed the bytes that are hashed.</b> A certificate signed the old way with a <font name='Mono'>0.0</font> in it was reported Altered by the verifier, and a whole ledger from before 25d61e2 showed CHAIN BROKEN", "Reproduced by signing records the old way: <font name='Mono'>verify_chain</font> and the API reported every landless applicant's old record altered, and a mixed ledger broke exactly at its old records", "<b>Fixed.</b> The verifier accepts a hash computed under either encoding, counts the old ones (<font name='Mono'>n_legacy_encoding</font>) and warns. Tamper detection is unchanged, which 13 tests and two mutants of the fix confirm. One limit stays: an old record whose <font name='Mono'>0.0</font> was rewritten as <font name='Mono'>0</font> in transit has lost its original bytes and cannot verify"],
                ["7", "<b>One hostile request could freeze or kill the whole service.</b> A NUL byte in a text field left a Prolog query unterminated; after any Prolog error SWI-Prolog drops into its interactive debugger on the next call", "Reproduced live: a request with a NUL byte in <font name='Mono'>farmer_category</font> hung the server, and with stdin closed the process exited with status 4. NaN, an unpaired surrogate and absurd numbers gave HTTP 500", "<b>Fixed</b> (pre-review defect F): <font name='Mono'>debug_on_error</font> off, control characters escaped, facts retracted in a finally, a safe 422 handler, bounded fields. 87 hostile requests on two stacks give no 5xx. <font name='Mono'>tests/test_bad_input.py</font>"]],
               [8, 60, 52, 54], bold_first=True))
    s.append(P("The pre-review audit's own six defects (A to F) are described under Layers 2 to 5 and in the evidence chapter."))

    # ------------------------------------------------------------------ how to run
    s += H1("Appendix: running it, and where things are")
    s += H2("Run it")
    s.append(Code("python3 -m pip install -r requirements.txt\n"
                  "# SWI-Prolog is also needed:  brew install swi-prolog   (macOS)  or  apt-get install swi-prolog-nox\n"
                  "python3 -m src.data.augment -n 5000        # calibrated corpus + ground truth\n"
                  "python3 -m src.model.train                 # German Credit benchmark + in-domain risk model\n"
                  "python3 -m src.model.train_reason_classifier   # optional: the free-text classifier\n"
                  "python3 -m eval.evaluate                   # the six evaluation tracks\n"
                  "python3 -m pytest                          # the tests, about 90 s\n"
                  "KISANCERT_SKIP_EXHAUSTIVE=1 python3 -m pytest   # skip the 20 s Prolog grid\n"
                  "python3 -m uvicorn src.api.main:app --port 8077   # then open http://127.0.0.1:8077\n"
                  "\n"
                  "# with authentication, rate limiting and a per-caseworker audit log:\n"
                  "export KISANCERT_API_KEYS=\"priya:$(openssl rand -hex 24)\"\n"
                  "\n"
                  "# check a certificate against a public key you hold, not the one printed on it:\n"
                  "#   POST /api/verify?pinned_pubkey=<64 hex characters>   with the certificate as the JSON body\n"
                  "\n"
                  "# rebuild this guide (and re-take its screenshots from a running server):\n"
                  "python3 docs/guide/build.py\n"
                  "python3 docs/guide/shoot.py"))
    s.append(P("<font name='Mono'>./demo.sh check</font> runs the tests, the evaluation and the real cases; <font name='Mono'>./demo.sh serve</font> starts the app. "
               "<font name='Mono'>docs/DEMO_SCRIPT.md</font> is a fourteen-minute walkthrough in eight beats. The extracted real tables are committed, so the evaluation works without downloading the 72 MB source PDFs."))
    s += H2("Where things are")
    s.append(T([["To see…", "Open"],
                ["The RBI rules as logic, and the dated registry", "src/rules/kcc_psl.pl"],
                ["The Python wrapper around Prolog", "src/rules/engine.py"],
                ["The one-directional gate and the redressal map", "src/gate/gating.py"],
                ["Ground resolution, the reason-code map, the audit() orchestrator", "src/pipeline.py"],
                ["The risk model", "src/model/train.py"],
                ["The free-text classifier and its evaluation", "src/model/reason_classifier.py, train_reason_classifier.py, eval/reason_classifier_summary.json, data/reasons/"],
                ["The certificate and key registry; verification", "src/cert/certificate.py, src/cert/verify.py"],
                ["The API, security, five-language text", "src/api/main.py, security.py, explanations.py"],
                ["The two web pages", "src/api/static/index.html, farmer.html"],
                ["Real data extraction; the generator", "src/data/extract_real.py, real_sources.py, augment.py"],
                ["The evidence", "eval/evaluate.py, golden_cases.py, real_cases.py"],
                ["The tests: examples, boundaries and mutants, properties, concurrency, verifier trust", "tests/test_kisancert.py, test_boundaries.py, test_properties.py, test_engine_concurrency.py, test_verifier_trust.py; tests/prolog/"],
                ["Rules checked against the published text", "docs/RULE_PROVENANCE.md"],
                ["Real reported harms", "docs/REAL_HARMS.md"],
                ["Where each number comes from", "data/real/SOURCES.md"],
                ["The project from zero, in prose", "docs/EXPLAINED_FROM_SCRATCH.md"],
                ["This guide, its screenshots and the scripts that make them", "docs/guide/, docs/KisanCert_Layers_and_Website_Guide.pdf"]],
               [86, 88], mono_cols=(1,)))
    return s
