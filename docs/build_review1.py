# -*- coding: utf-8 -*-
"""Build the SWE3004 Review-1 document for KisanCert.

Follows the prescribed MTECH_SE_Review_1 format exactly: A4, 1 inch margins,
the VIT header block, the numbered section order, the four-column literature
survey table, and a footer carrying the page number (compulsory).

Usage:  python3 docs/build_review1.py [output.docx]
"""
import os
import sys

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
DIAG = os.path.join(HERE, "diagrams")
ASSETS = os.path.join(HERE, "review1_assets")
# Written into docs/ beside the other documents. (It used to default to a folder outside this
# repository, which a plain re-run would silently overwrite.)
DEFAULT_OUT = os.path.join(HERE, "SWE3004_Review1_KisanCert_22MIS0340.docx")

REGNO = "22MIS0340"
NAME = "Hariharan S"

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

# A4 with 1 inch margins, matching the template
sec = doc.sections[0]
sec.page_width = Inches(8.27)
sec.page_height = Inches(11.69)
for m in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
    setattr(sec, m, Inches(1))


# ---------- helpers ----------
def para(text="", size=12, bold=False, align=None, space_after=6, italic=False,
         color=None, style=None):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_after = Pt(space_after)
    if align == "c":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "j":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if text:
        r = p.add_run(text)
        r.bold = bold; r.italic = italic; r.font.size = Pt(size)
        r.font.name = "Times New Roman"
        if color:
            r.font.color.rgb = color
    return p


def heading(text, size=12):
    """Bold section heading, matching the template's plain bold style."""
    return para(text, size=size, bold=True, align="j", space_after=6)


def bullets(items, size=12):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = p.add_run(it); r.font.size = Pt(size); r.font.name = "Times New Roman"


def shade(cell, hexc):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexc)
    tcPr.append(sh)


def setc(cell, text, bold=False, size=10, align=None):
    cell.text = ""
    p = cell.paragraphs[0]
    if align == "c":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "j":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for i, line in enumerate(str(text).split("\n")):
        r = (p if i == 0 else cell.add_paragraph()).add_run(line)
        r.bold = bold; r.font.size = Pt(size); r.font.name = "Times New Roman"


def figure(fname, caption, width_in=6.0):
    path = os.path.join(DIAG, fname)
    if not os.path.exists(path):
        raise SystemExit(f"missing diagram: {path}")
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(3)
    p.add_run().add_picture(path, width=Inches(width_in))
    para(caption, size=11, bold=True, align="c", space_after=10)


def add_field(paragraph, instr):
    """Insert a Word field such as PAGE or NUMPAGES."""
    r1 = OxmlElement("w:r"); f1 = OxmlElement("w:fldChar")
    f1.set(qn("w:fldCharType"), "begin"); r1.append(f1)
    r2 = OxmlElement("w:r"); t = OxmlElement("w:instrText")
    t.set(qn("xml:space"), "preserve"); t.text = instr; r2.append(t)
    r3 = OxmlElement("w:r"); f3 = OxmlElement("w:fldChar")
    f3.set(qn("w:fldCharType"), "end"); r3.append(f3)
    for r in (r1, r2, r3):
        paragraph._p.append(r)


# ---------- footer with page number (compulsory) ----------
footer = sec.footer
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = fp.add_run(f"{REGNO} – {NAME}    Software Design and Development Project    Page | ")
run.font.size = Pt(9); run.font.name = "Times New Roman"
add_field(fp, " PAGE ")
r2 = fp.add_run(" / "); r2.font.size = Pt(9); r2.font.name = "Times New Roman"
add_field(fp, " NUMPAGES ")

# ---------- title page ----------
logo = os.path.join(ASSETS, "image1.jpeg")
if os.path.exists(logo):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    p.add_run().add_picture(logo, width=Inches(3.1))

para("School of Computer Science Engineering and Information Systems", 16, True, "c", 2)
para("Fall Semester 2026-2027", 16, True, "c", 10)
para("Department of Software and Systems Engineering", 14, True, "c", 2)
para("SWE3004 - Software Design and Development Project", 14, True, "c", 2)
para("Review - 1", 14, True, "c", 2)
para("Date: 12.8.2026", 14, True, "c", 18)

para("KisanCert: A Neuro-Symbolic Entitlement-Compliance Auditor for "
     "Priority-Sector Agricultural Credit with Verifiable Statutory Compliance Certificates",
     19, True, "c", 16)

para(f"{REGNO} - {NAME}", 12, True, "c", 18)

