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
  "short of the problem addressed here.", indent=True)
TABLE(ch, "Summary of the Literature Reviewed", [
 ["No.", "Work", "Merits", "Limitations"],
 ["1", "Sergot et al. (1986)",
  "Proves statute can be executed as logic; establishes isomorphism between "
  "source and code as a design discipline",
  "Encodes the Act as it stood; does not address which version of the Act "
  "governed a particular decision"],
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
       "built so that no code path turns an approval into a refusal, and "
       "independently verifiable by a third party who holds neither the "
       "lender's model nor its data. That intersection of three properties is the gap this "
       "project addresses.", True)], indent=True, space_before=6)
