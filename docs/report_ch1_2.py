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
  "without access to the lender's model or data.")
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
  "Tamper detection rate across mutated fields", "100 of 100 detected"],
 ["O6", "Build the evaluation population from published government statistics",
  "Corpus marginals reproduce published figures within a stated tolerance",
  "Largest deviation 0.94 percentage points"],
 ["O7", "Reproduce an assessment after the registry gains later law",
  "Certificate payload byte-identical on re-run", "5 of 5 byte-identical"],
], [0.5, 1.75, 1.8, 1.7])

H("1.3  Motivation")
P("Two properties of this problem defeat a purely statistical approach, and "
  "together they are the reason the system is shaped the way it is.")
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
  "can be carried to the Banking Ombudsman and looked up by the officer who "
  "receives it. That difference in who can check the claim is the difference "
  "between an explanation and an instrument of redress.", indent=True)

H("1.4  Scope of the Work")
P("The work covers short-term crop credit and Kisan Credit Card linked "
  "advances to individual cultivators. Within that domain the system reasons "
  "about scheme eligibility, priority-sector classification, "
  "small-and-marginal classification, the collateral-free ceiling and the "
  "concessional rate under the subvention scheme. Fourteen central instruments "
  "and two state advisories are encoded, spanning the period 2010 to 2027.")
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
P("The remainder of this report is organised as follows.")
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
  "the twenty-four defects found, and the limitations.", False)],
 [("Chapter 8", True), (" summarises the findings and the work that remains.",
  False)],
])

# ########################### CHAPTER 2 ######################################
ch = CHAPTER(2, "Literature Review")

P("Sixteen works were reviewed across four strands that together bound the "
  "design space of this project: the encoding of law as executable logic; "
  "neuro-symbolic integration; explanation and accountability in automated "
  "decisions; and the empirical literature on agricultural credit exclusion in "
  "India. Each strand supplies something the design needed, and each stops "
  "short at a point that matters.")

H("2.1  Law as Executable Logic")
P("The foundational demonstration that statute can be executed rather than "
  "merely described is Sergot et al. (1986), which rendered the British "
  "Nationality Act 1981 as a Prolog program. That work established both the "
  "feasibility of the approach and its characteristic difficulties: open "
  "texture, counterfactual provisions, and the need to keep the formalisation "
  "separable from the interpretation so that a lawyer can audit the second "
  "without reading the first. The discipline it introduced, that the encoded "
  "rule should stand in visible correspondence with the sentence it encodes, "
  "is the discipline this project adopted and is described in Section 3.2.",
  indent=True)
P("Bench-Capon et al. (2012) survey twenty-five years of the International "
  "Conference on Artificial Intelligence and Law and show that isomorphism "
  "between the legal source and the encoded rule remains the central "
  "methodological commitment of the field. Their survey is valuable for what "
  "it reveals about scope: the literature concentrates on representing and "
  "reasoning about provisions, and much less on binding a live administrative "
  "decision to one.", indent=True)
P("Palmirani and Vitali (2011) address the representation of legislative text "
  "itself through the Akoma Ntoso standard, which includes point-in-time "
  "versioning of provisions. This is the closest work in the strand to the "
  "dated registry used here, and the distinction is worth stating precisely: "
  "Akoma Ntoso represents the text and its versions faithfully, but it "
  "adjudicates nothing. There is no reasoning engine and no decision bound to "
  "a version. Hoekstra et al. (2007) supply the LKIF Core ontology of basic "
  "legal concepts, intended to make such encodings portable across "
  "jurisdictions; the vocabulary is abstract and substantial effort is still "
  "required for any concrete regulation.", indent=True)
P("On compliance specifically, Governatori and Rotolo (2010) formalise "
  "business process compliance using defeasible logic, separating obligations "
  "that may be overridden from those that may not. That distinction maps "
  "directly onto the problem of ranking a binding RBI direction above a state "
  "advisory above a lender's internal policy, and this project implements it "
  "as a legal-weight attribute carried by every instrument. Hashmi et al. "
  "(2018) survey the state of the art and identify, as an explicitly open "
  "problem, the absence of compliance checking that is sensitive to the "
  "version of the regulation in force at the time of the act.", indent=True)

