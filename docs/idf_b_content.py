# -*- coding: utf-8 -*-
"""IDF-B content. Written in the inventor's voice, first person where that is
what an inventor would actually write. Every figure traces to the repository."""

TITLE = ("Date-bound adjudication of a credit refusal against dated regulatory "
         "instruments, with an offline-verifiable certificate of the provision "
         "applied")

FIELD = [
 "Computer-implemented regulatory compliance. The invention sits across four "
 "areas: applied logic programming over a versioned corpus of statutory "
 "instruments; neuro-symbolic integration, where a statistical model and a "
 "rule base are combined under a constraint on which one may override the "
 "other; cryptographic audit records; and agricultural and priority-sector "
 "credit administration in India.",
 "Indian Patent Classification is likely to fall under G06Q 40/02 (banking, "
 "finance), with G06N 5/02 (knowledge-based reasoning) and H04L 9/32 "
 "(cryptographic signatures and hash chains) as secondary.",
]

# ---- prior art: every number below was checked against Google Patents -------
PRIOR_ART = [
 ["#", "Reference, assignee, priority", "What it discloses", "Why it does not anticipate this invention"],
 ["1", "US 7,752,124 B2 — ICE Mortgage Technology (orig. Mavent), priority 2000-03-03, granted 2010-07-06, expired 2025-12-01",
  "Extracts loan data from a loan-origination system, assesses it against legal "
  "requirements at a server, stores the audit result, and prevents funding "
  "until non-compliance is corrected. Rules are derived from documented legal "
  "sources, written in plain English, then converted to machine syntax.",
  "The closest art, and the one I expect to be cited first. It holds one "
  "current rule set. It has no notion of which version of an instrument "
  "governed on the date the decision was taken, no ranking between a binding "
  "direction and a non-binding advisory, and it issues nothing to the "
  "applicant that a third party could verify. Expiry removes the infringement "
  "risk. It does not remove the novelty bar."],
 ["2", "US 9,818,087 B2 — ADP, LLC, priority 2008-10-15",
  "Effective-dated benefits administration domain model. Answers what an "
  "employee was entitled to as at a given date.",
  "The nearest art to date-bound entitlement, and I am citing it against "
  "myself rather than waiting for an examiner to find it. ADP effective-dates "
  "an employer's own plan definitions. There is no external instrument with a "
  "citable public identifier, no ranking between conflicting authorities, no "
  "third-party decision under audit, no block on an unlawful outcome, and no "
  "signed record issued to the affected person."],
 ["3", "US 7,412,417 B1 — loan compliance auditing system and method",
  "Audits loan files for compliance; competitor art in the same space as "
  "reference 1.",
  "Same limitation. Compliance is tested against the rule as configured, not "
  "against the instrument version in force on the decision date."],
 ["4", "US 11,922,495 B1 — Block, Inc., priority 2021-12-21",
  "Automated compliance and risk assessment in a lending platform.",
  "Scores and flags. It does not bind an outcome to a numbered clause of a "
  "named instrument, and produces no independently verifiable artefact."],
 ["5", "US 12,050,975 B2 — Discover Financial Services, priority 2020-05-06",
  "Machine-learning models applied to credit decisioning with explanation "
  "output.",
  "Explanation is feature attribution over the model. An attribution is not a "
  "provision and cannot be checked by anyone who lacks the model."],
 ["6", "US 10,339,537 B2 — Tata Consultancy Services, priority 2016-02-16",
  "Regulatory compliance monitoring over financial transactions.",
  "Monitors at portfolio level. Does not adjudicate an individual refusal, and "
  "has no temporal selection of the governing instrument."],
 ["7", "US 12,561,629 B2 — IBM, priority 2022-01-27",
  "Natural-language processing of regulatory text to extract obligations.",
  "Extraction, not adjudication. Produces candidate obligations for a human; "
  "decides no case and issues no record."],
 ["8", "US 11,213,948 B2 — Accenture Global Solutions, priority 2018-11-09, granted 2022-01-04",
  "Detects that regulatory text has changed and propagates the change.",
  "Detects that a rule changed. It does not select which version governed a "
  "past act, which is the opposite direction of travel."],
 ["9", "US 2025/0259041 A1 and US 2025/0259082 A1 — QOMPLX LLC, priority 2024-02-08",
  "Deontic reasoning over regulatory obligations, with quantum-inspired "
  "search in the sibling application.",
  "Reasons about obligations in the abstract. No dated instrument registry, no "
  "one-directional constraint, no certificate."],
 ["10", "US 12,299,140 B2 — Citibank N.A., priority 2023-01-19",
  "Compliance data governance across banking systems.",
  "Governance of data about compliance, not adjudication of one decision "
  "against a dated provision."],
 ["11", "WO 2023/014985 A1 — Intel, priority 2021-08-06",
  "Policy enforcement using hardware-rooted attestation.",
  "Attests that a computation ran as specified. It says nothing about whether "
  "the rule applied was the rule in force."],
 ["12", "US 11,960,981 B2 — ZestFinance, priority 2018-03-09",
  "Fair-lending analysis and adverse-action reason generation from a model.",
  "Generates an adverse-action reason from the model. This invention tests a "
  "reason the lender already recorded against a statutory provision, which is "
  "the reverse operation."],
 ["13", 'Sergot, Sadri, Kowalski et al., "The British Nationality Act as a '
        'Logic Program", CACM 29(5), 1986',
  "Statute rendered as an executable Prolog program; the founding work on "
  "isomorphic encoding of law.",
  "Encodes one version of one Act. No temporal registry, no live decision "
  "bound to it, no verifiable output. Academic prior art rather than a "
  "competing product."],
 ["14", "Palmirani and Vitali, Akoma Ntoso (OASIS LegalDocML), 2011 onward",
  "XML standard for legislative documents, including point-in-time versioning "
  "of provisions.",
  "Represents the text and its versions. It adjudicates nothing, has no "
  "reasoning engine, and binds no decision."],
 ["15", "W3C Verifiable Credentials Data Model; and India's ULI, OCEN, Account "
        "Aggregator and AgriStack rails",
  "Cryptographically signed, independently verifiable claims about a subject, "
  "and the national digital-lending plumbing that would carry them.",
  "Not prior art to the claim, but the question any Indian examiner or "
  "reviewer will ask, so I am answering it here. A verifiable credential "
  "attests that a fact is true. This certificate attests that a decision was "
  "adjudicated against a named provision in force on a named date, and records "
  "how much authority that provision carried."],
]