para("Under the Guidance of", 12, True, "c", 2)
para("Dr. Priya V", 12, True, "c", 2)
para("Designation", 12, True, "c", 2)
para("SCORE", 12, True, "c", 30)

para("", 12, space_after=24)
para("     Guide Signature with date", 12, True, space_after=4)
para("     Dr. Priya V", 12, space_after=30)

para("Internal Examiner - 1                              Internal Examiner - 2",
     12, True, "c", 4)
para("Signature                                                      Signature",
     12, True, "c", 6)

doc.add_page_break()

# ---------- abstract ----------
heading("ABSTRACT:")
para("Banks in India refuse Kisan Credit Card and priority-sector farm loans to farmers who "
     "are legally entitled to them, most often because an automated scoring model reads a thin "
     "credit file as high risk. The rules do not permit this. A registered card holder whose "
     "crop loan sits within the Modified Interest Subvention Scheme ceiling of Rs 3,00,000 "
     "holds an entitlement, loans up to Rs 2,00,000 require no collateral under RBI/2024-2025/96, "
     "and the Kisan Credit Card Master Circular covers tenant farmers and share croppers, so a "
     "missing land title is not a lawful ground either. Existing systems cannot help. A credit "
     "model predicts a default probability and an attribution method such as SHAP reports which "
     "input moved that probability, but neither asks whether the refusal is lawful, neither names "
     "the provision that settles the question, and neither can stop the refusal before it reaches "
     "the farmer. This project builds KisanCert, which pairs a gradient-boosted risk model with a "
     "SWI-Prolog rule base encoding the governing circulars. It identifies the controlling "
     "provision for every decision, blocks a refusal that rests on an impermissible ground, and "
     "issues a hash-chained, digitally signed compliance certificate the farmer can carry to a "
     "grievance forum and any party can verify offline.", 12, align="j", space_after=8)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
r = p.add_run("Keywords: "); r.bold = True; r.font.size = Pt(12); r.font.name = "Times New Roman"
r2 = p.add_run("Neuro-Symbolic Artificial Intelligence; Explainable AI; Kisan Credit Card; "
               "Priority Sector Lending; Regulatory Technology; Constraint-Gated Inference; "
               "Verifiable Compliance Certificate; Agricultural Finance.")
r2.font.size = Pt(12); r2.font.name = "Times New Roman"

# ---------- 1 introduction ----------
heading("1. INTRODUCTION:")
para("Agricultural credit in India is delivered largely through the Kisan Credit Card scheme, "
     "which now covers more than seven crore accounts. Lending under the scheme is governed by a "
     "body of Reserve Bank of India instruments that give the borrower specific, measurable "
     "rights: a collateral-free ceiling, a subvented interest rate, and eligibility that reaches "
     "farmers who hold no land title of their own. As lenders automate underwriting, decisions "
     "that once involved a branch officer reading a file are now produced by statistical models "
     "trained on historical repayment data.", 12, align="j")
para("That shift creates a gap the existing tooling does not close. A model trained on history "
     "learns that thin credit files default more often, and it applies that pattern to farmers "
     "the regulation protects precisely because their files are thin. When the model refuses, the "
     "explanation available to the bank is statistical: a ranked list of the features that moved "
     "the score. A regulator cannot audit such an explanation, a farmer cannot appeal against it, "
     "and nothing in the pipeline asks whether the refusal was permitted in the first place.", 12, align="j")
para("This project treats that as an engineering problem rather than a policy one. If the rules "
     "are written down and measurable, they can be encoded as executable logic and evaluated "
     "against each decision. The result is a system that does not merely explain an automated "
     "refusal but tests it against the governing provision, prevents it when the ground is "
     "impermissible, and leaves behind a record that can be verified independently.", 12, align="j")

# ---------- 2 problem statement ----------
heading("2. PROBLEM STATEMENT:")
para("Automated credit decisions in Indian agricultural lending cannot presently be shown to "
     "comply with the regulation that governs them. Three specific failures follow.", 12, align="j")
bullets([
    "An explanation produced by feature attribution reports which variable moved a score. It "
    "does not identify the statutory provision that decides whether the outcome was lawful, so "
    "it cannot be used by a regulator, a grievance officer, or the farmer.",
    "Every existing method is descriptive and operates after the decision has been made. None "
    "can prevent a refusal that rests on a ground the rules disallow, such as a credit score "
    "used against an entitled farmer or a missing land title used against a tenant cultivator.",
    "Breaches that accompany an approval go unnoticed altogether. A loan may be sanctioned while "
    "collateral is demanded below the statutory ceiling, or interest is charged above the "
    "concessional rate, and no part of the pipeline records the fact.",
])
para("The problem this project addresses is therefore to determine, for each automated "
     "agricultural credit decision, the controlling regulatory provision; to block the decision "
     "when it rests on an impermissible ground; and to produce tamper-evident proof of that "
     "assessment which can be verified without access to the lender's model or data.", 12, align="j")