H("2.2  Neuro-Symbolic Integration")
P("Besold et al. (2017) survey neural-symbolic learning and reasoning and "
  "classify architectures by how tightly the learned and symbolic components "
  "are coupled. Their taxonomy is useful for placing this work: the coupling "
  "here is deliberately loose, with the learned component confined to "
  "proposing a ground and the symbolic component authoritative on every "
  "question of law.", indent=True)
P("d'Avila Garcez and Lamb (2023) argue that robust reasoning requires "
  "symbolic structure rather than scale alone, and set out an agenda in which "
  "a learned component proposes and a symbolic component disposes. That "
  "division is the one adopted here. What the strand does not supply, and what "
  "this project had to add, is any guarantee about the direction in which the "
  "two components may disagree. A reconciliation that is free to move an "
  "outcome either way can leave an applicant worse off than the lender's own "
  "decision, and Section 3.4 explains why that possibility is unacceptable in "
  "a compliance auditor regardless of its accuracy.", indent=True)

H("2.3  Explanation and Algorithmic Accountability")
P("Ribeiro et al. (2016) and Lundberg and Lee (2017) provide the dominant "
  "post-hoc attribution methods, LIME and SHAP respectively. SHAP is used in "
  "this project, but only to attribute the stand-in risk model, and never to "
  "justify a legal conclusion. The reason is given plainly by Rudin (2019), "
  "who argues that post-hoc explanation of a black box is the wrong instrument "
  "for high-stakes decisions and that an inherently interpretable model should "
  "be preferred. This project accepts that argument for the compliance layer, "
  "which is a rule base and not a model at all. Doshi-Velez and Kim (2017) set "
  "out why interpretability must be defined against a task before it can be "
  "evaluated, a point that shaped the evaluation design in Chapter 7.",
  indent=True)
P("On the legal and normative side, Barocas and Selbst (2016) show how "
  "facially neutral data practices reproduce disparate impact. That is "
  "precisely the mechanism by which a credit-score requirement excludes a "
  "farmer who is statutorily entitled: the criterion is neutral on its face "
  "and discriminatory in effect against applicants with no credit history. "
  "Burrell (2016) distinguishes three kinds of opacity and shows that only one "
  "of them is addressed by technical explanation. Goodman and Flaxman (2017) "
  "and Wachter et al. (2018) examine what a right to explanation can and "
  "cannot require, concluding that a specific, actionable statement serves a "
  "data subject better than a feature-importance vector. The certificate "
  "designed in this project follows that conclusion: it names a clause, not a "
  "weight.", indent=True)

H("2.4  Agricultural Credit Exclusion in India")
P("The empirical basis for the problem is official rather than academic. The "
  "National Sample Survey 77th round Situation Assessment of Agricultural "
  "Households (NSSO, 2021), covering 58,035 rural households, is the "
  "authoritative measurement of where farm credit actually comes from by size "
  "class, and supplies the evidence in Figure 1.1. The Agriculture Census "
  "2015-16 All India Report provides an independent denominator of 146.45 "
  "million operational holdings and an independent estimate of the "
  "small-and-marginal share, used in this project as an external check on a "
  "corpus calibrated to the survey.", indent=True)
P("The Reserve Bank of India's own Internal Working Group to Review "
  "Agricultural Credit (2019) is the regulator's diagnosis of the same "
  "problem. It states that tenant farmers, share croppers, oral lessees and "
  "landless labourers face difficulty accessing institutional credit for want "
  "of documentary evidence of their activity, and recommends that banks not "
  "insist on land-title documents in states where digitised records are "
  "available to them. That recommendation is addressed to states and banks. It "
  "is not accompanied by any monitoring instrument that operates at the level "
  "of an individual refusal, which is the space this project occupies.",
  indent=True)

H("2.5  Findings of the Survey")
P("Table 2.1 summarises what each reviewed work establishes and where it stops "
  "short of the problem addressed here.")