PRIOR_ART_NOTE = (
 "Every patent number above was checked against Google Patents and resolves to "
 "the document described, with the priority date given. The obviousness hazard "
 "I am most worried about is not any single reference. Effective-dated rows are "
 "ordinary practice in payroll, insurance and ERP systems and have been for "
 "decades. Naming that myself is better than leaving it for an examiner to "
 "raise.")

SUMMARY = [
 "Indian banking law already protects the smallest farmers. The Reserve Bank "
 "of India's Master Circular on the Kisan Credit Card Scheme covers tenant "
 "farmers, oral lessees and share croppers by name, at paragraph 4. Collateral "
 "may not be demanded below a stated ceiling. A concessional rate is payable "
 "under the interest subvention scheme. None of this is ambiguous and none of "
 "it is secret.",

 "The 77th round of the National Sample Survey covered 58,035 rural "
 "households. A cultivator holding less than a hundredth of a hectare draws "
 "28.0 per cent of credit from institutional sources and 56 per cent from "
 "moneylenders. A holder of four to ten hectares draws 80.5 per cent from "
 "institutions. That is a gap of fifty-two points, running in the opposite "
 "direction to the priority-sector obligation the rules impose.",

 "So the gap is not in the rule. What is missing is any mechanism that checks "
 "whether one refusal obeyed the rule that governed it on the day it was "
 "taken. Supervision works on aggregates: a shortfall against a target, a "
 "penalty on a bank. An aggregate never tells one farmer whether the reason he "
 "was given was permitted.",

 "Two properties of the problem defeat a purely statistical approach, and they "
 "are the reason this invention is shaped the way it is. First, compliance is "
 "not a prediction. Given correct facts and a correct reading, the provision "
 "settles the matter; a model that is right ninety-five per cent of the time "
 "is simply wrong in one case in twenty with no way of saying which. Second, "
 "the law moves on dates. The collateral-free ceiling was Rs 1,60,000 until 1 "
 "January 2025 and Rs 2,00,000 after it. The same conduct is lawful on one "
 "day and a breach on the next, and a model trained on past decisions has no "
 "representation of that boundary at all.",

 "What I have built takes the ground a lender recorded for refusing an "
 "application, tests that ground against the instrument in force on the "
 "decision date, ranks a binding direction above a state advisory above the "
 "lender's own policy, stops the refusal before it issues if the ground is not "
 "permitted, and hands the applicant a signed certificate naming the clause, "
 "the circular, the legal weight and the date of law applied. Verification "
 "needs the certificate and a 32-byte public key. It does not need the bank's "
 "model, the bank's data, the bank's cooperation, or a network connection.",

 "The novelty I am claiming is a narrow conjunction, not a list of parts. "
 "Selecting an instrument version by the decision date is one half. "
 "Cryptographically binding the identifier of the version actually applied "
 "into a tamper-evident record issued to the affected party is the other. "
 "Effective-dating on its own does not give you that. Hash-chaining on its own "
 "does not give you that. I could not find anything in the art that gives you "
 "both, and the consequence is specific: the adjudication can be re-verified "
 "years later against the law that actually governed it, by someone who was "
 "not party to it.",
]