# ---------- 3 objectives ----------
heading("3. OBJECTIVES:")
bullets([
    "To encode the Kisan Credit Card, Priority Sector Lending and Modified Interest Subvention "
    "provisions as executable Prolog predicates in which every clause resolves to a citable RBI "
    "instrument carrying a date and a legal weight.",
    "To extract the ground on which an automated model refused an application and test that "
    "ground against the provision governing it, identifying the controlling clause for the case.",
    "To implement a constraint gate that blocks a refusal resting on an impermissible ground "
    "before it is issued and escalates the case to mandatory human review.",
    "To detect breaches that persist alongside an approval, specifically a collateral demand "
    "below the Rs 2,00,000 ceiling and interest charged above the concessional rate.",
    "To generate a hash-chained and digitally signed compliance certificate that any party can "
    "verify offline, and to rank a binding RBI direction above a state advisory where both apply.",
    "To evaluate the system against cases derived independently from the instrument text, and to "
    "report the limits of the approach honestly alongside its results.",
])

# ---------- 4 scope ----------
heading("4. SCOPE OF THE PROJECT:")
para("The work covers the following.", 12, align="j")
bullets([
    "Short-term crop loans and allied-activity loans advanced through the Kisan Credit Card "
    "scheme, together with the priority-sector and interest-subvention provisions that govern them.",
    "A rule base covering owner cultivators, tenant farmers, oral lessees, share croppers, and "
    "members of self-help and joint-liability groups.",
    "A working prototype comprising the risk model, the rule engine, the gate, the certificate "
    "ledger, a verification service, and a browser interface, evaluated on public and "
    "rule-consistent synthetic data.",
])
para("The following are outside the scope of this project.", 12, align="j")
bullets([
    "Term loans, gold loans, and non-agricultural retail lending.",
    "Integration with a live core banking system, and the use of real borrower records, since no "
    "loan-level Kisan Credit Card dataset is publicly available.",
    "Any determination of whether the facts supplied on an application are true. The certificate "
    "attests that a record has not been altered since it was issued, not that its inputs were "
    "accurate.",
])

# ---------- 5 proposed system ----------
heading("5. PROPOSED SYSTEM:")
para("The proposed system audits an automated lending decision rather than producing one. It is "
     "organised in six layers.", 12, align="j")
bullets([
    "Layer 1, neural. A gradient-boosted classifier over tabular application features returns a "
    "default probability, and its contribution vector gives the leading ground for a refusal. "
    "This layer stands in for the lender's existing engine and is deliberately ordinary.",
    "Layer 2, symbolic. A SWI-Prolog rule base derives eligibility, priority-sector entitlement, "
    "collateral-free status, subvention eligibility, the effective rate, the controlling "
    "provision, and every breach that holds. An instrument registry maps each clause to a real "
    "circular with its date and legal weight.",
    "Layer 3, gate. Where the lender refused and the lawful outcome is not refusal, the refusal "
    "is marked unlawful and the gate substitutes the lawful outcome, so the impermissible "
    "refusal never leaves the system.",
    "Layer 4, certificate. The outcome is appended to a ledger, hashed together with the previous "
    "record, and signed with an Ed25519 key.",
    "Layer 5, verification. A verifier recomputes the hash and checks the signature; a chain "
    "verifier re-walks the ledger and reports the first broken link. Neither needs the lender's "
    "model or data.",
    "Layer 6, interface. A service exposes audit, verify and ledger-verify endpoints and serves a "
    "browser form for a caseworker.",
])

# ---------- 6 literature survey ----------
heading("6. LITERATURE SURVEY:")
para("Twenty peer-reviewed works were reviewed across four groups: agricultural and rural credit "
     "scoring, explainability in credit decisions, benchmarking of credit models, and "
     "neuro-symbolic methods including the older tradition of encoding legislation as executable "
     "logic. Each entry below was verified against its publisher record before inclusion. "
     "References follow APA format in the final section.", 12, align="j", space_after=8)

