# ########################### CHAPTER 1 ######################################
ch = CHAPTER(1, "Introduction")

H("1.1  Background", before=0)
P("Agricultural credit in India is governed by a dense and frequently amended "
  "body of regulation. The Reserve Bank of India issues Master Circulars, "
  "Master Directions and scheme notifications that fix who is eligible for a "
  "Kisan Credit Card, which advances count towards priority sector targets, "
  "the loan ceiling below which no collateral may be demanded, and the "
  "concessional rate of interest payable under the Modified Interest "
  "Subvention Scheme. These instruments are public, precise and binding on "
  "every scheduled commercial bank, regional rural bank and cooperative "
  "society that lends to agriculture.")
P("The compliance problem is therefore not one of drafting. It is one of "
  "verification at the level of the individual decision. When a branch refuses "
  "an application, the refusal is recorded internally, the applicant is told "
  "little, and no independent party establishes whether the ground relied upon "
  "was lawful under the instruments that were in force on that date. "
  "Supervisory oversight operates on aggregates: a shortfall against a "
  "priority-sector target, a penalty imposed on a bank, a quarterly review in "
  "a State Level Bankers' Committee. An aggregate never tells an individual "
  "farmer whether the reason he was given was permitted.", indent=True)
P("The consequence is measurable and it is severe. Figure 1.1 draws on "
  "Statement 5.8 of the National Sample Survey 77th round, a Government of "
  "India survey of 58,035 rural households conducted in 2019 and published in "
  "Report Number 587. The smallest cultivators, holding less than "
  "one-hundredth of a hectare, draw 28.0 per cent of their outstanding credit "
  "from institutional sources and 71.8 per cent from moneylenders, traders and "
  "other non-institutional lenders. A farmer holding four to ten hectares draws "
  "80.5 per cent from institutions. That is a gap of fifty-two percentage "
  "points, and it runs in precisely the opposite direction to the "
  "priority-sector obligation that requires banks to lend a defined share of "
  "their credit to small and marginal farmers.", indent=True)
FIG(ch, os.path.join(CHART, "fig_credit_gap.png"),
    "Share of Outstanding Agricultural Credit by Source and Landholding Size "
    "Class, NSS 77th Round", width=5.9)
P("The rules already cover the people being refused. Paragraph 4 of the Kisan "
  "Credit Card Master Circular extends the scheme by name to tenant farmers, "
  "oral lessees and share croppers. Landholding is not a condition of "
  "eligibility. Collateral may not be demanded on an agricultural loan at or "
  "below a ceiling that stood at Rs 1,60,000 until 1 January 2025 and "
  "Rs 2,00,000 thereafter. A farmer entitled under the scheme is entitled to a "
  "concessional rate. None of this is ambiguous and none of it is secret. What "
  "is absent is any instrument that takes one refusal, one date and one "
  "recorded reason, and establishes whether the three are lawful together.",
  indent=True)

H("1.2  Objective")
P("The objective of this project is to design, build and evaluate a system "
  "that audits an individual agricultural-credit decision against the "
  "regulatory instruments in force on the date that decision was taken, and "
  "issues a signed certificate of the finding that a third party can verify "
  "without access to the lender's model or data.", indent=True)
P("Seven specific objectives were framed at the proposal stage, each with a "
  "criterion that the evaluation either produces or fails to produce. They are "
  "set out in Table 1.1 with the result obtained. No objective is "
  "self-assessed; each has a measurement behind it, and Chapter 7 reports how "
  "each was measured.", indent=True)
TABLE(ch, "Objectives and Their Measured Outcomes", [
 ["No.", "Objective", "Success criterion", "Outcome"],
 ["O1", "Encode the governing RBI instruments as an executable rule base",
  "At least ten instruments; every encoded provision checked against the "
  "published circular", "14 instruments; 23 of 25 provisions verbatim, two "
  "defects found"],
 ["O2", "Judge a decision against the law in force on its own date",
  "Correct governing provision at every registry date boundary",
  "53 of 53 boundaries; 13 of 13 outcome-by-date cases"],
 ["O3", "Bind every assessment to a citable provision rather than a score",
  "Clause binding accuracy on the deployment path", "100 per cent, n = 1000"],
 ["O4", "Stop an unlawful refusal and never create one",
  "Gate effectiveness and approval preservation over the whole corpus",
  "56 of 56 protected; 665 of 665 approvals untouched"],
 ["O5", "Issue a certificate verifiable offline without the lender's model",
  "Tamper detection rate across mutated fields", "100 of 100 detected (edits made without the key)"],
 ["O6", "Build the evaluation population from published government statistics",
  "Corpus marginals reproduce published figures within a stated tolerance",
  "Largest deviation 0.94 percentage points"],
 ["O7", "Reproduce an assessment after the registry gains later law",
  "Certificate payload byte-identical on re-run", "5 of 5 byte-identical"],
], [0.5, 1.75, 1.8, 1.7])