OBJECTIVES = [
 "Encode the governing instruments for Kisan Credit Card eligibility, "
 "priority-sector classification, the collateral-free ceiling and interest "
 "subvention as an executable rule base, with every encoded provision checked "
 "word by word against the published circular.",
 "Give every instrument its own validity window, so that a decision is judged "
 "against the law of the day it was taken rather than the law of today.",
 "Bind every assessment to a citable clause of a named instrument instead of "
 "to a score.",
 "Guarantee by construction that the system can stop an unlawful refusal and "
 "can never create one. A compliance auditor that is able to turn an approval "
 "into a refusal is unsafe at any accuracy.",
 "Rank conflicting sources of authority, so that a binding RBI direction "
 "overrides a state advisory, which overrides the lender's internal policy.",
 "Issue a certificate that a third party can verify offline, holding neither "
 "the lender's model nor its data.",
 "Make an assessment reproduce exactly after the registry has been extended "
 "with later law, so that a record issued years ago can still be checked "
 "against the law that governed it.",
]

PRINCIPLE = [
 "An application, the lender's decision, the ground recorded for a refusal and "
 "the date of the decision go in. A lawful outcome, the provision that settles "
 "it, and a signed certificate come out.",

 "The statistical component is a gradient-boosted model standing in for the "
 "risk engine a lender already runs. I claim nothing for it. Its only role in "
 "the compliance path is to supply a candidate ground where the lender "
 "recorded none, and that case is marked as inferred on the face of the "
 "certificate.",

 "The symbolic component is a rule base over a registry of dated instruments. "
 "A rule never names a circular directly. It names a clause family, and the "
 "registry resolves which circular governed on the decision date. That one "
 "level of indirection is what makes the system temporally correct, and it is "
 "also what lets a later circular be added as a registry entry rather than as "
 "a code change.",

 "The two meet exactly once, at a gate, and the direction of that meeting is "
 "constrained. Where the lender approved, the approval stands untouched. Where "
 "the lender refused and the recorded ground is impermissible under a "
 "provision in force, the refusal is converted to mandatory human review. "
 "There is no path from approve to deny. This is a property of the control "
 "flow rather than a threshold that could be tuned the wrong way.",

 "The certificate is signed with Ed25519 and chained with SHA-256, each record "
 "carrying the hash of the one before it, so altering any stored field breaks "
 "the chain from that point forward. The key identifier sits inside the signed "
 "payload, which means a record cannot later be re-attributed to a different "
 "key.",
]