lit = [
 ("Panja & Chowdhury (2026). Contextual agricultural credit scoring model (CACSM) for the Kisan "
  "Credit Card scheme in India. IIMB Management Review.",
  "Directly addresses KCC lending in India; combines NLP on application text with machine "
  "learning; reports strong predictive accuracy with a repayment-intention score.",
  "Produces a score only. It never tests whether a refusal is lawful, cites no governing "
  "provision, cannot stop a refusal, and leaves no verifiable record."),
 ("Chai, Abedin, Yang & Shi (2025). Farmers' credit risk evaluation with an explainable hybrid "
  "ensemble approach. Pacific-Basin Finance Journal.",
  "Focuses on farmers in microfinance; hybrid ensemble improves accuracy; adds feature "
  "importance so a decision is not wholly opaque.",
  "Explains a statistical score rather than a legal outcome. No rule engine, no entitlement "
  "test, and no mechanism to prevent an unlawful refusal."),
 ("Kumar, Sharma & Mahdavi (2021). Machine learning technologies for digital credit scoring in "
  "rural finance: a literature review. Risks.",
  "Systematic view of rural credit scoring; identifies alternative-data sources useful where "
  "credit histories are thin.",
  "A review rather than a system. It records the thin-file problem without offering a legal or "
  "technical remedy."),
 ("S & Singh (2025). Effectiveness of financial inclusion programmes for agricultural "
  "households: a case of the Kisan Credit Card. Indian Journal of Agricultural Sciences.",
  "Empirical evidence on KCC uptake and its effect on farm households; useful grounding for the "
  "scale of the scheme.",
  "Economic study with no computational component; offers no method for assessing an individual "
  "lending decision."),
 ("Sergot, Sadri, Kowalski, Kriwaczek, Hammond & Cory (1986). The British Nationality Act as a "
  "logic program. Communications of the ACM.",
  "Foundational demonstration that a statute can be represented as executable Prolog and queried "
  "for entitlement; establishes the law-as-logic method this project builds upon.",
  "Reasons over facts supplied by a person. There is no machine-learning decision to audit, no "
  "ground extracted from a model, no gate, and no signed artifact."),
 ("Barredo Arrieta et al. (2020). Explainable Artificial Intelligence (XAI): concepts, "
  "taxonomies, opportunities and challenges toward responsible AI. Information Fusion.",
  "The most cited survey of XAI; organises post-hoc methods and argues that explanations must be "
  "framed for a specific audience.",
  "Remains within statistical explanation. It does not connect an explanation to a legal "
  "provision or to any enforcement action."),
 ("Dastile & Celik (2021). Making deep learning-based predictions for credit scoring "
  "explainable. IEEE Access.",
  "Applies explainability specifically to deep credit models; open access and reproducible.",
  "The output is an attribution over features, which cannot serve as a ground of appeal or be "
  "audited by a regulator."),
 ("Dastile, Celik & Vandierendonck (2022). Model-agnostic counterfactual explanations in credit "
  "scoring. IEEE Access.",
  "Counterfactuals tell an applicant what change would flip the outcome, which is more "
  "actionable than a plain attribution.",
  "A counterfactual is still not a legal reason. It cannot show that a refusal breached a rule, "
  "and it cannot prevent the refusal."),
 ("Dastile, Celik & Potsane (2020). Statistical and machine learning models in credit scoring: a "
  "systematic literature survey. Applied Soft Computing.",
  "Comprehensive survey of credit-scoring methods and datasets; establishes the standard "
  "baselines used in this project.",
  "Concerned only with predictive performance; regulatory compliance is outside its scope."),
 ("Bueff et al. (2022). Machine learning interpretability for stress scenario generation in "
  "credit scoring based on counterfactuals. Expert Systems with Applications.",
  "Uses counterfactuals for regulatory stress testing, showing interpretability can serve a "
  "supervisory purpose.",
  "Operates at portfolio level for stress scenarios, not at the level of an individual "
  "borrower's legal entitlement."),
 ("Bücker, Szepannek, Gosiewska & Biecek (2022). Transparency, auditability and "
  "explainability of machine learning models in credit scoring. Journal of the Operational "
  "Research Society.",
  "Closest work on making credit models auditable; explicitly frames auditability as a "
  "requirement rather than a convenience.",
  "Auditability is achieved through interpretable modelling and documentation. No statutory "
  "provision is cited and no tamper-evident artifact is produced."),
 ("Lessmann, Baesens, Seow & Thomas (2015). Benchmarking state-of-the-art classification "
  "algorithms for credit scoring. European Journal of Operational Research.",
  "Rigorous benchmark across many classifiers and datasets; the standard reference for expected "
  "performance.",
  "Purely a performance comparison, with no treatment of explanation or of regulatory "
  "constraints."),
 ("Gunnarsson, vanden Broucke, Baesens, Óskarsdóttir & Lemahieu (2021). Deep learning "
  "for credit scoring: do or don't? European Journal of Operational Research.",
  "Shows that deep models often do not beat gradient boosting on tabular credit data, which "
  "justifies the modelling choice made here.",
  "Confined to predictive accuracy; offers nothing on compliance or on the legality of an "
  "outcome."),
 ("Moscato, Picariello & Sperlí (2021). A benchmark of machine learning approaches for "
  "credit score prediction. Expert Systems with Applications.",
  "Careful benchmark including class-imbalance handling, which is relevant to default prediction "
  "in agricultural portfolios.",
  "No explanation layer and no regulatory dimension."),
 ("Wang, Yang & Wu (2025). Towards data- and knowledge-driven AI: a survey on neuro-symbolic "
  "computing. IEEE Transactions on Pattern Analysis and Machine Intelligence.",
  "Authoritative survey establishing neuro-symbolic integration as a mature research direction "
  "in a top-tier venue.",
  "General in scope. It does not treat regulatory compliance, credit decisions, or verifiable "
  "artifacts."),
 ("DeLong, Fernández Mir & Fleuriot (2025). Neurosymbolic AI for reasoning over knowledge "
  "graphs: a survey. IEEE Transactions on Neural Networks and Learning Systems.",
  "Taxonomy of methods that combine learned representations with logical rules, including rules "
  "used as constraints.",
  "Targets knowledge-graph reasoning rather than adjudicating another system's automated "
  "decision."),
 ("Badreddine, d'Avila Garcez, Serafini & Spranger (2022). Logic tensor networks. Artificial "
  "Intelligence.",
  "Shows how first-order logic can be made differentiable so that rules act as constraints "
  "during learning.",
  "Constraints are soft and probabilistic. Regulatory compliance requires a hard, auditable "
  "decision, which a soft constraint cannot guarantee."),
 ("Manhaeve, Dumančić, Kimmig, Demeester & De Raedt (2021). Neural probabilistic logic "
  "programming in DeepProbLog. Artificial Intelligence.",
  "Combines neural predicates with probabilistic logic programming, allowing learned components "
  "inside a logical program.",
  "Probabilistic inference is unsuited to a statutory threshold, which is exact. No legal "
  "citation or certificate is produced."),
 ("Wachter, Mittelstadt & Russell (2017). Counterfactual explanations without opening the black "
  "box: automated decisions and the GDPR. Harvard Journal of Law and Technology.",
  "Connects explanation directly to a legal right, and is the clearest statement of why "
  "automated decisions require justification.",
  "Proposes counterfactuals as the remedy. The explanation still cannot cite the provision "
  "breached, and no enforcement mechanism follows from it."),
 ("Nallakaruppan et al. (2024). Credit risk assessment and financial decision support using "
  "explainable artificial intelligence. Risks.",
  "Practical integration of SHAP and LIME into a credit decision-support workflow; open access.",
  "Support for a human decision maker rather than a compliance test. No rule engine and no "
  "verifiable output."),
]

