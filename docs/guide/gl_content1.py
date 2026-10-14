"""Front matter, the worked example, the overview, and layers 0-1."""
from gl_common import *  # noqa: F401,F403
from gl_common import fx


def part1():
    s = []
    # ------------------------------------------------------------------ start here
    s += H1("Start here")
    s.append(P("When a bank refuses a farmer a loan, <b>KisanCert checks whether the reason the bank gave is a reason "
               "the law actually allows</b>, using the law as it stood on the day the decision was made. If the reason "
               "is not allowed, it stops the refusal and sends it to a human. Either way it writes a signed, "
               "tamper-evident record that the farmer can carry to a grievance forum, and that a reader can check against the issuer's key.", "lead"))
    s.append(P("This guide explains how it does that, one layer at a time, and then walks through every tab, button and "
               "term on the website. It assumes you know nothing about banking rules, Prolog or machine learning. Every "
               "technical word is explained the first time it appears, and again in the glossary at the back."))
    s += Callout("note", ["<b>What this guide describes.</b> The project exactly as it stands at commit <font name='Mono'>" + COMMIT + "</font> "
                          "on <font name='Mono'>main</font> (" + COMMIT_DATE + "): the pre-review fixes merged at fda21f1, plus the fix that lets records signed before 25d61e2 verify. Every screen in this document is a "
                          "screenshot of that commit running, and every number was either read from the code or measured by running it. "
                          "Where a number comes from the project's own documentation instead, the text says so. "
                          "An earlier edition of this guide was written at commit b44c612; where the project has changed since, "
                          "this edition describes the change (Part 3 lists them)."])
    s += H2("How the guide is organised")
    s.append(T([["Part", "What it covers", "Read it if you want to…"],
                ["1  The system, layer by layer", "The data, then six layers (L1 to L6) that an application passes through, then the evidence that it works",
                 "understand what the software does and why it is built the way it is"],
                ["2  The website", "The caseworker console (four tabs) and the farmer's certificate page: every field, button, label and message",
                 "use the website, demo it, or answer “what does this word on the screen mean?”"],
                ["3  Reference", "A glossary of every term, the known gaps, the defects found and fixed before the final review, and how to run the project",
                 "look something up, or know exactly what the system cannot do"]],
               [44, 78, 52], bold_first=True))
    s += H2("How to read the boxes")
    s.append(T([["Box", "Meaning"],
                [Paragraph(fx('<font name="Sans-B" color="#2d6a4f">IN PLAIN WORDS</font>'), S["cell"]), "The idea again, with no jargon."],
                [Paragraph(fx('<font name="Sans-B" color="#2a5d8f">REAL EXAMPLE</font>'), S["cell"]), "Actual output from running the system at this commit."],
                [Paragraph(fx('<font name="Sans-B" color="#a8701c">LIMIT</font>'), S["cell"]), "Something the system does not do, or does only partly. The project's own documents are blunt about these, and so is this guide."],
                [Paragraph(fx('<font name="Sans-B" color="#b3342a">PROBLEM FOUND</font>'), S["cell"]), "A defect found by running the project, with the evidence. Where it has since been fixed, the box is headed FOUND AND FIXED and says what changed."]],
               [38, 136], zebra=False))
    s.append(Spacer(1, 6))

    # ------------------------------------------------------------------ Ramesh
    s += H1("The story we will follow")
    s.append(P("Ramesh farms two acres of paddy in Bihar. The land is not in his name: he is a <b>tenant farmer</b>, "
               "cultivating land he leases from someone else. He applies for a loan of ₹1,20,000 under the "
               "<b>Kisan Credit Card (KCC)</b> scheme, the government-backed scheme through which banks lend to farmers.", "lead"))
    s.append(P("The bank refuses. The reason it records is <font name='Mono'>no_land_title</font>: “this applicant does not "
               "own land.”"))
    s.append(P("Here is the problem. The Reserve Bank of India (RBI) published a <b>Master Circular</b> on the KCC scheme in July 2018. "
               "At <b>paragraph 4</b>, under “Eligibility”, it says the scheme covers:"))
    s.append(P("“<i>ii. Tenant farmers, oral lessees &amp; share croppers;</i>”", "quote" if "quote" in S else "body"))
    s.append(P("So “no land title” is a reason the rules were specifically written to remove. But nobody checks. The bank's "
               "computer says no, Ramesh does not know the circular exists, and he goes to a moneylender."))
    s += Callout("why", ["This is not a made-up story. The government's own survey of <b>58,035 rural households</b> (NSS 77th round) "
                         "found that farmers holding under a hundredth of a hectare, the landless cultivators like Ramesh, get only "
                         "<b>28.0%</b> of their credit from banks and cooperatives, while farmers with 4 to 10 hectares get "
                         "<b>80.5%</b>. A 52-point gap, running in exactly the opposite direction to what the rules intend. "
                         "The rule is clear and written down. <b>What is missing is anything that checks whether a refusal obeyed it.</b> "
                         "That missing check is this project."])
    s += H2("What KisanCert does with Ramesh's case")
    s.append(P("Ramesh's case is one of the six one-click presets on the website (“Tenant farmer + collateral”). The table "
               "below is the real result at this commit. It is the thread this guide pulls through every layer."))
    s.append(T([["", "Value"],
                ["What goes in", "tenant_farmer, 0 acres, Bihar, ₹1,20,000 loan, credit score 700, income ₹2,00,000/year, "
                                 "bank <b>denied</b>, reason code <font name='Mono'>no_land_title</font>, decision date 2026-09-01. "
                                 "(The bank also asked for collateral and charged 9.5% interest, which the preset includes on purpose.)"],
                ["L1  ground", "<font name='Mono'>landholding</font>, source <font name='Mono'>recorded_reason_code</font>, not inferred"],
                ["L2  law applied", "<font name='Mono'>KCC-MC/4</font>: Master Circular RBI/2018-19/10, para 4, <i>binding</i>, law as at 2026-09-01"],
                ["L2  breaches found", "<font name='Mono'>KCC-MC/4</font> (refusal on landholding), <font name='Mono'>COLL-24/collateral-demand</font> "
                                       "(collateral asked on a loan under ₹2,00,000), <font name='Mono'>MISS-2526/rate-overcharge</font> (9.5% against the 7% concessional rate)"],
                ["L3  gate", "<b>mandatory_review</b>: the refusal is <b>blocked</b> before it reaches Ramesh and sent to a human; redressal: the RBI Ombudsman (Integrated Ombudsman Scheme, 2026) and the District Level Consultative Committee"],
                ["L4  certificate", "a signed record with 38 fields, chained to the one before it"],
                ["L5  verification", "a reader checks it against the issuer's registered key, or against a public key they obtained separately and pin. The key printed on the certificate is never trusted"],
                ["L6  interfaces", "the caseworker sees the console; Ramesh opens a page in his own language"]],
               [34, 140], bold_first=True))

    # ------------------------------------------------------------------ overview
    s += H1("The whole system in one picture")
    s.append(P("An application and the bank's decision go in at one end. A lawful outcome and a signed certificate come out at the other. "
               "In between are six layers, plus the data that makes the evaluation possible and the tests that check everything.", "lead"))
    layer_rows = [["", "Layer", "The question it answers", "Where the code is"],
                  ["L0", "Data", "Who applies for farm credit in India, and how do we test the system without real bank records?", "data/real/, src/data/"],
                  ["L1", "Ground resolution", "What reason did the bank give, in a form the rules can reason about?", "src/pipeline.py, src/model/"],
                  ["L2", "Symbolic engine + dated registry", "Is that reason allowed, under the law that was in force on that day?", "src/rules/kcc_psl.pl, engine.py"],
                  ["L3", "Gate", "If it is not allowed, stop the refusal. (It can stop a refusal; it can never create one.)", "src/gate/gating.py"],
                  ["L4", "Certificate", "Write the outcome into a record that cannot be quietly changed.", "src/cert/certificate.py"],
                  ["L5", "Verification", "Can a reader check that record later, against a key they trust, without the bank's help?", "src/cert/verify.py"],
                  ["L6", "Interfaces", "Show it to the caseworker, and to the farmer in plain language.", "src/api/"],
                  ["✓", "Evidence", "How do we know any of it works?", "eval/, tests/"]]
    s.append(T(layer_rows, [10, 36, 82, 46], mono_cols=(3,), bold_first=True))
    s += H2("What one audit does, step by step")
    s.append(P("Everything above is stitched together by a single function, <font name='Mono'>KisanCert.audit()</font> in "
               "<font name='Mono'>src/pipeline.py</font>. Reading it top to bottom is the quickest way to see the design:"))
    s += Nl(["<b>Fix the date.</b> The decision date is checked: it must be a real date written exactly <font name='Mono'>YYYY-MM-DD</font> (so <font name='Mono'>20260901</font> is refused), or the audit refuses to run. If none is given, today is used.",
             "<b>Ask the risk model</b> for its own view: probability of default, a decision, and the single factor pushing risk up the most.",
             "<b>Pick the decision.</b> If the lender supplied its own decision, that is used. Otherwise the model's stands in for it (and the result says so).",
             "<b>Resolve the ground</b> (Layer 1): recorded code, else free-text classifier, else model attribution.",
             "<b>Ask the rule base</b> (Layer 2): is the farmer entitled, what is the controlling provision, which breaches hold, as at the decision date? All Prolog calls go through one lock, because the embedded engine is not safe for two threads at once.",
             "<b>Check the ground against the file</b> (Layer 1): is the recorded reason borne out by the application's own data?",
             "<b>Apply the gate</b> (Layer 3): block the refusal only if it rests on a forbidden ground.",
             "<b>Describe the test applied</b>: the plain-language predicate, the observed value, the threshold and the margin.",
             "<b>Issue the certificate</b> (Layer 4; issuance is serialised so two requests cannot take the same sequence number), record who asked in the audit log, and return everything to the screen (Layer 6)."])
    s.append(P("The engine and model take about 5 milliseconds a case (the project's own measurement: median 5.4 ms, 200 runs, warm engine)."))
    s += Callout("words", ["Think of a hospital for loan decisions. <b>L1</b> is the receptionist writing down what the patient says is wrong. "
                           "<b>L2</b> is the doctor checking that against the textbook <i>of the right year</i>. <b>L3</b> is the "
                           "doctor refusing to let a wrong discharge go through. <b>L4</b> is the signed medical record. "
                           "<b>L5</b> is any other hospital being able to check the record is genuine, against the signature book it trusts rather than the one the record carries. <b>L6</b> is the front desk and the "
                           "patient's own copy."])

    # ------------------------------------------------------------------ L0 data
    s += H1("Layer 0: the data")
    s.append(P("A system that audits bank decisions needs bank decisions to test on. This is the first and hardest problem of the project, "
               "and the way it is handled explains a lot of how the project talks about itself.", "lead"))
    s += H2("The honest problem")
    s.append(P("<b>No public dataset anywhere records an Indian lender's decision on a farm loan together with the reason code it "
               "recorded.</b> That information sits inside banks' own systems and is not published. So the project does not invent data and hope "
               "nobody notices. It uses <b>real data for everything real data exists for</b> and states precisely what had to be modelled."))
    s += H2("Three real datasets")
    s.append(T([["Source", "Size", "What it supplies"],
                ["NSS 77th round (National Statistical Office, 2019), Report No. 587", "58,035 households",
                 "State, landholding, farmer category, loan size, income, tenancy, and the exclusion gradient below"],
                ["Agriculture Census 2015-16 (Dept. of Agriculture)", "146.45 million holdings",
                 "An independent cross-check on the landholding figures at the 2-hectare line the rules turn on"],
                ["UCI Statlog German Credit (Hofmann)", "1,000 real credit files with outcomes",
                 "Benchmarks the risk model against repayment outcomes this project did not generate"]],
               [66, 38, 70], bold_first=True))
    s.append(P("The tables are <b>extracted from the published PDFs by a program</b> (<font name='Mono'>src/data/extract_real.py</font>), "
               "and the extractor checks each figure against the number the report prints. Nothing is typed in by hand. The extracted CSV files "
               "are committed, and <font name='Mono'>data/real/SOURCES.md</font> names the statement number behind every table."))
    s += H2("The finding the whole project rests on")
    s.append(P("NSS Statement 5.8 reports where each household's outstanding loans came from, by how much land the household holds. "
               "<b>Green</b> is credit from banks, cooperatives and self-help groups (“institutional”). "
               "<b>Orange</b> is everything else, of which moneylenders are shown at the right."))
    s.append(nss_chart())
    s.append(P("Figure 1. Source of outstanding credit by size of landholding. Drawn from <font name='Mono'>data/real/nss77_loan_source_by_size_class.csv</font>. "
               "The two highlighted rows are the landless cultivator (under 0.01 ha) and the 4 to 10 hectare farmer: 28.0% against 80.5%, a 52-point spread.", "cap"))
    s += Callout("words", ["A <b>hectare</b> is 10,000 square metres, about 2.47 acres. “<font name='Mono'>&lt;0.01</font> ha” means "
                           "effectively landless. The rule base works in hectares because the RBI's rules do; farmers and bankers talk in acres, "
                           "so the code converts (1 ha = 2.47105 acres)."])
    s += H2("The generated corpus: calibrated, not invented")
    s.append(P("Because bank decisions are not public, <font name='Mono'>src/data/augment.py</font> generates 5,000 applications. The key point is "
               "<i>how</i>. Each applicant attribute is drawn from a published table:"))
    s.append(T([["Field", "Drawn from", "Status"],
                ["State", "NSS Statement 1.1.1: agricultural households by State (28 States)", "real distribution"],
                ["Landholding", "NSS Statement 1.3.1: land size class, conditional on the State", "real distribution"],
                ["Farmer category", "NSS Statements 2.5 and 2.6: leased-in land and its terms, mapped onto the KCC circular's categories", "real, mapped"],
                ["Loan amount", "NSS Statement 5.7: mean outstanding loan by size class", "real distribution"],
                ["Annual income", "NSS Statement 5.1A: monthly income by size class", "real distribution"],
                ["Credit score", "No source reports it. A hidden score whose average per size class is <b>fitted</b> so that the share of applicants who get credit matches NSS Statement 5.8", "<b>modelled</b>"],
                ["Bank decision", "Follows from the score and the prudential test, under the same fit", "<b>modelled</b>"],
                ["Reason code", "No published distribution exists. The mix is set by hand", "<b>modelled</b>"]],
               [32, 104, 38], bold_first=True))
    s += Callout("words", ["Imagine you do not know each student's marks, but you do know the real pass rate of every class. You generate marks so that "
                           "each class's pass rate comes out right. The individual marks are made up; the pass rates are real. "
                           "That is what “calibrated” means here. The fit is done by bisection: for each size class the program searches for the "
                           "average score at which the corpus approves exactly the share NSS reports."])
    s.append(P("<b>How close does it get?</b> The evaluation (Part E) reports it: access to formal credit within <b>0.94 percentage points</b> of NSS in every size "
               "class that has at least 50 rows (thinner classes are marked, and the harness prints the wider figure as well), the size-class mix within <b>0.57 points</b>, and 87.95% small-and-marginal holdings against the Agriculture Census's independent 86.07%."))
    s += H2("Details worth knowing")
    s += Bl(["<b>A control group.</b> 6% of generated applicants are not farmers at all. No farm entitlement applies to them, and the auditor must leave the bank's decision alone: they are how over-protection would show up.",
             "<b>Real decision dates.</b> Each row carries the date its own decision was taken, drawn between 7 Feb 2019 and 30 Jun 2027, so the corpus exercises the changing law instead of judging everything under one day's rules.",
             "<b>An independent labeller.</b> <font name='Mono'>augment.py</font> contains a second, separate transcription of the instrument registry used to label each row. The Prolog engine and this labeller are two implementations of one reading of the circulars; where they disagreed the project found its twelfth defect (see the list of defects in Part 1).",
             "<b>The reason code is a function of the file</b> (prior default → <i>prior_default</i>; high debt → <i>high_debt_burden</i>; a landless applicant → 62% chance of <i>no_land_title</i>; and so on). A real lender's code would agree with the file less often."])
    s += Callout("limit", ["The corpus labels come from the same reading of the same circulars by the same person, so the near-perfect agreement in Track B of the "
                           "evaluation is <b>a consistency check, not proof that the reading is right</b>. The 22 hand-written golden cases are the meaningful test. "
                           "The project says so itself, and so should anyone presenting it."])

    # ------------------------------------------------------------------ L1
    s += H1("Layer 1: ground resolution and the risk model")
    s.append(P("Layer 1 answers: <b>what reason did the bank give?</b> The answer is turned into a “ground”, one of a small set of standard facts the "
               "rule base can reason about. This layer also holds the neural model, and the new free-text classifier.", "lead"))
    s += H2("What is a “ground”?")
    s.append(P("A <b>ground</b> is the reason a lender gave for refusing, put into a standard form. The rule base knows seven. Only two of them are "
               "tested by any rule that can block a refusal:"))
    s.append(T([["Ground", "Plain meaning", "Does a rule test it?"],
                ["landholding", "No land title, no land records, holding too small", "<b>Yes</b>: rule V2 (KCC para 4). A refusal on this ground against a tenant farmer, oral lessee or share cropper is blocked"],
                ["credit_score", "Credit-bureau score too low or missing", "<b>Yes</b>: rule V3, but <b>only in Karnataka and Maharashtra</b>, whose governments told banks not to use scores for farm loans"],
                ["annual_income", "Income too low or not verified", "No. A refusal on this ground stands"],
                ["existing_emi", "Too much existing debt", "No. Stands"],
                ["prior_default", "Past default on a loan", "No. Stands (a genuine default is a lawful reason to refuse)"],
                ["loan_amount", "Amount above the bank's own limit", "No. Stands"],
                ["kcc_registered", "Applicant does not hold a KCC", "<b>No rule at all</b>. See the box below"]],
               [30, 56, 88], mono_cols=(0,)))
    s.append(P("<b>“Stands” is not a compliment.</b> It means the rules do not forbid refusing on that ground, not that the bank was right. "
               "The farmer's page says exactly that: “That does not mean the bank was right, only that this reason is not one the rules forbid.”"))
    s += Callout("limit", ["<b>The kcc_registered gap.</b> <font name='Mono'>KNOWN_GROUNDS</font> (the list of grounds the pipeline recognises) contains "
                           "<font name='Mono'>kcc_registered</font>, but no reason code reaches it and no violation rule tests it. In the rule base, "
                           "<font name='Mono'>kcc_registered</font> appears once, as a precondition for the <i>interest subvention</i> scheme, which the rule base itself "
                           "notes is <b>not</b> a precondition of priority-sector entitlement. So a priority-sector farmer refused solely for not holding a KCC is left refused, "
                           "with no violation. Under the priority-sector rules that refusal looks unlawful. No rule was written, because no instrument text in hand settles it "
                           "and inventing one is exactly the mistake the project exists to avoid. It is documented in the README and pinned by a test."])
    s += H2("Three ways to get the ground, in strict order")
    s.append(ground_flow())
    s.append(P("Figure 2. How Layer 1 resolves the ground. Implemented in <font name='Mono'>resolve_ground()</font>, <font name='Mono'>src/pipeline.py</font>.", "cap"))
    s.append(T([["Source (certificate label)", "When", "Marked inferred?", "How much to trust it"],
                ["recorded_reason_code", "The lender's own code matches the map exactly", "No", "Highest. The conclusion rests on the lender's own statement of why it refused"],
                ["classified_from_text", "The lender wrote free text; the classifier is sure enough", "<b>Yes</b>", "Medium. An automated reading of the lender's words. See 1.4"],
                ["model_attribution", "No reason recorded at all", "<b>Yes</b>", "Lowest. In the project's corpus it matches the recorded reason about 74–75% of the time, and that flatters it. It can never name <i>landholding</i> (see the box below)"]],
               [48, 50, 22, 54], mono_cols=(0,)))
    s += Callout("words", ["Why the order matters: the lender's own words are the best evidence of why it refused. A model's guess about <i>why a model would refuse</i> is a poor "
                           "substitute. So the model is consulted <b>only</b> when the lender wrote nothing. And if the lender wrote <i>something</i> the classifier cannot "
                           "read confidently, the model is <b>not</b> brought in: the lender did record a reason, so the text simply passes through, unchanged."])
    s += H2("1.1  The reason-code map: sixteen codes")
    s.append(P("<font name='Mono'>REASON_CODE_MAP</font> is the lender adapter's extension point. A real integration would map one bank's code list onto it. "
               "Matching is by exact string (after trimming and lower-casing). Raw ground names such as <font name='Mono'>credit_score</font> are also accepted unchanged."))
    s.append(T([["Ground", "Codes that map to it"],
                ["credit_score", "low_credit_score, insufficient_credit_history, thin_file, bureau_score_below_cutoff, cibil_score"],
                ["landholding", "no_land_title, insufficient_landholding, land_records_unavailable, no_land_ownership_proof"],
                ["annual_income", "insufficient_income, income_not_verified"],
                ["existing_emi", "existing_obligations, high_debt_burden"],
                ["prior_default", "prior_default, adverse_repayment_history"],
                ["loan_amount", "loan_amount_above_policy_limit"],
                ["kcc_registered", "(none)"]],
               [32, 142], mono_cols=(0, 1)))
    s.append(P("The weakness is obvious and the reason the classifier exists: <font name='Mono'>“no_land_title”</font> is tested, but "
               "<i>“Applicant could not furnish land ownership documents”</i> or <i>“patta not available”</i> are not on the list, "
               "so before the classifier they fell straight through and the farmer silently lost the protection."))
    s += H2("1.2  The risk model")
    s.append(P("The “neural” half of the project is an <b>XGBoost</b> model (a standard gradient-boosted decision-tree model) that predicts the probability "
               "a loan defaults. It stands in for the lender's own scoring engine. <b>It is the thing being audited, not the contribution</b>, and the project says so plainly."))
    s.append(T([["Property", "Value"],
                ["Inputs (12)", "7 numbers: landholding_acres, annual_income, existing_emi, loan_amount, credit_score, prior_default, kcc_registered; and 5 categories: occupation, farmer_category, activity, crop, state"],
                ["Deliberately excluded", "Any priority-sector status or ground-truth column. The model must not see the answer."],
                ["Size", "250 trees, depth 4, learning rate 0.08"],
                ["Decision", "deny if the predicted probability of default is 0.5 or higher, otherwise approve"],
                ["Explanation", "XGBoost's built-in SHAP values. The single feature pushing risk up the most is the <b>top driver</b>"],
                ["Accuracy, real data", "AUC <b>0.82</b> on one 75/25 split of the UCI German Credit data (real repayment outcomes, a German bank of the 1970s). Over 100 random splits the mean is about <b>0.79</b> (spread about 0.03), so 0.82 is a favourable draw. The one figure measured against real repayment, and not evidence about Indian farm lending"],
                ["Accuracy, in-domain", "AUC 0.65 on the generated corpus. Its label is modelled, so this says nothing about the world. It sits near the ceiling that label's own noise sets (the generator's true score gets 0.684)"]],
               [34, 140], bold_first=True))
    s += Callout("words", ["<b>AUC</b> is a score from 0.5 (a coin flip) to 1.0 (perfect) for how well a model ranks risky borrowers above safe ones. "
                           "<b>SHAP</b> splits one prediction into how much each input pushed it up or down, like itemising a bill."])
    s += Callout("limit", ["<b>The fallback path cannot reach the flagship violation.</b> The model's “top driver” is the name of a <i>model input</i>, "
                           "and the model's land input is called <font name='Mono'>landholding_acres</font>, while the rule that protects tenants looks for the ground "
                           "<font name='Mono'>landholding</font>. They never match. Across the 5,000-row corpus there are <b>118</b> refusals recorded as "
                           "<font name='Mono'>landholding</font>; with the reason code removed, the fallback named <font name='Mono'>landholding</font> for <b>none</b> of them "
                           "(<font name='Mono'>credit_score</font> 64, <font name='Mono'>farmer_category</font> 25, <font name='Mono'>landholding_acres</font> 14, other inputs 15). "
                           "Over all 1,713 refusals it matches the recorded ground 76% of the time, against 67% for always guessing <font name='Mono'>credit_score</font>. "
                           "So model attribution cannot trigger the tenant-farmer rule: the lender's recorded code and the text classifier are the paths that do. "
                           "Whether to map the two names is left as a <b>design decision</b>, not changed, because mapping them would let a model's guess block a refusal. "
                           "The console warns whenever the fallback was used."])
    s += H2("1.3  The free-text classifier")
    s.append(P("This is the newest part of the project, and the one with the most careful honesty around it. It exists because real banks write sentences, not codes."))
    s += H3("What it does")
    s.append(P("It reads a bank's free-text reason and proposes one of two grounds, <font name='Mono'>landholding</font> or <font name='Mono'>credit_score</font>, "
               "or says nothing. Technically it is <b>TF-IDF over character n-grams followed by logistic regression</b>: it counts overlapping pieces of 2 to 5 letters "
               "(so “patta”, “pattah” and “pata” share most of their pieces), weights rare pieces more, and a simple linear model turns those "
               "into probabilities for three classes: <i>landholding</i>, <i>credit_score</i> and <i>other</i>. No transformers, nothing heavy. Text is first lower-cased, "
               "underscores and hyphens become spaces, and anything past 300 characters is cut."))
    s += H3("Abstention is the safety property")
    s.append(P("<i>other</i> covers the five grounds no rule tests, procedural barriers like a no-objection certificate, and everything outside the vocabulary. "
               "The classifier <b>never returns <i>other</i> as a ground</b>: when that is its best guess it abstains, and the system behaves exactly as it did before. "
               "It also abstains when its best guess is landholding or credit_score but its probability is below a <b>confidence floor</b>."))
    s.append(P("The floor is not a guess. It is the lowest value (searched from 0.50 to 0.99) at which <b>no held-out phrase, in any of six held-out views, is decided "
               "unsafely</b>: a true <i>other</i> read as an actionable ground, or one actionable ground read as the other. In the shipped model that value is <b>0.99</b>. It is an <b>operating point</b>, not a calibrated probability: zero unsafe decisions in 270 held-out rows bounds the unsafe rate near 1.1% per row at 95% "
               "(about 5.5% if the 53 source groups are the independent units), and the rows are templated, so even that assumes more independence than they have. "
               "Adding 35 real phrasings showed nothing below 0.99 stayed safe, so the floor rose, and coverage fell as a result."))
    s.append(floor_chart())
    s.append(P("Figure 3. The floor in action, with real probabilities from the shipped model. “patta not available” is ranked <i>landholding</i> correctly, "
               "but at 0.987 it falls just short of 0.99, so the classifier stays silent.", "cap"))
    s += Callout("why", ["Why not just trust the top guess? Because a confident wrong answer is <b>worse than silence</b>. If the classifier read “NOC not provided from "
                         "cooperative society” as <i>landholding</i>, a certificate would carry a land-title analysis for a ground the law does not cover. "
                         "Silence leaves things exactly as they are today; a false protection is a new kind of error."])
    s += H3("Where it plugs in, and what it leaves on the certificate")
    s += Bl(["It runs at one place only: <font name='Mono'>resolve_ground()</font>, strictly <b>after</b> the exact-code lookup, so a recorded code always wins.",
             "It writes <font name='Mono'>ground_source = classified_from_text</font> and <font name='Mono'>ground_inferred = true</font>.",
             "The probability and the floor go into the existing free-text field <font name='Mono'>ground_support_note</font>, so <b>no certificate field was added</b>. When the classifier was added, all 2,030 existing-case certificate hashes were checked and came out byte-identical.",
             "It only classifies refusals. An approval is never touched.",
             "It is <b>opt-in</b>: it is used only if <font name='Mono'>models/reason_classifier.joblib</font> exists (create it with <font name='Mono'>python3 -m src.model.train_reason_classifier</font>). If the file exists but cannot be read, loading raises an error rather than silently running without it."])
    s += H3("What it was trained on, tier by tier")
    s.append(P("Every phrase in <font name='Mono'>data/reasons/refusal_phrasings.csv</font> carries a provenance tier, and every evaluation reports the tiers separately. "
               "This was the user's key requirement: a model scored on phrases its own author wrote only measures whether the author is consistent."))
    s.append(T([["Provenance tier", "What it is", "Rows"],
                ["source_institutional", "Text written by a bankers' committee or regulator: SLBC agendas and minutes (Telangana, Odisha, Karnataka, Tamil Nadu), an Odisha rejection-reason table, RBI working-group and Ombudsman findings. <b>Fetched with curl and machine-checked to appear verbatim in the saved page.</b>", "32"],
                ["source_reported", "Quoted farmer speech or a journalist's sentence, fetched and checked the same way", "3"],
                ["source_verbatim", "Quoted in the repo's documents or returned as a headline by a search. Original page never opened", "5"],
                ["source_paraphrase", "The repo's own wording of a named source. Original page never opened", "7"],
                ["user_brief", "The four phrases in the original request. Held out of training, used only as tests", "4"],
                ["author_written", "Written by the assistant that built the classifier. Scores on these measure self-consistency only", "223"],
                ["", "<b>Total</b>", "<b>274</b>"]],
               [46, 116, 12], mono_cols=(0,), zebra=True))
    s += H3("The results, and what they do and do not show")
    s.append(T([["Measured on", "n", "Result"],
                ["The 35 fetched, verified rows (the nearest thing to real text)", "35", "Correct ground ranked first <b>31/35 = 88.6%</b> (95% interval 74–95.5%); <b>0 unsafe decisions</b>"],
                ["… but at the 0.99 floor, how many of the 17 actionable ones did it act on?", "17", "<b>1</b>. It is safe, and nearly silent"],
                ["The author-written rows (self-consistency only)", "223", "Correct class ranked first 81.6%; 0 unsafe; abstained on all 96 “other” rows"],
                ["The four brief phrases (held out)", "4", "4/4 ranked correctly; “NOC not provided from cooperative society” abstains"]],
               [86, 10, 78]))
    s += Callout("limit", ["Two things stay true however the numbers look. <b>There is still no text a bank wrote to an applicant</b>: a rejection letter is not public, and a "
                           "bankers'-committee minute is a different register. And <b>the regional land-record vocabulary is still author-written</b>: the project searched every "
                           "fetched page for <i>patta, chitta, adangal, pahani, RTC, 7/12, khatauni, jamabandi</i> and the rest, and those terms appear in land-administration "
                           "contexts, not as recorded reasons for refusal. That vocabulary is the part that matters most and has the least real evidence behind it. "
                           "Also: Latin script only. Text in Devanagari, Tamil or Kannada script shares no letter pieces with the training data and abstains."])
    s += Callout("words", ["Ranking the right ground and being confident enough to say so are different things. The classifier ranks well but, to stay safe on every held-out view, "
                           "it has had to become very cautious. The project reports both facts side by side rather than quoting only the flattering one."])
    s += H2("1.4  Is the recorded ground borne out by the file?")
    s.append(P("After the ground is settled, one last Layer-1 check compares it with the application's own data. It cannot prove the bank's motive, but it can notice "
               "when the file contradicts the stated reason. It never changes the outcome; it only stops the certificate from passing over the contradiction in silence."))
    s.append(T([["Recorded ground", "The check", "If it fails, the note says…"],
                ["prior_default", "the application has prior_default = 1", "recorded as a prior default, but prior_default = 0 on the application"],
                ["credit_score", "credit score is below 600 (the lender's own cutoff)", "…the score is at or above the lender's own 600 cutoff"],
                ["existing_emi", "debt-to-income ratio is above 0.60", "…debt-to-income is at or below the 0.60 appraisal ceiling"],
                ["annual_income", "debt-to-income ratio is above 0.60", "…debt-to-income is at or below the 0.60 appraisal ceiling"],
                ["landholding, loan_amount, kcc_registered", "cannot be tested from the form", "(no test; the note says so)"]],
               [38, 60, 76], mono_cols=(0,)))
    s.append(P("<b>Debt-to-income (DTI)</b> is computed as (existing EMI × 12 + 10% of the new loan) ÷ annual income. A DTI above 0.60 is the lender's own prudential limit. "
               "It is <b>not</b> a statutory figure, and the registry records it as “lender policy” precisely so that no outcome ever cites an RBI provision for it. "
               "When the ground was read by the classifier, the note says “read from the reason text as…” instead of “recorded as…”, because nothing was recorded."))
    return s