DESCRIPTION_INTRO = [
 "The system is built in six layers. Figure 1 shows how they connect; the "
 "numbered paragraphs below describe each one and say which parts I am "
 "asking to protect.",
]

DESCRIPTION = [
 ("1. Ground resolution",
  "The ground is the reason the refusal rests on. A recorded adverse-action "
  "code from the lender always wins. Where the lender wrote free text instead "
  "of a code, a text classifier may read a ground from it, but only above a "
  "confidence floor derived from held-out data; below that floor it stays "
  "silent and the text passes through untested. Where no reason was recorded "
  "at all, the risk model's largest contributing factor is used and the "
  "certificate records the ground as inferred. The order matters and is part "
  "of the claim: what the lender said is tested before anything the system "
  "guesses."),

 ("2. The dated instrument registry",
  "Each instrument is stored with its citation, issue date, the window during "
  "which it was in force, its legal weight and the status of its source. "
  "Fourteen instruments are currently encoded, spanning 2010 to 2027, and all "
  "seven rule families have at least two versions with a supersession chain "
  "between them. Because the registry is declared dynamic, a later circular "
  "can be loaded at run time without altering the payload hash of any "
  "certificate already issued. Figure 2 shows the same application judged "
  "under two different sets of instruments."),

 ("3. Entitlement derivation and breach detection",
  "Rules written in SWI-Prolog derive eligibility, priority-sector "
  "entitlement, small-and-marginal classification, collateral-free status and "
  "the effective rate, then collect every breach that holds. Breaches are "
  "reported even where the lender approved, because a loan can be granted and "
  "still carry an unlawful collateral demand or an overcharged rate."),

 ("4. The one-directional gate",
  "Described above. Figure 3 shows the control flow and the absence of any "
  "path from approve to deny."),

 ("5. The certificate and the ledger",
  "Each assessment is serialised to a payload carrying the final decision, the "
  "controlling clause, its citation and date, the legal weight, the ground and "
  "where the ground came from, the breaches found, the law-as-at date and the "
  "redressal channel. The payload is hashed with the previous record's hash "
  "and signed. Records are appended to a ledger that is never rewritten. A "
  "dated key registry supports rotation and revocation; a revoked key does not "
  "invalidate past records, and the verifier reports the revocation rather "
  "than hiding it, which is what a grievance officer actually needs."),

 ("6. Verification, and two readers",
  "Verification takes a certificate and a public key and returns one of three "
  "answers: intact, altered, or unattributable. The third state matters. A "
  "record signed by a key the verifier does not hold is not the same thing as "
  "a record that has been tampered with, and conflating them would be a defect "
  "in its own right. Two interfaces consume the output. A caseworker console "
  "shows clause identifiers, the registry and the ledger. A separate page "
  "renders the certificate for the applicant on a phone, in five languages, "
  "with a QR code an officer can scan. The citation is deliberately left in "
  "English in every language, because a translated circular number is useless "
  "to the officer who has to look it up."),
]

VALIDATION_INTRO = [
 "Everything below was produced by running the system. The evaluation is "
 "organised so that the strongest evidence is the kind that can genuinely "
 "fail, and I have tried to report the weak evidence as weak.",
]