tbl = doc.add_table(rows=1, cols=4)
tbl.style = "Table Grid"
hdr = ["S.NO", "TITLE", "MERITS", "DEMERITS"]
for i, h in enumerate(hdr):
    setc(tbl.rows[0].cells[i], h, bold=True, size=10, align="c")
    shade(tbl.rows[0].cells[i], "D9D9D9")
for i, (title, merit, demerit) in enumerate(lit, start=1):
    c = tbl.add_row().cells
    setc(c[0], str(i), size=10, align="c")
    setc(c[1], title, size=9, align="j")
    setc(c[2], merit, size=9, align="j")
    setc(c[3], demerit, size=9, align="j")
widths = [Inches(0.45), Inches(1.75), Inches(2.15), Inches(1.90)]
for row in tbl.rows:
    for i, w in enumerate(widths):
        row.cells[i].width = w
    # stop a single entry being split across two pages
    trPr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit"); trPr.append(cant)

para("", space_after=6)

heading("6.1 FINDINGS IN LITERATURE SURVEY:")
para("The reviewed work divides into three traditions that do not meet.", 12, align="j")
bullets([
    "Credit scoring for agriculture, including the KCC-specific model of Panja and Chowdhury "
    "(2026), predicts risk accurately but never asks whether a decision is lawful.",
    "Explainability research, from the survey of Barredo Arrieta et al. (2020) to the "
    "counterfactual methods of Dastile et al. (2022), makes a decision legible in statistical "
    "terms. Wachter et al. (2017) connect explanation to a legal right, but the explanation "
    "itself still cannot name the provision breached.",
    "Law-as-logic, established by Sergot et al. (1986) and continued in present-day rules-as-code "
    "engines, encodes statute as executable rules. These systems answer questions about a person "
    "from facts a person supplies; they do not sit in judgment over another system's automated "
    "decision.",
])
para("The gap is therefore specific rather than general. No reviewed work takes the ground on "
     "which an automated lending decision was made, tests that ground against the governing "
     "provision, prevents the decision when the ground is impermissible, and issues a verifiable "
     "record of the assessment. That combination defines the contribution of this project.",
     12, align="j")