H("1.3  Motivation")
P("Two properties of this problem defeat a purely statistical approach, and "
  "together they are the reason the system is shaped the way it is.",
  indent=True)
P("The first is that compliance is not a prediction. Given correct facts and a "
  "correct reading of the provision, the answer is determined. A model that is "
  "ninety-five per cent accurate is simply wrong in one case in twenty, with "
  "no way of identifying which one. For a farmer refused unlawfully, a "
  "probability is not an answer; a clause number is. This is the reasoning "
  "that Rudin (2019) advances for high-stakes decisions generally, and it "
  "applies with particular force where the ground truth is a published legal "
  "text rather than an unobservable latent state.", indent=True)
P("The second is that the law moves on dates. The collateral-free ceiling was "
  "Rs 1,60,000 until 1 January 2025 and Rs 2,00,000 after it. The same conduct "
  "by the same lender against the same farmer is lawful on one day and a "
  "breach on the next. A model trained on historical decisions has no "
  "representation of that boundary at all; it can only learn the average of "
  "both regimes. A rule base that encodes the current rule is no better, "
  "because it will judge a 2024 decision by a 2025 ceiling. What is required "
  "is a registry in which every instrument carries the window during which it "
  "governed, and a derivation that selects by the decision date.", indent=True)
P("A third motivation is practical rather than technical. An explanation that "
  "cannot be checked by the person it concerns is of limited use to them. "
  "Feature attributions produced by LIME (Ribeiro et al., 2016) or SHAP "
  "(Lundberg and Lee, 2017) describe a model's behaviour, and verifying one "
  "requires the model. A farmer at a grievance desk has neither the model nor "
  "the data. A certificate naming a circular number, a paragraph and a date "
  "can be carried to the RBI Ombudsman and looked up by the officer who "
  "receives it. That difference in who can check the claim is the difference "
  "between an explanation and an instrument of redress.", indent=True)

H("1.4  Scope of the Work")
P("The work covers short-term crop credit and Kisan Credit Card linked "
  "advances to individual cultivators. Within that domain the system reasons "
  "about scheme eligibility, priority-sector classification, "
  "small-and-marginal classification, the collateral-free ceiling and the "
  "concessional rate under the subvention scheme. Fourteen central instruments "
  "and two state advisories are encoded, spanning the period 2010 to 2027.",
  indent=True)
P("The system audits a decision the lender has already taken. It does not "
  "originate credit, score applicants on a lender's behalf, or disburse funds. "
  "This boundary is deliberate: an auditor that also decides is not an "
  "auditor.", indent=True)
P("Field validation against live lender decision records is outside the "
  "deliverable scope, and was declared so at the proposal stage. No such "
  "dataset is public anywhere in India, and obtaining one requires an "
  "institutional arrangement with a lead bank or with NABARD. This is the "
  "defined step from Technology Readiness Level 4 to Level 5, and it is a "
  "data-access problem rather than a programming one. Long-term investment "
  "credit, allied activities beyond the subvention sub-limit, and state "
  "schemes outside Karnataka and Maharashtra are likewise excluded; each of "
  "these is a registry entry rather than new code.", indent=True)

H("1.5  Organisation of the Report")
P("The remainder of this report is organised as follows.", indent=True)
BULLETS([
 [("Chapter 2", True), (" reviews the literature across four strands and "
  "identifies the gap this work occupies.", False)],
 [("Chapter 3", True), (" sets out the design approach, the materials and "
  "methods, the codes and standards followed, and the constraints and "
  "tradeoffs that shaped the architecture.", False)],
 [("Chapter 4", True), (" presents the schedule, the work breakdown, the "
  "milestones and the risk register.", False)],
 [("Chapter 5", True), (" describes the implementation of each of the six "
  "layers in detail.", False)],
 [("Chapter 6", True), (" demonstrates the working system.", False)],
 [("Chapter 7", True), (" reports the results of all six evaluation tracks, "
  "the twenty-five defects found, and the limitations.", False)],
 [("Chapter 8", True), (" summarises the findings and the work that remains.",
  False)],
])