VALIDATION_TABLE = [
 ["Track", "What it tests", "Result"],
 ["A. Independent golden cases",
  "22 cases with expected outcomes written by hand from the circular text "
  "before the engine was run", "22 of 22"],
 ["B. Corpus consistency",
  "The Prolog engine against an independent Python mirror over 1,000 "
  "applications", "100% on all nine core measures"],
 ["C. Certificate integrity",
  "100 mutations across six payload and envelope fields", "100 of 100 detected"],
 ["D. Temporal correctness",
  "The governing clause at every registry date boundary, and the outcome by "
  "date", "53 of 53, and 13 of 13"],
 ["E. Corpus calibration",
  "Corpus marginals against NSS 77 and the Agriculture Census 2015-16",
  "largest deviation 0.94 points; small-and-marginal share 87.95% against a "
  "published 86.07%"],
 ["F. Reproducibility",
  "An assessment re-run after the registry has been extended with later law",
  "5 of 5, payload byte-identical"],
 ["Gate behaviour",
  "Whether protection fires when it should, and whether an approval is ever "
  "worsened", "56 of 56 protected; 665 of 665 approvals untouched"],
 ["Risk model benchmark",
  "The stand-in model on real repayment outcomes (UCI German Credit, n=1000)",
  "AUC 0.8219; in-domain against a modelled label, AUC 0.65"],
 ["Latency", "Single audit, warm engine, 200 runs", "5.4 ms median, 6.0 ms at p95"],
 ["Automated tests", "Unit, regression and property tests across every module",
  "345 passing"],
]

VALIDATION_NOTES = [
 "Two of those numbers need qualifying, and I would rather do it here than be "
 "asked. The 100 per cent figures in track B are two implementations of one "
 "reading of the circulars agreeing with each other. That is a consistency "
 "check, not external validation. It did catch a real defect, so it earns its "
 "place, but the 22 golden cases are where the engine can actually be shown "
 "wrong. And the in-domain AUC of 0.65 is measured against a label this "
 "project generated, so it says nothing about the world; only the German "
 "Credit figure is measured on outcomes I did not produce.",

 "Rule provenance was checked separately. Twenty-five encoded items were "
 "compared word by word with the downloaded circulars. Twenty-three matched "
 "exactly. The two that did not were both real defects in my code: paragraph "
 "9.4(iii) of the priority-sector directions had lost its published "
 "qualifier, so a share cropper farming twenty hectares was being classified "
 "as small or marginal, and the subvention allied-activity ceiling had been "
 "narrowed to two named activities where the circular leaves the list open.",

 "Nineteen defects were found and fixed in total, each with a regression test. "
 "The one worth recording in a patent document is defect 16, because it "
 "defeated the purpose of the system without producing an error. Dates are "
 "compared as text, which is correct for ISO format. A decision date written "
 "01/09/2026, the ordinary Indian format, sorted before every instrument in "
 "the registry. No law was in force, no protection applied, and a tenant "
 "farmer refused for having no land title was left refused. Non-ISO dates are "
 "now rejected rather than guessed at, and twenty-six tests cover it. Four of "
 "the nineteen shared that shape: a silent fallback where there should have "
 "been a refusal.",

 "Eight fact patterns reconstructed from reported incidents were also run. Six "
 "are addressed. Two are not, and both are documented rather than quietly "
 "dropped: Tamil Nadu has no standing direction equivalent to Karnataka's, so "
 "I did not invent one, and a cooperative society's demand for a no-objection "
 "certificate is not a reason at all, so a reason-based auditor cannot see it. "
 "That second one is a limit of the whole approach rather than a missing rule, "
 "and I think it belongs in the disclosure.",
]

PROTECTION_INTRO = [
 "I am asking for protection on the conjunction below, not on any element "
 "taken alone. Each element on its own is old, and I would expect an examiner "
 "to say so. What I believe is new is the combination and the technical "
 "consequence it produces.",
]