# ---------- 7 methodology ----------
heading("7. METHODOLOGY:")
para("The work proceeds in six stages.", 12, align="j")
bullets([
    "Data preparation. No loan-level KCC dataset is publicly available, so a rule-consistent "
    "synthetic corpus of 5,000 applications is generated, recording for every row the lawful "
    "outcome and the controlling provision. This provides ground truth against which the "
    "symbolic layer can be scored.",
    "Risk modelling. A gradient-boosted classifier is trained on the application features a "
    "lender may lawfully use. Its native contribution vector supplies the leading ground for a "
    "refusal.",
    "Rule encoding. The governing provisions are written as Prolog predicates, with an "
    "instrument registry mapping every clause identifier to a real circular, its date, and its "
    "legal weight.",
    "Binding and gating. The refusal ground is tested against the encoded provisions to identify "
    "the controlling clause and every breach. Where several breaches hold, the one concerning "
    "the decision under audit controls. An impermissible refusal is replaced by the lawful "
    "outcome before issue.",
    "Certification. Each decision is appended to a ledger, hashed with the previous record, and "
    "signed with an Ed25519 key, giving a record whose integrity can be checked independently.",
    "Evaluation. Twelve cases written by hand from the instrument text, independent of the "
    "generator, test whether the rules were read correctly. The synthetic corpus provides a "
    "separate consistency check, and certificate integrity is measured by mutating fields and "
    "confirming rejection.",
])

# ---------- 8 software requirements ----------
heading("8. SOFTWARE REQUIREMENTS:")
para("Functional requirements", 12, bold=True, align="j", space_after=4)
bullets([
    "FR1. The system shall accept an application record together with the lender's automated "
    "decision and, where the decision is a refusal, the ground given for it.",
    "FR2. The system shall derive Kisan Credit Card eligibility, priority-sector entitlement, "
    "collateral-free status, subvention eligibility and the effective interest rate.",
    "FR3. The system shall identify the controlling statutory provision for each decision and "
    "return the citation, its date and its legal weight.",
    "FR4. The system shall detect every breach that holds, including breaches that persist "
    "alongside an approval.",
    "FR5. The system shall block a refusal resting on an impermissible ground and substitute the "
    "lawful outcome, escalating the case to mandatory human review.",
    "FR6. The system shall issue a hash-chained, digitally signed compliance certificate for "
    "every audited decision.",
    "FR7. The system shall verify an individual certificate and re-walk the whole ledger, "
    "reporting the first broken link.",
    "FR8. The system shall expose audit, verify and ledger-verify operations over an interface "
    "usable by a caseworker.",
])
para("Non-functional requirements", 12, bold=True, align="j", space_after=4)
bullets([
    "NFR1. Correctness. Entitlement and gating outcomes shall be deterministic: identical facts "
    "shall always yield the same controlling provision.",
    "NFR2. Auditability. Verification shall require neither the lender's model nor its data, so "
    "that an independent party can check a certificate offline.",
    "NFR3. Integrity. Any alteration to a stored certificate shall be detectable.",
    "NFR4. Traceability. Every clause emitted shall resolve to a named instrument; no outcome "
    "may cite an identifier that has no source document.",
    "NFR5. Performance. A single audit, including symbolic inference and certificate issue, "
    "shall complete well within interactive time.",
    "NFR6. Maintainability. Regulatory constants shall be declared in one place so that a "
    "revised ceiling or rate can be changed without altering program logic.",
    "NFR7. Portability. The system shall run on a standard workstation with open-source "
    "components only.",
])

# ---------- 9 system architecture ----------
heading("9. SYSTEM ARCHITECTURE:")
para("The architecture places the lender's automated decision at the input and a lawful, "
     "citable outcome at the output. The neural layer supplies the decision and its ground, the "
     "symbolic layer supplies the governing provision, the gate enforces the lawful outcome, and "
     "the certificate layer records the result in a form that can be verified later.",
     12, align="j")
