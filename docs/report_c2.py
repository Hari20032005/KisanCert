# ########################### CHAPTER 2 ######################################
ch = CHAPTER(2, "Literature Review")

P("Sixteen works were reviewed across four strands, and together they bound "
  "the design space of this project. The encoding of law as executable logic. "
  "Neuro-symbolic integration. Explanation and accountability in automated "
  "decisions. And the empirical literature on agricultural credit exclusion in "
  "India. Each strand supplies something the design needed, and each stops "
  "short at a point that matters.")

H("2.1  Law as Executable Logic")
P("The foundational demonstration that statute can be executed, and not merely "
  "described, is Sergot et al. (1986), who rendered the British Nationality "
  "Act 1981 as a Prolog program. That work established the feasibility of the "
  "approach and its characteristic difficulties. Open texture, counterfactual "
  "provisions, and the need to keep the formalisation separable from the "
  "interpretation so that a lawyer can audit the second without reading the "
  "first. The discipline it introduced, that the encoded rule stands in visible "
  "correspondence with the sentence it encodes, is the discipline this project "
  "adopted. Section 3.2 describes how.", indent=True)
P("Bench-Capon et al. (2012) survey twenty-five years of the International "
  "Conference on Artificial Intelligence and Law. They show that isomorphism "
  "between the legal source and the encoded rule remains the central "
  "methodological commitment of the field. Their survey is useful for what it "
  "reveals about scope. The literature concentrates on representing and "
  "reasoning about provisions, and much less on binding a live administrative "
  "decision to one.", indent=True)
P("Palmirani and Vitali (2011) address the representation of legislative text "
  "itself through the Akoma Ntoso standard, which includes point-in-time "
  "versioning of provisions. This is the closest work in the strand to the "
  "dated registry used here. The difference matters. Akoma Ntoso represents the "
  "text and its versions faithfully, but it adjudicates nothing. It has no "
  "reasoning engine and no decision bound to a version. Hoekstra et al. (2007) "
  "supply the LKIF Core ontology of basic legal concepts, intended to make such "
  "encodings portable across jurisdictions. The vocabulary is abstract, and "
  "concrete regulation still takes substantial effort to encode.", indent=True)
P("On compliance specifically, Governatori and Rotolo (2010) formalise "
  "business process compliance using defeasible logic, separating obligations "
  "that may be overridden from those that may not. That distinction maps onto "
  "the problem of ranking a binding RBI direction above a state advisory above "
  "a lender's internal policy. This project implements that ranking as a "
  "legal-weight attribute carried by every instrument. Hashmi et al. (2018) "
  "survey the field and name one open problem that matters here. No compliance "
  "checker is sensitive to the version of the regulation in force at the time "
  "of the act.", indent=True)

H("2.2  Neuro-Symbolic Integration")
P("Besold et al. (2017) survey neural-symbolic learning and reasoning and "
  "classify architectures by how tightly the learned and symbolic components "
  "are coupled. Their taxonomy places this work. The coupling here is "
  "deliberately loose. The learned component proposes a ground, and the symbolic "
  "component is authoritative on every question of law.", indent=True)
P("d'Avila Garcez and Lamb (2023) argue that sound reasoning requires symbolic "
  "structure, not scale alone, and set out an agenda in which a learned "
  "component proposes and a symbolic component disposes. That division is the "
  "one adopted here. The strand supplies no guarantee about the direction in "
  "which the two components may disagree. This project had to add one. A "
  "reconciliation free to move an outcome either way can leave an applicant "
  "worse off than the lender's own decision. Section 3.4 explains why a "
  "compliance auditor cannot accept that, whatever its accuracy.", indent=True)

H("2.3  Explanation and Algorithmic Accountability")
P("Ribeiro et al. (2016) and Lundberg and Lee (2017) provide the dominant "
  "post-hoc attribution methods, LIME and SHAP. This project uses SHAP, but "
  "only to attribute the stand-in risk model, and never to justify a legal "
  "conclusion. Rudin (2019) gives the reason. Post-hoc explanation of a black "
  "box is the wrong instrument for high-stakes decisions, and an inherently "
  "interpretable model should be preferred. This project accepts that argument "
  "for the compliance layer, which is a rule base and not a model at all. "
  "Doshi-Velez and Kim (2017) show that interpretability must be defined "
  "against a task before it can be evaluated, and that shaped the evaluation "
  "design in Chapter 7.", indent=True)
P("On the legal and normative side, Barocas and Selbst (2016) show how "
  "facially neutral data practices reproduce disparate impact. This is how a "
  "credit-score requirement excludes a farmer who is statutorily entitled. The "
  "criterion is neutral on its face and discriminatory in effect against "
  "applicants with no credit history. Burrell (2016) separates three kinds of "
  "opacity and shows that technical explanation reaches only one of them. "
  "Goodman and Flaxman (2017) and Wachter et al. (2018) examine what a right to "
  "explanation can and cannot require. They conclude that a specific, "
  "actionable statement serves a data subject better than a feature-importance "
  "vector. The certificate designed here follows that conclusion. It names a "
  "clause, not a weight.", indent=True)

H("2.4  Agricultural Credit Exclusion in India")
P("The empirical basis for the problem is official, not academic. The National "
  "Sample Survey 77th round Situation Assessment of Agricultural Households "
  "(NSSO, 2021) covers 58,035 rural households. It is the authoritative "
  "measurement of where farm credit actually comes from by size class, and it "
  "supplies the evidence in Figure 1.1. The Agriculture Census 2015-16 All "
  "India Report gives an independent denominator of 146.45 million operational "
  "holdings, and an independent estimate of the small-and-marginal share. This "
  "project uses both as an external check on a corpus calibrated to the "
  "survey.", indent=True)
P("The Reserve Bank of India's own Internal Working Group to Review "
  "Agricultural Credit (2019) offers the regulator's diagnosis of the same "
  "problem. It states that tenant farmers, share croppers, oral lessees and "
  "landless labourers struggle to access institutional credit for want of "
  "documentary evidence of their activity. It recommends that banks not insist "
  "on land-title documents in states where digitised records are available to "
  "them. That recommendation is addressed to states and banks, and it comes "
  "with no monitoring instrument at the level of an individual refusal. That "
  "gap is the space this project occupies.", indent=True)

H("2.5  Findings of the Survey")
P("Table 2.1 sets out what each reviewed work establishes, and where it stops "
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
P("Across the sixteen works one space stays open. The legal-informatics strand "
  "can encode a provision, but it does not bind a live decision to it. Apart "
  "from the Akoma Ntoso versioning work, it does not model the date on which a "
  "provision was in force. The neuro-symbolic strand supplies architectures for "
  "coupling learning and reasoning, but no safety asymmetry, so it permits an "
  "integration that leaves an applicant worse off than the lender's own "
  "decision. The explanation strand produces attributions over a model's "
  "features. Those are not citable and cannot be checked by anyone who lacks "
  "the model. The empirical strand, including the regulator's own working "
  "group, documents the exclusion in detail and then recommends policy. It "
  "offers no instrument that operates on one refusal.", indent=True)
RICH([("No reviewed work produces, for an individual credit decision, a "
       "judgement bound to a named provision as it stood on the decision date, "
       "built so that no code path turns an approval into a refusal, and "
       "independently verifiable by a third party who holds neither the "
       "lender's model nor its data. Those three properties meet nowhere else, "
       "and that is the gap this project addresses.", True)], indent=True,
     space_before=6)