PROTECTION = [
 ("A. Principal claim",
  "A computer-implemented method of adjudicating a credit decision in which "
  "(i) a ground recorded by the lender for refusing an application is received "
  "together with the date of the decision; (ii) a version of a regulatory "
  "instrument is selected from a registry by that decision date rather than by "
  "the current date; (iii) the recorded ground is tested against a clause of "
  "the selected version; (iv) where two instruments speak to the same "
  "question, the one carrying greater legal weight governs; (v) where the "
  "ground is impermissible, the refusal is blocked before issuance and "
  "substituted by a review outcome, with no transition available in the "
  "opposite direction; and (vi) an identifier of the instrument version "
  "actually applied, its legal weight and the date of law applied are bound "
  "into a hash-chained, digitally signed record issued to the applicant and "
  "verifiable without access to the lender's model or data."),

 ("B. The one-directional constraint as a structural feature",
  "That the reconciliation step is incapable, by construction rather than by "
  "configuration, of producing an outcome worse for the applicant than the "
  "lender's own decision. I regard this as independently claimable because it "
  "is what makes the system safe to place in front of a live lending decision, "
  "and because the obvious implementations of a rules-plus-model "
  "reconciliation do not have it."),

 ("C. Three-state verification",
  "Distinguishing a record that has been altered from one that cannot be "
  "attributed because the verifying party does not hold the signing key, and "
  "reporting the two differently. Collapsing them into a single failure state "
  "is the obvious implementation and it is wrong, because it tells a grievance "
  "officer that a record was tampered with when it was not."),

 ("D. Reproducibility across registry extension",
  "That extending the registry with instruments issued after an assessment "
  "leaves the payload of that assessment byte-identical on re-run. This is "
  "what allows a years-old certificate to be re-verified against the law that "
  "governed it, and it is the practical point of the whole arrangement."),

 ("E. Ground provenance on the face of the record",
  "Recording whether the ground tested came from the lender's own code, from "
  "an automated reading of the lender's free text, or from attribution over a "
  "model, and ranking those sources, so that a reader of the certificate can "
  "tell how much the finding is worth."),
]

PROTECTION_NOTE = [
 "On Section 3(k), which is where an Indian application of this kind lives or "
 "dies. The computer-programme limb is qualified by the words per se and "
 "yields to a demonstrated technical effect, following Ferid Allani. The "
 "business-method limb is not so qualified, and the CRI Guidelines are clear "
 "that where the substance of the claim is a financial activity it is excluded "
 "even if a technical solution is involved. An argument resting on technical "
 "effect alone therefore answers the wrong limb. The framing I intend to take "
 "into the specification is that the technical problem solved is the "
 "verifiable reconstruction of a past adjudication under a superseded rule "
 "version, which is a problem about records and their integrity over time, not "
 "about lending. The lending context is where it was built and tested; it is "
 "not what is claimed.",

 "I expect a First Examination Report raising 3(k). That is normal for this "
 "subject matter and answerable, not a failure. Before filing I intend to "
 "commission a professional InPASS and Espacenet search, and to settle "
 "inventorship and assignment in writing with the institute's IP cell.",
]

TRL = {
 "level": 4,
 "text": [
  "TRL 4. The system is validated in a laboratory setting. It runs end to end, "
  "the evaluation above is reproducible from the repository, and the rule base "
  "has been checked against the published circulars.",
  "What it is not is validated against live lender decision records. No such "
  "dataset is public anywhere in India, and obtaining one needs an "
  "institutional arrangement with a lead bank or NABARD. That is the step from "
  "TRL 4 to TRL 5, and it is a data-access problem rather than a programming "
  "one. I would rather state that plainly than claim a readiness level the "
  "evidence does not support.",
 ],
}

FIGURES = [
 ("docs/diagrams_bw/fig1_architecture_bw.png",
  "Figure 1. System architecture. The statistical and symbolic components meet "
  "once, at the gate.", 6.0),
 ("docs/diagrams_bw/fig6_temporal_bw.png",
  "Figure 2. The same application judged under the instruments in force on two "
  "different dates.", 6.0),
 ("docs/diagrams_bw/fig2_gate_bw.png",
  "Figure 3. The one-directional gate. No path leads from approve to deny.",
  5.2),
 ("docs/diagrams_bw/fig3_certificate_bw.png",
  "Figure 4. Certificate structure and the hash chain that makes alteration "
  "detectable.", 5.6),
]