figure("fig1_architecture.png", "Fig. 9.1 System Architecture", 6.2)

# ---------- 10 UML ----------
heading("10. UML DIAGRAMS:")
para("The use case diagram identifies the actors and the operations the system offers them. The "
     "farmer and the lender's scoring system supply input, the grievance officer or auditor "
     "verifies a certificate, and the credit officer receives only those cases the gate "
     "escalates.", 12, align="j")
figure("fig4_usecase.png", "Fig. 10.1 Use Case Diagram", 5.9)

para("The class diagram shows the implemented structure. KisanCert orchestrates the audit, "
     "calling RiskModel for the decision and its ground, EntitlementEngine for the controlling "
     "provision and the violations, and apply_gate for the enforced outcome. The result is "
     "issued by CertificateAuthority and can be checked by the verification module.",
     12, align="j")
figure("fig5_class.png", "Fig. 10.2 Class Diagram", 6.2)

# ---------- 11 summary ----------
heading("11. SUMMARY:")
para("This project addresses a documented failure in Indian agricultural lending: farmers who "
     "hold a statutory entitlement are refused credit by automated models on grounds the "
     "regulation does not permit, and no existing tool can establish that the refusal was "
     "unlawful. The literature confirms that credit scoring, explainability and law-as-logic have "
     "each advanced separately without meeting.", 12, align="j")
para("KisanCert closes that gap by pairing a risk model with a rule base encoding the governing "
     "circulars. It identifies the controlling provision for each decision, blocks refusals that "
     "rest on impermissible grounds before they are issued, detects breaches that survive an "
     "approval, and issues a signed certificate that any party can verify without access to the "
     "lender's systems.", 12, align="j")
para("The work planned for the remainder of the semester is the construction and evaluation of "
     "this system. Success will be judged on four criteria: whether every case written by hand "
     "from the circular text is answered with the correct controlling provision; whether every "
     "refusal identified as unlawful is blocked before it is issued; whether refusals resting on "
     "genuine prudential grounds are still preserved, so that the system does not over-protect; "
     "and whether any alteration to a stored certificate is detected on verification.",
     12, align="j")
para("Two limits are recorded in advance rather than discovered late. The certificate can attest "
     "only that a record has not changed since it was issued, not that the facts entered were "
     "true. And inferring the lender's ground for refusal from a model attribution is a "
     "convenience rather than a sound basis for a legal conclusion, so a deployment should "
     "consume the lender's own recorded reason code, which the design already accommodates.",
     12, align="j")

