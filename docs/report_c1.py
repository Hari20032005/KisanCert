# ########################### CHAPTER 1 ######################################
ch = CHAPTER(1, "Introduction")

H("1.1  Background", before=0)
P("Agricultural credit in India answers to a body of regulation that is dense "
  "and amended often. The Reserve Bank of India issues Master Circulars, "
  "Master Directions and scheme notifications. Between them they settle four "
  "things. Who is eligible for a Kisan Credit Card. Which advances count "
  "towards priority sector targets. The loan ceiling below which no collateral "
  "may be demanded. And the concessional rate payable under the Modified "
  "Interest Subvention Scheme. These instruments are public and specific, and "
  "they bind every scheduled commercial bank, regional rural bank and "
  "cooperative society that lends to agriculture.")
P("The compliance problem is not a drafting problem. The instruments are "
  "written clearly enough. The problem is verification, and it bites at the "
  "level of the individual decision. When a branch refuses an application, the "
  "refusal goes into an internal record, the applicant is told almost nothing, "
  "and no independent party establishes whether the ground relied on was "
  "lawful under the instruments in force on that date. Supervisory oversight "
  "works on aggregates. A shortfall against a priority-sector target, a "
  "penalty imposed on a bank, a quarterly review at a State Level Bankers' "
  "Committee. None of these tells an individual farmer whether the reason he "
  "was given was permitted.", indent=True)
P("The consequence is measurable, and it is severe. Figure 1.1 comes from "
  "Statement 5.8 of the National Sample Survey 77th round, a Government of "
  "India survey of 58,035 rural households carried out in 2019 and published "
  "as Report Number 587. The smallest cultivators hold less than "
  "one-hundredth of a hectare. They draw 28.0 per cent of their outstanding "
  "credit from institutional sources and 71.8 per cent from moneylenders, "
  "traders and other non-institutional lenders. A farmer holding four to ten "
  "hectares draws 80.5 per cent from institutions. The gap is fifty-two "
  "percentage points, and it runs in the opposite direction to the "
  "priority-sector obligation, which requires banks to lend a defined share of "
  "their credit to small and marginal farmers.", indent=True)
FIG(ch, os.path.join(CHART, "fig_credit_gap.png"),
    "Share of Outstanding Agricultural Credit by Source and Landholding Size "
    "Class, NSS 77th Round", width=5.9)
P("The rules already cover most of the people being refused. Paragraph 4 of "
  "the Kisan Credit Card Master Circular extends the scheme by name to tenant "
  "farmers, oral lessees and share croppers. Landholding is not a condition of "
  "eligibility. No collateral may be demanded on an agricultural loan at or "
  "below a ceiling that stood at Rs 1,60,000 until 1 January 2025 and rose to "
  "Rs 2,00,000 after that date. A farmer entitled under the scheme is entitled "
  "to the concessional rate. None of this is ambiguous, and none of it is "
  "secret. What is missing is any instrument that takes a single refusal, its "
  "date and the reason recorded for it, and settles whether the three hold "
  "together.", indent=True)

H("1.2  Objective")
P("This project aims to design, build and evaluate a system that audits one "
  "agricultural-credit decision against the regulatory instruments in force on "
  "the date it was taken. The system issues a signed certificate of its "
  "finding, and a third party can verify that certificate without access to "
  "the lender's model or data.", indent=True)
P("Seven objectives were framed at the proposal stage. Each carries a "
  "criterion that the evaluation either meets or fails to meet, and Table 1.1 "
  "sets out each objective beside the result obtained. None of them is "
  "self-assessed. Each has a measurement behind it, and Chapter 7 reports how "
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
P("Two properties of this problem defeat a purely statistical approach. "
  "Together they explain why the system is shaped the way it is.",
  indent=True)
P("Compliance is not a prediction. Given correct facts and a correct reading "
  "of the provision, the answer is already determined. A model that is "
  "ninety-five per cent accurate is wrong in one case in twenty, and it cannot "
  "say which one. A probability does not help the farmer who was refused "
  "unlawfully. A clause number does. Rudin (2019) makes this argument for "
  "high-stakes decisions generally, and it holds with particular force here, "
  "where the ground truth is a published legal text and not an unobservable "
  "latent state.", indent=True)
P("The second property is that the law moves on dates. The collateral-free "
  "ceiling was Rs 1,60,000 until 1 January 2025, then Rs 2,00,000. The same "
  "conduct by the same lender against the same farmer is lawful one day and a "
  "breach the next. A model trained on historical decisions has no "
  "representation of that boundary. It can only learn the average of the two "
  "regimes. A rule base holding the current rule is no better, because it will "
  "judge a 2024 decision by a 2025 ceiling. What is needed is a registry in "
  "which every instrument carries the window during which it governed, and a "
  "derivation that selects by the date of the decision.", indent=True)
P("A third motivation is practical. An explanation that the person it concerns "
  "cannot check is of little use to that person. Feature attributions from "
  "LIME (Ribeiro et al., 2016) or SHAP (Lundberg and Lee, 2017) describe how a "
  "model behaves, and checking one of them means having the model. A farmer at "
  "a grievance desk has neither the model nor the data. A certificate that "
  "names a circular number, a paragraph and a date is a different thing. He "
  "can carry it to the RBI Ombudsman and the receiving officer can look it up. "
  "That shift in who can check the claim is what turns an explanation into an "
  "instrument of redress.", indent=True)

H("1.4  Scope of the Work")
P("The work covers short-term crop credit and Kisan Credit Card linked "
  "advances to individual cultivators. Within that domain the system reasons "
  "about five things. Scheme eligibility, priority-sector classification, "
  "small-and-marginal classification, the collateral-free ceiling, and the "
  "concessional rate under the subvention scheme. Fourteen central instruments "
  "and two state advisories are encoded, spanning 2010 to 2027.",
  indent=True)
P("The system audits a decision the lender has already taken. It does not "
  "originate credit, score applicants for a lender, or disburse funds. The "
  "boundary is deliberate. An auditor that also decides is no longer an "
  "auditor.", indent=True)
P("Field validation against live lender decision records sits outside the "
  "deliverable scope, and was declared so at the proposal stage. No such "
  "dataset is public anywhere in India, and getting one takes an institutional "
  "arrangement with a lead bank or with NABARD. That is the defined step from "
  "Technology Readiness Level 4 to Level 5, and it is a data-access problem "
  "rather than a programming one. Long-term investment credit, allied "
  "activities beyond the subvention sub-limit, and state schemes outside "
  "Karnataka and Maharashtra are excluded for the same reason. Each is a "
  "registry entry rather than new code.", indent=True)

H("1.5  Organisation of the Report")
P("The rest of the report runs as follows.", indent=True)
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