TABLE(ch, "Summary of the Literature Reviewed", [
 ["No.", "Work", "Merits", "Limitations"],
 ["1", "Sergot et al. (1986)",
  "Proves statute can be executed as logic; establishes isomorphism between "
  "source and code as a design discipline",
  "Encodes one version of the Act; no temporal dimension and no mechanism for "
  "judging an act against the law of its own date"],
 ["2", "Bench-Capon et al. (2012)",
  "Comprehensive framing of the field; confirms provision-level traceability "
  "as its central commitment",
  "Survey only; no implemented artefact, no treatment of financial regulation "
  "and no third-party verifiability"],
 ["3", "Palmirani and Vitali (2011)",
  "Standard representation of legislation including point-in-time versioning "
  "of provisions",
  "Represents the text, not the case under it; no reasoning engine and no "
  "decision bound to a version"],
 ["4", "Hoekstra et al. (2007)",
  "Reusable ontology of basic legal concepts; portable across jurisdictions",
  "Abstract vocabulary; substantial encoding effort still required and none "
  "supplied for credit"],
 ["5", "Governatori and Rotolo (2010)",
  "Defeasible logic separates overridable from non-overridable obligations, "
  "matching binding instruments against advisories",
  "Applied to process models rather than to an individual adverse decision; "
  "produces nothing a complainant can carry"],
 ["6", "Hashmi et al. (2018)",
  "Identifies regulation-version sensitivity as an explicit open problem",
  "States the gap rather than closing it; no implementation"],
 ["7", "Besold et al. (2017)",
  "Systematic taxonomy of coupling between learned and symbolic components",
  "Does not address which component should be authoritative where the symbolic "
  "side is law, nor safety asymmetry"],
 ["8", "d'Avila Garcez and Lamb (2023)",
  "Argues reasoning needs symbolic structure; learned components propose and "
  "symbolic ones dispose",
  "Agenda-setting rather than applied; no regulated-domain case study and no "
  "guarantee against the learned side worsening an outcome"],
 ["9", "Ribeiro et al. (2016)",
  "Model-agnostic local explanation; widely adopted and simple to deploy",
  "Explains a model, not a legal position; an attribution is not a ground of "
  "refusal and cannot be cited"],
 ["10", "Lundberg and Lee (2017)",
  "Additive attributions with desirable theoretical properties; used here for "
  "the stand-in model",
  "Same limitation; also unstable under the correlated features common in "
  "credit data"],
 ["11", "Rudin (2019)",
  "Argues for inherently interpretable models in consequential settings; "
  "supports a rule base over a classifier for the legal layer",
  "Offers no construction for the case where the lender's model is given and "
  "cannot be replaced, which is what an auditor faces"],
 ["12", "Doshi-Velez and Kim (2017)",
  "Insists interpretability be defined against a task before being measured",
  "Methodological; supplies no mechanism for binding an explanation to an "
  "instrument"],
 ["13", "Barocas and Selbst (2016)",
  "Shows how neutral criteria reproduce exclusion, the exact mechanism by "
  "which a credit-score cutoff excludes an entitled farmer",
  "Legal analysis without a technical remedy; proposes no detection instrument "
  "at the level of one decision"],
 ["14", "Burrell (2016)",
  "Separates three kinds of opacity and shows technical explanation addresses "
  "only one of them", "Diagnostic; no artefact and no verification mechanism"],
 ["15", "Wachter et al. (2018)",
  "Argues an actionable, specific statement serves a data subject better than "
  "a feature vector; motivates naming a clause",
  "Counterfactuals are generated from the model, inherit its errors and remain "
  "unverifiable by an outside party"],
 ["16", "RBI Internal Working Group (2019)",
  "The regulator's own diagnosis: tenant farmers and oral lessees excluded for "
  "want of documentary evidence",
  "A policy recommendation to states and banks, with no monitoring instrument "
  "at the level of the individual refusal"],
], [0.4, 1.35, 2.0, 2.0], size=9.5)

H("2.6  The Gap Identified")
P("Across the sixteen works a single space is left open. The legal-informatics "
  "strand can encode a provision but does not bind a live decision to it, and "
  "with the exception of the Akoma Ntoso versioning work it does not model the "
  "date on which a provision was in force. The neuro-symbolic strand supplies "
  "architectures for coupling learning and reasoning but no safety asymmetry, "
  "and therefore permits an integration that leaves an applicant worse off "
  "than the lender's own decision. The explanation strand produces "
  "attributions over a model's features, which are not citable and cannot be "
  "checked by anyone who lacks the model. The empirical strand, including the "
  "regulator's own working group, documents the exclusion in detail and then "
  "recommends policy, without any instrument that operates on one refusal.",
  indent=True)
RICH([("No reviewed work produces, for an individual credit decision, a "
       "judgement bound to a named provision as it stood on the decision date, "
       "guaranteed never to worsen the applicant's position, and independently "
       "verifiable by a third party who holds neither the lender's model nor "
       "its data. That intersection of three properties is the gap this "
       "project addresses.", True)], indent=True, space_before=6)