# ---------- references ----------
heading("REFERENCES:")
refs = [
 "Badreddine, S., d'Avila Garcez, A., Serafini, L., & Spranger, M. (2022). Logic tensor networks. "
 "Artificial Intelligence, 303, 103649. https://doi.org/10.1016/j.artint.2021.103649",
 "Barredo Arrieta, A., Díaz-Rodríguez, N., Del Ser, J., Bennetot, A., Tabik, S., Barbado, A., "
 "Garcia, S., Gil-Lopez, S., Molina, D., Benjamins, R., Chatila, R., & Herrera, F. (2020). "
 "Explainable Artificial Intelligence (XAI): Concepts, taxonomies, opportunities and challenges "
 "toward responsible AI. Information Fusion, 58, 82–115. "
 "https://doi.org/10.1016/j.inffus.2019.12.012",
 "Bueff, A. C., Cytryński, M., Calabrese, R., Jones, M., Roberts, J., Moore, J., & Brown, I. "
 "(2022). Machine learning interpretability for a stress scenario generation in credit scoring "
 "based on counterfactuals. Expert Systems with Applications, 202, 117271. "
 "https://doi.org/10.1016/j.eswa.2022.117271",
 "Bücker, M., Szepannek, G., Gosiewska, A., & Biecek, P. (2022). Transparency, auditability, "
 "and explainability of machine learning models in credit scoring. Journal of the Operational "
 "Research Society, 73(1), 70–90. https://doi.org/10.1080/01605682.2021.1922098",
 "Chai, N., Abedin, M. Z., Yang, L., & Shi, B. (2025). Farmers' credit risk evaluation with an "
 "explainable hybrid ensemble approach: A closer look in microfinance. Pacific-Basin Finance "
 "Journal, 89, 102612. https://doi.org/10.1016/j.pacfin.2024.102612",
 "Dastile, X., & Celik, T. (2021). Making deep learning-based predictions for credit scoring "
 "explainable. IEEE Access, 9, 50426–50440. https://doi.org/10.1109/ACCESS.2021.3068854",
 "Dastile, X., Celik, T., & Potsane, M. (2020). Statistical and machine learning models in credit "
 "scoring: A systematic literature survey. Applied Soft Computing, 91, 106263. "
 "https://doi.org/10.1016/j.asoc.2020.106263",
 "Dastile, X., Celik, T., & Vandierendonck, H. (2022). Model-agnostic counterfactual explanations "
 "in credit scoring. IEEE Access, 10, 69543–69554. "
 "https://doi.org/10.1109/ACCESS.2022.3177783",
 "DeLong, L. N., Fernández Mir, R., & Fleuriot, J. D. (2025). Neurosymbolic AI for reasoning "
 "over knowledge graphs: A survey. IEEE Transactions on Neural Networks and Learning Systems, "
 "36(5), 7822–7842. https://doi.org/10.1109/TNNLS.2024.3420218",
 "Gunnarsson, B. R., vanden Broucke, S., Baesens, B., Óskarsdóttir, M., & Lemahieu, W. "
 "(2021). Deep learning for credit scoring: Do or don't? European Journal of Operational "
 "Research, 295(1), 292–305. https://doi.org/10.1016/j.ejor.2021.03.006",
 "Kumar, A., Sharma, S., & Mahdavi, M. (2021). Machine learning (ML) technologies for digital "
 "credit scoring in rural finance: A literature review. Risks, 9(11), 192. "
 "https://doi.org/10.3390/risks9110192",
 "Lessmann, S., Baesens, B., Seow, H.-V., & Thomas, L. C. (2015). Benchmarking state-of-the-art "
 "classification algorithms for credit scoring: An update of research. European Journal of "
 "Operational Research, 247(1), 124–136. https://doi.org/10.1016/j.ejor.2015.05.030",
 "Manhaeve, R., Dumančić, S., Kimmig, A., Demeester, T., & De Raedt, L. (2021). Neural "
 "probabilistic logic programming in DeepProbLog. Artificial Intelligence, 298, 103504. "
 "https://doi.org/10.1016/j.artint.2021.103504",
 "Moscato, V., Picariello, A., & Sperlí, G. (2021). A benchmark of machine learning approaches "
 "for credit score prediction. Expert Systems with Applications, 165, 113986. "
 "https://doi.org/10.1016/j.eswa.2020.113986",
 "Nallakaruppan, M. K., Chaturvedi, H., Grover, V., Balusamy, B., Jaraut, P., Bahadur, J., Meena, "
 "V. P., & Hameed, I. A. (2024). Credit risk assessment and financial decision support using "
 "explainable artificial intelligence. Risks, 12(10), 164. https://doi.org/10.3390/risks12100164",
 "Panja, S., & Chowdhury, S. (2026). Design of contextual agricultural credit scoring model "
 "(CACSM) for Kisan Credit Card scheme in India: An application of NLP and machine learning. "
 "IIMB Management Review. https://doi.org/10.1016/j.iimb.2026.100676",
 "S, P., & Singh, A. (2025). Effectiveness of financial inclusion programmes for agricultural "
 "households: A case of Kisan Credit Card. The Indian Journal of Agricultural Sciences, 95(5), "
 "595–600. https://doi.org/10.56093/ijas.v95i5.146970",
 "Sergot, M. J., Sadri, F., Kowalski, R. A., Kriwaczek, F., Hammond, P., & Cory, H. T. (1986). "
 "The British Nationality Act as a logic program. Communications of the ACM, 29(5), 370–386. "
 "https://doi.org/10.1145/5689.5920",
 "Wachter, S., Mittelstadt, B., & Russell, C. (2017). Counterfactual explanations without opening "
 "the black box: Automated decisions and the GDPR. Harvard Journal of Law & Technology, 31(2), "
 "841–887.",
 "Wang, W., Yang, Y., & Wu, F. (2025). Towards data- and knowledge-driven AI: A survey on "
 "neuro-symbolic computing. IEEE Transactions on Pattern Analysis and Machine Intelligence, "
 "47(2), 878–899. https://doi.org/10.1109/TPAMI.2024.3483273",
]
for i, r in enumerate(refs, start=1):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.left_indent = Inches(0.4)
    p.paragraph_format.first_line_indent = Inches(-0.4)
    run = p.add_run(f"[{i}]  {r}")
    run.font.size = Pt(11); run.font.name = "Times New Roman"

out = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ooxml_tidy import tidy
tidy(doc)                    # the review template's page border; Word-safe property order
doc.save(out)
print("SAVED:", out)
print("literature entries:", len(lit), "| references:", len(refs))
