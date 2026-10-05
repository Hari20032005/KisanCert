# -*- coding: utf-8 -*-
"""Build the IDF-B invention disclosure for KisanCert.

Follows the institute template `Invention_Disclosure_Format_B.docx`
(Document No. 02-IPR-R003, Issue 2 / 01.02.2024) section for section:

    Title · Field/Area · Prior art table · Summary and background (gap/novelty)
    · Objectives · Working principle · Detailed description (with drawings)
    · Experimental validation results · Aspects needing protection · TRL

Regenerates from source so the document can be rebuilt whenever the results or
the rule base change. Diagrams come from docs/diagrams/*.png, rendered from the
.excalidraw sources by docs/diagrams/render.py.

Usage:  python3 docs/build_idf_b.py [output.docx]
"""
import os
import sys

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
DIAG = os.path.join(HERE, "diagrams")
DEFAULT_OUT = os.path.join(HERE, "IDF-B_KisanCert_22MIS0340.docx")

HEAD = RGBColor(0x1F, 0x3B, 0x73)
CAP = RGBColor(0x55, 0x55, 0x55)
ACC = RGBColor(0x8C, 0x2F, 0x1F)

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
for s in doc.sections:
    s.top_margin = Inches(0.6)
    s.bottom_margin = Inches(0.6)
    s.left_margin = Inches(0.75)
    s.right_margin = Inches(0.75)


# ---------------------------------------------------------------- helpers ---
def shade(cell, hexc):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hexc)
    tcPr.append(sh)


def setc(cell, text, bold=False, size=8.5, color=None, align=None):
    cell.text = ""
    p = cell.paragraphs[0]
    if align is not None:
        p.alignment = align
    for i, line in enumerate(str(text).split("\n")):
        para = p if i == 0 else cell.add_paragraph()
        if align is not None:
            para.alignment = align
        para.paragraph_format.space_after = Pt(1)
        r = para.add_run(line)
        r.bold = bold
        r.font.size = Pt(size)
        r.font.name = "Calibri"
        if color:
            r.font.color.rgb = color


def H(text):
    """A numbered template section heading."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(13)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = HEAD


def sub(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(10.5)


def body(text, space=5, size=10.5, italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.italic = italic


def num(items, size=10.5):
    """Numbered list. Numbers are written out rather than taken from the
    List Number style, which continues across the whole document and would
    restart each section in the middle of the previous count."""
    for i, it in enumerate(items, 1):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.left_indent = Inches(0.32)
        p.paragraph_format.first_line_indent = Inches(-0.32)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = p.add_run(f"{i}.")
        r.bold = True; r.font.size = Pt(size)
        p.add_run(f"\t{it}").font.size = Pt(size)


def bullets(items, size=10.5):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(2)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.add_run(it).font.size = Pt(size)


def table(rows, widths, header_fill="1F3B73", size=8.5):
    t = doc.add_table(rows=0, cols=len(widths))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for ci, val in enumerate(row):
            cells[ci].width = Inches(widths[ci])
            if ri == 0:
                setc(cells[ci], val, bold=True, size=size,
                     color=RGBColor(0xFF, 0xFF, 0xFF))
                shade(cells[ci], header_fill)
            else:
                setc(cells[ci], val, size=size)
                if ri % 2 == 0:
                    shade(cells[ci], "F4F6FA")
    return t


def figure(fname, caption, width_in=6.5):
    path = os.path.join(DIAG, fname)
    if not os.path.exists(path):
        body(f"[missing figure: {fname}]", size=9)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Inches(width_in))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(8)
    r = c.add_run(caption)
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = CAP


# ------------------------------------------------- template running header ---
hdr = doc.sections[0].header
hdr.paragraphs[0].text = ""
ht = hdr.add_table(rows=3, cols=3, width=Inches(7.0))
ht.style = "Table Grid"
ht.alignment = WD_TABLE_ALIGNMENT.CENTER
for r in range(3):
    ht.rows[r].cells[0].width = Inches(3.9)
    ht.rows[r].cells[1].width = Inches(1.55)
    ht.rows[r].cells[2].width = Inches(1.55)
title_cell = ht.cell(0, 0).merge(ht.cell(2, 0))
setc(title_cell, "Invention Disclosure Format (IDF)-B", bold=True, size=11,
     align=WD_ALIGN_PARAGRAPH.CENTER)
for i, (k, v) in enumerate([("Document No.", "02-IPR-R003"),
                            ("Issue No/Date", "2/01.02.2024"),
                            ("Amd. No/Date", "0/00.00.0000")]):
    setc(ht.cell(i, 1), k, bold=True, size=9)
    setc(ht.cell(i, 2), v, size=9)


# ================================================================= CONTENT ===
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(10)
r = p.add_run("Hariharan S · 22MIS0340 · SWE3004 Software Design and Development "
              "Project · Guide: Dr. Priya V · 4 September 2026")
r.font.size = Pt(9)
r.font.color.rgb = CAP

# ---- 1. Title ---------------------------------------------------------------
H("Title of the invention:")
body("A Neuro-Symbolic Entitlement-Compliance Auditor for Priority-Sector "
     "Agricultural Credit, in which the Ground Recorded for an Automated Refusal "
     "is Tested Against the Statutory Provision in Force on the Date of the "
     "Decision, an Impermissible Refusal is Blocked Before Issuance, and the "
     "Assessment is Issued as a Hash-Chained, Digitally Signed Compliance "
     "Certificate Verifiable Without Access to the Lender's Model or Data.")

# ---- 2. Field ---------------------------------------------------------------
H("Field /Area of invention:")
body("Financial services and agricultural financial technology, specifically "
     "priority-sector lending and the Kisan Credit Card scheme, digital lending "
     "governance and responsible artificial intelligence in finance within the "
     "Reserve Bank of India and NABARD ecosystem. The technical fields engaged "
     "are neuro-symbolic artificial intelligence, regulatory technology "
     "(rules-as-code and automated compliance determination), and applied "
     "cryptography for tamper-evident records.")

# ---- 3. Prior art -----------------------------------------------------------
H("Prior Patents and Publications from literature "
  "(provide a table summarizing the prior art)")
body("The search covered six groups. They are set out separately because each "
     "supplies a different part of what this invention combines, and because "
     "the third and sixth groups are the ones most likely to be raised against "
     "it. The closest single reference is US 7,752,124 B2. Prior art positions "
     "are stated as found rather than as convenient: temporal versioning of "
     "legislation and cryptographic hash-chaining are both long-established, "
     "and neither is claimed here on its own.")

table([
    ["Patent / Reference", "Title and what it is", "Key features",
     "Limitations vs. this invention"],

    ["US 7,752,124 B2\nMavent Holdings, now ICE Mortgage Technology\n"
     "Priority 03-03-2000; expired 01-12-2025",
     "System and method for automated loan compliance assessment",
     "A legal rule builder extracts interpretations from statutes, regulations "
     "and administrative codes, converts them to machine syntax, and stores them "
     "in a repository with indexed and referenced sources. On detecting "
     "non-compliance it notifies the lender and prevents non-compliant loans "
     "from being funded until corrected.",
     "The closest reference found, and the one this invention must be "
     "distinguished from expressly. It has no machine-learning decision as its "
     "input: it assesses loan terms, not the ground on which another system "
     "refused an application. It produces an internal compliance report, not a "
     "record verifiable by a third party holding neither the model nor the data. "
     "It has no ranking between conflicting authorities, and no notion of which "
     "version of a rule governed on the date of the decision."],

    ["US 11,922,495 B1 — Block, Inc.\nGranted 05-03-2024",
     "Automatically determining adverse-action reason codes using SHAP values "
     "and partial-dependence plots",
     "Groups SHAP contributions to produce readable decline reasons, with "
     "direction of effect from partial dependence.",
     "A ranked statistical attribution, not a named statutory provision. It "
     "explains a refusal; it cannot test whether the refusal was permitted, "
     "cannot stop it, and issues no verifiable artifact."],

    ["US 12,050,975 B2 - Discover Financial Services\nPriority 06-05-2020",
     "Grouped partial-dependence plots and Shapley additive explanations in the "
     "generation of adverse-action reason codes",
     "Clusters correlated input variables and ranks group contributions using "
     "Shapley and Banzhaf values.",
     "Same limitation. A more careful attribution is still an attribution. No "
     "rule engine, no entitlement test, no pre-issuance gate, no certificate."],

    ["ZestFinance: US 11,960,981; US 12,002,094; US 12,131,241; US 12,265,918.\n"
     "Equifax: US 2021/0174264; US 2021/0042647",
     "Model evaluation, decomposition and explainability portfolios for credit "
     "underwriting",
     "Industrial-scale machine-learning credit models with explanation, "
     "fairness tuning and model-risk documentation.",
     "Concerned with building and explaining the lender's model. None sits in "
     "judgment over that model's output against a legal provision."],

    ["US 10,339,537 — Tata Consultancy Services\n(Sunkle, Kulkarni et al.)",
     "System and method for automated regulatory compliance checking for "
     "organizations",
     "Generates queries to extract organisational data relevant to encoded "
     "regulatory rules and performs automated compliance checking.",
     "Assesses an organisation's own state against regulation. There is no "
     "third-party automated decision under audit, no applicant-level "
     "entitlement, no gate and no signed artifact."],

    ["US 12,561,629 B2 — IBM\nPriority 27-01-2022",
     "Identifying regulatory data corresponding to executable rules",
     "Associates executable rules with the paragraphs of the policy, law or "
     "regulation that describe them, using extracted semantic data.",
     "Links rules to their sources, which this invention also does. It does not "
     "adjudicate a decision, does not rank authorities, does not select by "
     "effective date, and issues no certificate."],

    ["US 11,213,948 B2 — Accenture Global Solutions\nPriority 09-11-2018",
     "Temporal variation identification of regulatory compliance based robotic "
     "agent control",
     "Builds compliance-specification graphs at successive time points, detects "
     "structural and semantic changes in regulatory text over time, and updates "
     "robotic agent instructions accordingly.",
     "The nearest art on the temporal aspect, and it should be cited. It detects "
     "that regulatory text has changed; it does not select the version in force "
     "on a given decision date, does not adjudicate an applicant's entitlement, "
     "and binds nothing into a verifiable record."],

    ["US 2025/0259041 A1 — QOMPLX LLC\nPriority 08-02-2024",
     "AI agent decision platform with deontic reasoning",
     "Applies deontic logic (obligation, permission, prohibition) to constrain "
     "the decisions of AI agents.",
     "Generic agent governance. Not lending, not entitlement, no citation to a "
     "named instrument, no offline-verifiable certificate."],

    ["US 12,299,140 B2 and US 2025/0328822 A1 — Citibank, N.A.",
     "Multi-model monitoring and validation for AI; validating vector "
     "constraints of outputs generated by machine-learning models",
     "Constrains and validates machine-learning outputs against defined "
     "conditions at inference time.",
     "Constraint checking on model outputs in the abstract. The constraints are "
     "not statutory provisions, nothing is cited, and no record is issued to the "
     "affected person."],

    ["WO 2023/014985 A1 — Intel Corporation\nPriority 06-08-2021",
     "Artificial intelligence regulatory mechanisms",
     "Authorization codes, registration, event logging and cryptographically "
     "signed authorization certificates for high-risk AI systems under the EU "
     "AI Act.",
     "Governs whether a system may operate at all, through process and "
     "documentation. It does not evaluate an individual decision against a "
     "provision, and does not act on the outcome of that decision."],

    ["US 9,818,087 B2 - ADP, LLC\nPriority 15-10-2008",
     "Querying an effective dated benefits administration domain model",
     "Holds a benefits domain model whose records carry effective dates, and "
     "answers entitlement questions as at a chosen date.",
     "The closest art on the temporal aspect, closer than either the legal-"
     "informatics work or the regulatory-change detection, because it effective-"
     "dates entitlement rules in working commercial software. It dates an "
     "employer's own benefit plans in order to compute what an employee was "
     "entitled to; there is no external instrument with a citable identifier, no "
     "ranking between conflicting sources of authority, no third-party automated "
     "decision under audit, no gate, and no signed artifact issued to the "
     "affected person. Effective-dated records are in any case a long-established "
     "enterprise pattern in payroll, insurance and ERP systems, and nothing is "
     "claimed in effective dating as such."],

    ["US 7,412,417 B1\nGranted 12-08-2008",
     "Loan compliance auditing system and method",
     "Audits loan files against compliance requirements; contemporary with, and "
     "competing against, US 7,752,124.",
     "Cited for completeness alongside US 7,752,124 and distinguished on the same "
     "grounds: it audits the loan, not the ground recorded for refusing an "
     "applicant, and leaves an internal report rather than an independently "
     "verifiable record."],

    ["US 2025/0259082 A1 - QOMPLX LLC\nPriority 08-02-2024",
     "AI agent decision platform with deontic reasoning and quantum-inspired "
     "techniques",
     "Sibling filing to US 2025/0259041, same priority.",
     "Same limitations as its sibling. Cited so the family is complete."],

    ["Sergot, Sadri, Kowalski, Kriwaczek, Hammond & Cory (1986),\n"
     "Commun. ACM 29(5) 370-386, DOI 10.1145/5689.5920",
     "The British Nationality Act as a logic program",
     "Encodes a statute as executable Prolog clauses and answers entitlement "
     "questions about individuals from the encoded law.",
     "Establishes law-as-logic, which this invention uses rather than claims. It "
     "reasons over facts a person supplies: no machine-learning decision to "
     "audit, no ground extracted, no gate, no signed artifact."],

    ["OpenFisca (open source, openfisca.org), deployed by France and New Zealand",
     "Rules-as-code engine for tax and benefit legislation",
     "Encodes benefit and tax rules as executable code and computes an "
     "individual's entitlement; supports dated parameter values.",
     "Computes an entitlement inside a government simulator. It does not audit a "
     "third party's automated decision, does not detect or block an unlawful "
     "refusal, and issues no tamper-evident certificate."],

    ["Palmirani & Vitali, Akoma Ntoso (OASIS LegalDocML); Palmirani, temporal "
     "model of legislation",
     "XML standard and temporal model for legislative documents",
     "Models the temporal evolution of legal texts, including versioning, "
     "retroactivity and ultractivity, enabling point-in-time reconstruction of a "
     "statute.",
     "Directly relevant and must be acknowledged: representing law as versioned "
     "over time is not new. This invention does not claim temporal "
     "representation. It claims threading a decision date through the "
     "adjudication of another system's automated decision, and binding the "
     "version actually applied into a signed certificate."],

    ["Panja & Chowdhury (2026), IIMB Management Review,\n"
     "DOI 10.1016/j.iimb.2026.100676",
     "Contextual agricultural credit scoring model (CACSM) for the Kisan Credit "
     "Card scheme using NLP and machine learning",
     "Predicts default probability and a repayment-intention score for KCC "
     "lending in India.",
     "Produces a score. It does not test whether a refusal is lawful, cites no "
     "governing provision, cannot stop a refusal, and issues no verifiable "
     "record."],

    ["Chai, Abedin, Yang & Shi (2025), Pacific-Basin Finance Journal,\n"
     "DOI 10.1016/j.pacfin.2024.102612",
     "Farmers' credit risk evaluation with an explainable hybrid ensemble "
     "approach in microfinance",
     "Explainable ensemble scoring of farmer default risk with feature "
     "importances.",
     "Explains a statistical score, not a legal outcome. No rule engine, no "
     "entitlement test, no gate, no certificate."],

    ["Wachter, Mittelstadt & Russell (2017), Harvard JOLT 31(2) 841-887",
     "Counterfactual explanations without opening the black box: automated "
     "decisions and the GDPR",
     "Connects explanation of an automated decision directly to a legal right.",
     "The clearest statement of why automated decisions require justification, "
     "and the closest in motivation. The proposed remedy is a counterfactual, "
     "which still cannot name the provision breached, and no enforcement "
     "mechanism follows from it."],

    ["Laurie, Langley & Kasper (2013), RFC 6962, Certificate Transparency;\n"
     "Haber & Stornetta (1991), J. Cryptology 3(2) 99-111",
     "Append-only hash-chained logs and digital time-stamping",
     "Each record's hash covers its predecessor, so altering any entry breaks "
     "every link after it; signatures establish authenticity.",
     "The cryptographic construction used at Layer 4, and it is prior art. "
     "Nothing is claimed in the hashing or signing as such. What is claimed is "
     "the payload: the outcome bound to a named provision, its legal weight, the "
     "predicate, the observed margin, the provenance of the ground, and the date "
     "of law applied."],
], widths=[1.55, 1.55, 2.05, 2.05])

body("")
body("Effective dating deserves a separate word, because it is the element most "
     "likely to be raised. Representing a rule as versioned over time is not new "
     "and is not claimed: it is standard practice in payroll, insurance and ERP "
     "systems, it is the subject of US 9,818,087, and it is modelled formally in "
     "Akoma Ntoso. What is claimed is the conjunction - selecting the instrument "
     "version by the date of the decision under audit, and cryptographically "
     "binding the identifier of the version actually applied into a tamper-"
     "evident record issued to the affected person, so that the assessment can be "
     "re-executed years later and reproduce the same record. Effective dating "
     "alone does not give that. Hash-chaining alone does not give it either. No "
     "reference found gives both.")

body("Taken together the prior art divides cleanly. Law-as-logic and "
     "rules-as-code systems reason about a person from facts a person supplies. "
     "Credit-scoring and adverse-action systems act on a lender's model but "
     "explain it only in statistical terms. Statutory rules engines for lending, "
     "of which US 7,752,124 is the strongest example, check the terms of a loan "
     "against encoded regulation but have no model decision as input and produce "
     "no independently verifiable output. Temporal legal informatics represents "
     "versioned law but adjudicates nothing. Hash-chained logs make records "
     "tamper-evident but say nothing about what the record should contain.",
     size=10)
body("Nothing found in the search takes the ground a lender recorded for "
     "refusing an application, tests that ground against the provision in force "
     "on the date the decision was taken, ranks a binding direction above a "
     "state advisory where both bear on the case, blocks the refusal before "
     "issuance where the ground is impermissible, and issues a signed "
     "certificate carrying the provision, its legal weight, the observed margin, "
     "the provenance of the ground and the date of law applied, verifiable "
     "offline by a party holding neither the model nor the data. That "
     "combination is what is claimed. A search of the Indian Patent Office "
     "public database for equivalents in this subject matter returned no "
     "matching filing; a formal InPASS and Espacenet search by a registered "
     "patent agent is recommended before the complete specification.", size=10)

# ---- 4. Summary and background ---------------------------------------------
H("Summary and background of the invention (Address the gap / Novelty)")
body("Agricultural credit in India is delivered largely through the Kisan Credit "
     "Card scheme, which covers more than seven crore accounts. Lending under it "
     "is governed by Reserve Bank of India instruments that give the borrower "
     "specific, measurable rights. Loans up to Rs 2,00,000 carry no collateral "
     "requirement from 01-01-2025 under RBI/2024-2025/96. The Master Circular on "
     "the KCC scheme extends eligibility at paragraph 4 to tenant farmers, oral "
     "lessees and share croppers, so absence of land title is not a lawful "
     "ground of refusal. The Priority Sector Lending Directions, 2025 classify "
     "farm credit to an individual farmer at paragraph 9.1(A) with no "
     "per-borrower ceiling, and define small and marginal farmers at paragraph "
     "9.4 by a landholding of up to two hectares. The Modified Interest "
     "Subvention Scheme fixes a concessional rate of 7 per cent up to "
     "Rs 3,00,000. Karnataka and Maharashtra have both directed banks in writing "
     "to stop refusing farm loans on credit-bureau scores.")
body("As lenders automate underwriting, decisions that once involved a branch "
     "officer reading a file are produced by statistical models trained on "
     "historical repayment data. A model trained on history learns that thin "
     "credit files default more often, and applies that pattern to farmers the "
     "regulation protects precisely because their files are thin. The gap is "
     "enforcement, not the rule.")
body("Existing software does not close it. A KCC scoring model predicts a "
     "default probability. An attribution method reports which input moved that "
     "probability. Neither asks whether the resulting refusal is lawful, neither "
     "names the provision that settles the question, and neither can stop the "
     "refusal before it reaches the farmer. Systems that do encode law as logic "
     "answer questions about a person from facts a person supplies; they do not "
     "sit in judgment over a lender's automated decision. Systems that do check "
     "loans against statute, such as US 7,752,124, assess the terms of the loan "
     "rather than the ground of a refusal, and leave behind an internal report "
     "rather than a record the affected farmer can carry elsewhere.")
sub("What the invention adds")
body("A symbolic engine holds the KCC, priority-sector and interest-subvention "
     "provisions as executable predicates, each resolving to a named RBI "
     "instrument that carries an issue date, a validity window and a legal "
     "weight. For each decision the engine derives the controlling provision as "
     "it stood on the date the decision was taken. Where the lender's system "
     "refused an entitled farmer on a ground the rules disallow, a constraint "
     "gate blocks the refusal before issuance and routes the case to mandatory "
     "human review. The outcome is written to an append-only ledger as a "
     "certificate that is hash-chained and signed, which a farmer, a grievance "
     "officer or an auditor can verify later without access to the lender's "
     "model or data. The same engine reports breaches that survive an approval, "
     "such as collateral demanded below the statutory ceiling or interest "
     "charged above the concessional rate.")
sub("Four features that distinguish the invention from the closest art")
num([
    "The input under audit is the ground the lender recorded for its refusal, "
    "not the terms of the loan and not a model attribution. The engine treats "
    "the lender's own adverse-action reason code as primary. Where no reason "
    "code is available it will fall back to the leading contribution of the "
    "risk model, but it marks any outcome so derived as inferred, and that "
    "marking is carried onto the certificate so a reader can discount it. "
    "Measured on 1,000 applications, the inferred ground agrees with the "
    "lender's own recorded reason in 74.0 per cent of refusals and clause "
    "binding accuracy falls from 100 to 94.5 per cent when it is used - and "
    "that figure flatters the fallback, because in the evaluation corpus the "
    "reason code is a function of the same features the risk model sees, so the "
    "model can learn it. A real lender's adverse-action code issues from its own "
    "policy and would agree less often. Even read as an upper bound, an inferred "
    "ground is wrong in one refusal in four, which is too loose to rest a legal "
    "conclusion on.",

    "Every instrument in the registry carries a validity window, and the "
    "derivation threads the date of the decision. The same Rs 1,80,000 "
    "collateral demand is lawful when judged as at 01-06-2024, when the ceiling "
    "was Rs 1,60,000 under RBI/2018-19/118, and a breach when judged as at "
    "01-09-2026, when RBI/2024-2025/96 has raised it to Rs 2,00,000. The version "
    "of the rule actually applied is bound into the signed certificate, so an "
    "assessment can be re-checked years later against the law that governed it. "
    "The same mechanism transfers KCC eligibility from the 2018 Master Circular "
    "to the RBI (Kisan Credit Card) Directions, 2026 on 01-01-2027 without any "
    "change to the program.",

    "The gate is one-directional. It can stop a refusal; it can never create "
    "one. Where a lender has approved a loan and a prudential ground happens to "
    "hold, the approval stands, because a permissive ground never compels a "
    "refusal. Equally, priority-sector classification is not an unconditional "
    "right to be lent to: a refusal on a ground the rules permit stands, with "
    "the entitlement recorded. A compliance auditor that can leave an applicant "
    "worse off than the lender did is not a compliance auditor.",

    "An assessment is reproducible after the law has moved on. The registry is "
    "data rather than program: a further circular is admitted into it at run "
    "time and takes effect at its own effective date, with no rule rewritten and "
    "no model retrained. Because the identifier of the version actually applied "
    "is inside the signed payload, re-executing an assessment of an earlier "
    "decision after such an extension reproduces the record byte for byte. "
    "Effective dating alone does not give this, and hash-chaining alone does not "
    "give it either; it is the conjunction that makes a compliance record worth "
    "re-checking years after it was issued, and it is verified as part of the "
    "evaluation harness rather than asserted.",
])

# ---- 5. Objectives ----------------------------------------------------------
H("Objective(s) of Invention")
num([
    "To encode the Reserve Bank of India's Kisan Credit Card, Priority Sector "
    "Lending and Modified Interest Subvention provisions as executable "
    "predicates in which every clause identifier resolves to a citable "
    "instrument carrying an issue date, a validity window and a legal weight.",

    "To take the ground a lender recorded for refusing an application and test "
    "that ground against the provision governing it, identifying the controlling "
    "clause for the decision, and to record whether that ground was the lender's "
    "own or was inferred from a model.",

    "To select, for each derivation, the version of each instrument that was in "
    "force on the date the decision was taken, so that a decision is judged "
    "against the law that governed it rather than the law in force at the time "
    "of the audit; and to hold the registry as data, so that a further "
    "instrument is admitted at run time without a rule being rewritten or a "
    "model retrained, and an assessment of an earlier decision re-executed "
    "afterwards reproduces its record exactly.",

    "To block a refusal that rests on an impermissible ground before it is "
    "issued and escalate the case to mandatory human review, while never "
    "converting an approval into a refusal and never disturbing a refusal that "
    "rests on a ground the rules permit.",

    "To detect breaches that persist alongside an approval, specifically a "
    "collateral demand at or below the statutory ceiling then in force and "
    "interest charged above the concessional rate.",

    "To rank a binding Reserve Bank direction above a state advisory, and a "
    "state advisory above the lender's own credit policy, where more than one "
    "bears on a case, and to carry that ranking onto the certificate.",

    "To generate a hash-chained, digitally signed compliance certificate that "
    "any party can verify offline without access to the lender's model or data, "
    "and to re-walk the whole ledger reporting the first broken link.",

    "To evaluate the system against cases derived independently from the "
    "instrument text, and to report the limits of the approach honestly "
    "alongside its results.",
])

# ---- 6. Working principle ---------------------------------------------------
H("Working principle of the invention (in brief)")
body("An application carries the applicant's category (owner cultivator, tenant "
     "farmer, oral lessee, share cropper, or a member of a self-help or "
     "joint-liability group), KCC registration, activity, landholding, income, "
     "existing obligations, requested amount, credit score, prior-default flag, "
     "whether collateral was demanded and the rate charged. The lender supplies "
     "its decision, the adverse-action reason code it recorded where it refused, "
     "and the date of the decision.")
body("Those facts, the decision, the ground and the date are asserted into a "
     "SWI-Prolog knowledge base holding the encoded rules. The registry selects, "
     "for each family of rules, the instrument version whose validity window "
     "contains the decision date. The engine then derives eligibility, "
     "priority-sector entitlement, small and marginal farmer status, "
     "collateral-free status, subvention eligibility and the effective rate, "
     "followed by the controlling provision and every breach that holds. Where "
     "the lender refused and the controlling provision shows the refusal rests "
     "on a ground the rules disallow, the refusal is marked unlawful, the gate "
     "substitutes mandatory human review, and the refusal never leaves the "
     "system. The certificate authority appends the record to a ledger, hashes "
     "it together with the previous record's hash, and signs the result with an "
     "Ed25519 key.")
figure("fig2_gate.png",
       "Figure 1. The gate. The same entitled farmer, refused on two different "
       "grounds recorded by the lender. A permitted ground stands; an "
       "impermissible one is stopped before the refusal is issued.")

# ---- 7. Detailed description ------------------------------------------------
H("Description of the invention in detail "
  "(Include drawing and or photograph as needed)")
sub("System components")
num([
    "Ground resolution. The lender's recorded adverse-action reason code is "
    "mapped onto the fact vocabulary the rule base reasons over; a code outside "
    "the map is carried through unchanged. Where no code is supplied, a "
    "gradient-boosted classifier over tabular application features returns a "
    "default probability and its contribution vector gives the leading ground, "
    "and the result is flagged as inferred. The model is deliberately ordinary; "
    "it stands in for the lender's existing engine and nothing is claimed in it.",

    "Symbolic entitlement engine. A SWI-Prolog rule base encodes the provisions "
    "as predicates including kcc_eligible/1, psl_entitled/1, "
    "small_or_marginal_farmer/1, collateral_free/1, subvention_eligible/1, "
    "effective_rate/2, violation/3 and controlling_clause/3. A wrapper asserts "
    "the facts, runs the queries, reads the derivation for an explanation trace, "
    "and retracts the facts so the engine is reusable across requests.",

    "Dated instrument registry. Each instrument is held as instrument(Tag, "
    "Citation, IssuedDate, EffectiveFrom, EffectiveUntil, LegalWeight, "
    "SourceStatus). The predicate in_force/2 tests an instrument against a date, "
    "and active_clause/3 selects, from the clauses of one rule family whose "
    "instruments were in force on that date, the one that took effect most "
    "recently. SourceStatus records whether the paragraph number and date were "
    "verified against the published text or remain approximate, so the "
    "certificate never asserts more precision than the source supports.",

    "Binding and constraint gate. Binding attaches the controlling provision "
    "together with the predicate, the observed value, the threshold and the "
    "margin. Where several breaches hold at once, the breach that concerns the "
    "decision under audit controls, while the others remain on the record. The "
    "gate compares the lender's decision with the lawful decision and enforces "
    "the latter only where the lender refused and the refusal is unlawful.",

    "Verifiable compliance certificate. Each decision becomes a payload holding "
    "the outcome, the provision, the citation and its legal weight, the "
    "predicate, the observed value, the threshold and the margin, every breach, "
    "the redressal channel, the ground and its provenance, the date of the "
    "decision, the date of law applied, the governing clause of each rule "
    "family, and the model and rule-base versions. The authority appends it to "
    "an append-only ledger, links it by SHA-256 hash to the previous record, and "
    "signs the hash with an Ed25519 key.",

    "Verification service. A verifier recomputes the hash from the certificate's "
    "own fields and checks the signature against the issuer's public key. A "
    "chain verifier re-walks the ledger and reports the first broken link. "
    "Neither needs the lender's model or data. A ledger of 200 certificates "
    "verifies in 81 milliseconds.",

    "Application interface. A service exposes audit, verify, ledger-verify, "
    "instrument-registry and reason-code endpoints and serves a browser form. A "
    "caseworker enters an application and the lender's decision, sees the "
    "outcome, the cited instrument and the certificate, and can run the "
    "verification and tamper checks in the browser.",
])

figure("fig1_architecture.png",
       "Figure 2. System architecture. The lender's decision and the ground it "
       "recorded enter at the left; what leaves at the right is a lawful outcome "
       "bound to a citable provision.")

sub("Architecture, layer by layer")
bullets([
    "Input: the application record, the lender's automated decision, the "
    "adverse-action reason code recorded for a refusal, and the decision date.",
    "Layer 1, ground resolution: the recorded reason code, or a model "
    "attribution marked as inferred.",
    "Layer 2, symbolic: entitlement, small and marginal status, effective rate, "
    "controlling provision and breaches, each carrying a citation, a legal "
    "weight and the version in force on the decision date.",
    "Layer 3, gate: an unlawful refusal is blocked and escalated to mandatory "
    "review; nothing else is disturbed.",
    "Layer 4, certificate: hash-chained and signed record in an append-only "
    "ledger.",
    "Layer 5, verification: per-certificate and whole-chain tamper checks, "
    "offline.",
    "Layer 6, interface: audit, verification and registry endpoints with a "
    "browser form.",
    "Deployment: a lender, a NABARD grievance desk or a district-level committee "
    "runs the auditor over live or contested decisions and hands the farmer a "
    "verifiable certificate.",
])

figure("fig6_temporal.png",
       "Figure 3. The dated instrument registry. One application, judged twice. "
       "The same collateral demand is lawful under the ceiling in force in 2024 "
       "and a breach under the ceiling in force in 2026, and the certificate "
       "records which version was applied.")

figure("fig3_certificate.png",
       "Figure 4. Certificate integrity. Editing any field changes that record's "
       "hash, which invalidates its signature and breaks every link after it.")

sub("Regulatory instruments encoded")
body("Every clause identifier emitted by the system resolves to one of the "
     "following, so a certificate cites a document the reader can retrieve. "
     "Legal weight is carried through to the certificate because a binding "
     "direction and a state advisory do not rank equally.", size=10)

table([
    ["Tag", "Instrument", "In force", "Weight"],
    ["COLL-10", "Credit Flow to Agriculture - Agricultural Loans - Waiver of "
     "Margin/Security Requirements, RPCD.PLFS.BC.No.85/05.04.02/2009-10, dated "
     "18-06-2010. Raised the collateral-free ceiling to Rs 1,00,000.",
     "18-06-2010 to\n06-02-2019", "binding"],

    ["PSL-16", "Master Direction - Priority Sector Lending - Targets and "
     "Classification, RBI/FIDD/2016-17/33, FIDD.CO.Plan.1/04.09.01/2016-17, "
     "dated 07-07-2016.",
     "07-07-2016 to\n03-09-2020", "binding"],

    ["KCC-MC", "Master Circular - Kisan Credit Card Scheme, RBI/2018-19/10, "
     "FIDD.CO.FSD.BC.No.6/05.05.010/2018-19, dated 04-07-2018. Paragraph 4 "
     "extends eligibility to tenant farmers, oral lessees, share croppers and "
     "SHG/JLG members; paragraph 12 covers margin and security.",
     "04-07-2018 to\n31-12-2026", "binding"],
    ["KCC-D26", "Reserve Bank of India (Kisan Credit Card) Directions, 2026, "
     "RBI/FIDD/2026-27/402, issued 19-06-2026. Applies to KCC loans sanctioned "
     "on or after 01-01-2027; earlier loans remain under KCC-MC until maturity "
     "or renewal. Eligibility categories carried forward.",
     "from 01-01-2027", "binding"],
    ["COLL-19", "Credit Flow to Agriculture - Collateral free agricultural "
     "loans, RBI/2018-19/118, FIDD.CO.FSD.BC.No.13/05.05.010/2018-19, dated "
     "07-02-2019. Raised the ceiling from Rs 1,00,000 to Rs 1,60,000.",
     "07-02-2019 to\n31-12-2024", "binding"],
    ["COLL-24", "Credit Flow to Agriculture - Collateral free agricultural "
     "loans, RBI/2024-2025/96, FIDD.CO.FSD.BC.No.10/05.05.010/2024-25, dated "
     "06-12-2024. Raises the ceiling to Rs 2,00,000 per borrower.",
     "from 01-01-2025", "binding"],
    ["PSL-20", "RBI (Priority Sector Lending - Targets and Classification) "
     "Directions, 2020, FIDD.CO.Plan.BC.5/04.09.01/2020-21, dated 04-09-2020.",
     "04-09-2020 to\n31-03-2025", "binding"],
    ["PSL-25", "RBI (Priority Sector Lending - Targets and Classification) "
     "Directions, 2025, RBI/FIDD/2024-25/128, "
     "FIDD.CO.PSD.BC.No.12/04.09.001/2024-25, dated 24-03-2025. Paragraph "
     "9.1(A) is farm credit to individual farmers, item (v) being KCC loans; "
     "paragraph 9.4 defines small and marginal farmers at up to two hectares, "
     "with landless tenant farmers, oral lessees and share croppers included, "
     "and allied-activity loans up to Rs 2,50,000 with no land criterion. "
     "Amended by RBI/FIDD/2025-26/196 dated 19-01-2026, which does not touch "
     "these provisions.",
     "from 01-04-2025", "binding"],
    ["MISS-2425", "Modified Interest Subvention Scheme for short term loans "
     "through the KCC, FY 2024-25, RBI/2024-25/59, "
     "FIDD.CO.FSD.BC.No.8/05.02.001/2024-25, dated 06-08-2024. Same concessional "
     "rate and ceiling as its successor; registered separately because which "
     "financial year's notification governed a decision is a different question "
     "from what it said, and it is the citation that has to be right.",
     "01-04-2024 to\n31-03-2025", "binding"],

    ["MISS-2526", "Modified Interest Subvention Scheme for short term loans "
     "through the KCC, FY 2025-26, RBI/2025-26/193, "
     "FIDD.CO.FSD.BC.No.10/05.02.001/2025-26. Concessional rate 7 per cent up "
     "to Rs 3,00,000; interest subvention of 1.5 per cent to lenders; "
     "prompt-repayment incentive of 3 per cent giving an effective 4 per cent. "
     "Loans taken exclusively for animal husbandry or fisheries carry the "
     "benefit up to Rs 2,00,000. The Union Budget 2025-26 announced an increase "
     "to Rs 5,00,000; the Cabinet approval of 28-05-2025 continued the scheme "
     "at Rs 3,00,000, so the operative ceiling remains Rs 3,00,000.",
     "from 01-04-2025", "binding"],
    ["KA-ADV", "Karnataka Finance Department letter to the State Level Bankers' "
     "Committee instructing banks not to decline farm loan proposals on CIBIL "
     "or similar scores. Applied only in Karnataka.",
     "c. 2020\n(date approximate)", "state advisory"],
    ["MH-ADV", "Government of Maharashtra direction to banks to stop requiring "
     "CIBIL scores for crop loans to farmers, June 2024. Applied only in "
     "Maharashtra.",
     "from 06-2024\n(date approximate)", "state advisory"],
    ["REGISTRY", "Not an instrument. Marks a decision whose governing rule "
     "family had no instrument in force on its date, so the record says so "
     "instead of borrowing a provision that did not govern it.",
     "-", "none"],

    ["LENDER", "The lender's own credit policy. Recorded as a named basis so "
     "that a refusal on prudential grounds does not cite a statutory provision "
     "that does not say it.",
     "-", "lender policy"],
], widths=[0.7, 4.35, 1.15, 1.0])

# ---- 8. Experimental validation ---------------------------------------------
H("Experimental validation results:")

sub("The data the evaluation rests on")
body("Three published datasets are used, and one thing that does not exist "
     "anywhere is identified as the binding limitation rather than worked "
     "around. The population is real: the NSS 77th round, Situation Assessment "
     "of Agricultural Households, 2019 (National Statistical Office, MoSPI, "
     "Report No. 587), covering 58,035 rural households, supplies the "
     "distribution of State, landholding, farmer category, loan amount, income "
     "and tenancy. The Agriculture Census 2015-16 (Phase-I), covering 146.45 "
     "million operational holdings, supplies an independent cross-check on the "
     "landholding distribution at the two-hectare boundary the priority-sector "
     "definition turns on. The UCI Statlog German Credit data, 1,000 real credit "
     "files with observed repayment outcomes, benchmarks the risk model against "
     "outcomes this work did not generate. Every table is extracted from the "
     "published documents by program and asserted against the figure the report "
     "prints, so no number is transcribed by hand.")

body("The same survey supplies the evidence that the problem is real. NSS 77 "
     "Statement 5.8 reports where agricultural households' outstanding credit "
     "comes from, by size of holding. Households possessing under one hundredth "
     "of a hectare - landless cultivators, the category the KCC Master Circular "
     "covers by name at paragraph 4 - take 28.0 per cent of their credit from "
     "institutional sources and 50.3 per cent from professional moneylenders "
     "alone. Households of four to ten hectares take 80.5 per cent from "
     "institutional sources. The gradient rises monotonically across every class "
     "up to ten hectares: a 52-point spread in access to formal credit, running "
     "in the opposite direction to the sub-target of 10 per cent of adjusted net "
     "bank credit that the Priority Sector Directions set for small and marginal "
     "farmers.")

body("What no dataset records, at loan level, anywhere in public, is a lender's "
     "decision on an agricultural credit application together with the "
     "adverse-action reason code recorded for a refusal. That record is the "
     "input this invention audits. Three fields of the evaluation corpus are "
     "therefore modelled and are marked as modelled throughout: the credit "
     "score, the lender's decision and the reason code. The modelling is not "
     "free. The credit score is latent, and its distribution per size class is "
     "fitted so that the share of applicants obtaining credit in the corpus "
     "reproduces the institutional share NSS Statement 5.8 measured for that "
     "class. The score is invented; the rate of access it produces is measured. "
     "Part E of the harness reports how closely, and the deviation is under one "
     "percentage point.")

sub("Six tracks, carrying different weight")
body("The first is a set of twenty-two cases written by hand from the text of "
     "the instruments, covering tenant farmers without title, collateral "
     "demanded above and below the ceiling, the lower subvention sub-ceiling for "
     "animal husbandry and fisheries, rate overcharge, prior default, high debt "
     "ratio, self-help group membership, the two-hectare small and marginal "
     "boundary on both sides, the allied-activity limit, state-specific "
     "advisories, refusals on permitted grounds, and applicants outside the "
     "scheme. These are independent of the corpus generator, so the engine can "
     "fail them and a misreading of the rules would show.")
body("The second is the calibrated corpus of 5,000 applications, evaluated "
     "twice over the same 1,000 sampled rows: once with the lender's decision "
     "and recorded reason code supplied, and once with neither supplied so the "
     "ground must be inferred. Each row carries the date its own decision was "
     "taken, drawn across the span the registry covers, so the corpus exercises "
     "supersession rather than judging every application under one day's law. "
     "Agreement there is a consistency check between two implementations of the "
     "same reading, not external validation, and is reported as such. The third "
     "track measures certificate integrity under field mutation. The fourth "
     "measures whether the instrument in force on the decision date is correctly "
     "selected, at every boundary in the registry and at the level of the "
     "outcome. The fifth measures the corpus against the published marginals it "
     "was drawn from. The sixth measures whether an assessment can be reproduced "
     "after the law has moved on.")

table([
    ["Measure", "Result"],
    ["Independent golden cases passed (hand-written from the instruments)", "22 of 22"],
    ["Controlling-provision binding accuracy, lender's reason code supplied", "100.0%  (1000/1000)"],
    ["Priority-sector entitlement agreement with corpus labels", "100.0%  (1000/1000)"],
    ["Collateral-free status agreement", "100.0%  (1000/1000)"],
    ["Subvention eligibility agreement", "100.0%  (1000/1000)"],
    ["Small and marginal farmer agreement", "100.0%  (1000/1000)"],
    ["Entitled farmers the rules protect, not left refused", "100.0%  (56/56)"],
    ["Refusals the rules permit, preserved (no over-protection)", "100.0%  (279/279)"],
    ["Unlawful refusals blocked before issuance", "100.0%  (56/56)"],
    ["Approvals never converted into refusals", "100.0%  (665/665)"],
    ["Certificate tamper detection under field mutation", "100.0%  (100/100)"],
    ["Governing clause correct at every registry boundary", "53 of 53"],
    ["Same facts judged on different dates, outcome correct", "13 of 13"],
    ["Assessment reproduced exactly after the registry was extended", "5 of 5"],
    ["Corpus vs NSS 77: largest deviation in access to formal credit", "0.94 points"],
    ["Corpus vs NSS 77: largest deviation in size-class distribution", "0.57 points"],
    ["Corpus vs Agriculture Census: small and marginal share", "87.95% vs 86.07%"],
    ["Inferred ground agrees with the lender's recorded reason code", "74.0%  (248/335)"],
    ["Binding accuracy when the ground is inferred rather than recorded", "94.5%  (945/1000)"],
    ["Entitled farmers protected when the ground is inferred", "98.2%  (55/56)"],
    ["Risk model, UCI German Credit, real repayment outcomes", "AUC 0.82"],
    ["Risk model, in-domain corpus, modelled label", "AUC 0.65"],
    ["Single audit, end to end (median 5.4 ms, p95 6.1 ms, 200 runs)", "5.4 ms"],
    ["Ledger of 200 certificates, full chain verification", "77 ms"],
    ["Automated test suite", "140 of 140 passing"],
], widths=[4.7, 2.5])

sub("Observations")
num([
    "The figures on entitlement, binding and gating are deterministic rather "
    "than fitted. Compliance is not a prediction: where the facts are right, the "
    "encoded provision decides the matter, so the engine is correct by "
    "construction and the corpus agreement is a consistency check between the "
    "Prolog rule base and an independent implementation of the same reading. "
    "That check is not idle - it caught a defect described below. But the "
    "twenty-two hand-written cases and the sixty-six temporal assertions are the "
    "meaningful tests, because they are taken from the instrument text and can "
    "genuinely disagree with the engine. What the invention adds is a citable "
    "and verifiable record, not a higher accuracy score.",

    "Only one of the two model figures is external evidence. The AUC of 0.82 is "
    "measured on 1,000 real credit files with observed repayment outcomes. The "
    "in-domain figure of 0.65 is measured against a label this work generated "
    "and says nothing about the world. The risk model is deliberately ordinary "
    "either way: it stands in for the lender's existing engine and nothing is "
    "claimed in it.",

    "The gap between the two corpus tracks remains the measured justification "
    "for the first claimed feature, and the figure reported flatters the "
    "fallback rather than the invention. In this corpus the recorded reason code "
    "is a function of the same features the risk model sees, so the model can "
    "learn it; a real lender's adverse-action code issues from its own policy "
    "and would agree less often. Read 74.0 per cent as an upper bound. Even at "
    "that bound the inferred ground is wrong in one refusal in four, and binding "
    "accuracy falls 5.5 points. An inferred ground is too loose to rest a legal "
    "conclusion on, which is why the engine takes the lender's recorded reason "
    "code as primary and marks any outcome derived otherwise on the certificate.",

    "Fourteen defects were found and corrected during development, each by "
    "reading the encoded rule against the published instrument or by exercising "
    "the system rather than by a failing test, and each is now covered by a "
    "regression test. Four are worth recording here because they bear on what is "
    "claimed. Two early ones made the system capable of an outcome worse for the "
    "farmer than the lender's own - the gate enforced the lawful outcome "
    "unconditionally, and every refusal of an entitled farmer was treated as "
    "unlawful - and both were corrected into the one-directional gate now "
    "claimed. A third arose at the registry's own date boundary: a cut placed "
    "before a clause lookup meant that a decision predating every registered "
    "priority-sector instrument failed its derivation silently and fell back on "
    "the lender's credit policy, on a certificate that recorded the same "
    "applicant as entitled. A fourth arose in the corpus labeller, which applied "
    "a State direction of June 2024 to refusals dated 2020 because it carried no "
    "validity window on State advisories; the rule base, which does test "
    "validity, disagreed with it, and the disagreement is how the defect "
    "surfaced. Both classes of defect are now answered structurally: a "
    "derivation that produces nothing raises rather than defaults, and a rule "
    "family with no instrument in force resolves to an explicit marker carrying "
    "no legal weight.",

    "Key management is implemented. Signing keys carry an identifier, a validity "
    "window and a status, in the same shape as the instrument registry, and the "
    "key identifier sits inside the signed payload so a certificate cannot later "
    "be re-attributed. Rotation supersedes a key; revocation records a date and a "
    "reason. Neither invalidates a record already issued: the verifier reports "
    "the key's status and leaves the weight of the record to the reader.",

    "The verifier distinguishes three states, and the distinction is load-"
    "bearing. A record whose hash no longer matches its contents is altered. A "
    "record whose hash matches but whose signature no key available verifies is "
    "intact but unattributable - nothing was edited; the issuing key is simply "
    "not held. Reporting the second as the first would tell a grievance officer "
    "that a record had been tampered with when the only thing lost was an "
    "attribution, and a compliance system that confuses the two is making an "
    "accusation it cannot support.",

    "The certificate proves that a record has not been altered since issue and "
    "which provision, as at which date, was applied to produce it. It does not "
    "attest that the facts entered were true, and the trust model assumes the "
    "issuing key was held honestly while it was in force.",
])

# ---- 9. Aspects needing protection -----------------------------------------
H("What aspect(s) of the invention need(s) protection?")
num([
    "The method of testing the ground recorded by a lender for refusing a credit "
    "application against the statutory provision governing that ground, and "
    "identifying the controlling provision for the decision, together with the "
    "recording on the output of whether that ground was the lender's own "
    "recorded reason or was inferred from a model.",

    "The dated instrument registry, in which every clause resolves to a citable "
    "instrument carrying an issue date, a validity window and a legal weight, "
    "and in which the version of a rule applied to a decision is selected by the "
    "date the decision was taken and bound into the output record.",

    "The resolution of conflicting authority, in which a binding central "
    "direction outranks a state advisory and a state advisory outranks the "
    "lender's own credit policy, with the rank carried onto the output.",

    "The one-directional constraint gate that blocks an impermissible refusal of "
    "an entitled applicant before it is issued and substitutes mandatory human "
    "review, while never converting an approval into a refusal and never "
    "disturbing a refusal resting on a permitted ground, as distinct from "
    "explaining a refusal after the event.",

    "The verifiable compliance certificate: a hash-chained, digitally signed "
    "record binding the outcome to a named instrument, its legal weight, the "
    "predicate, the observed value and margin, the provenance of the ground and "
    "the date of law applied, verifiable offline without access to the lender's "
    "model or data.",

    "The detection of breaches that persist alongside an approval, including a "
    "collateral demand at or below the statutory ceiling then in force and "
    "interest above the concessional rate.",

    "The reproducibility of an assessment after the rule set has changed. The "
    "registry is data rather than program, so a further instrument is admitted "
    "into it at run time and takes effect at its own effective date, with no "
    "rule rewritten and no model retrained; and because the identifier of the "
    "version actually applied is inside the signed payload, re-executing an "
    "assessment of an earlier decision after that extension reproduces the "
    "record byte for byte. This is the conjunction that neither effective dating "
    "nor hash-chaining provides alone, and it is the property that makes a "
    "compliance record worth re-checking years after it was issued.",

    "The dated registry of issuing keys, carrying for each key an identifier, a "
    "validity window and a status, with the key identifier inside the signed "
    "payload so a record cannot afterwards be re-attributed; and the reporting "
    "of a superseded or revoked key as a qualification on a record that remains "
    "intact, rather than as an invalidation of it.",

    "The verifier's separation of three states - a record altered after issue, a "
    "record intact and attributable, and a record intact but unattributable "
    "because no available key verifies its signature - so that the absence of a "
    "key is never reported as evidence that a record was tampered with.",

    "The recording on the output of the provenance of its own sources: whether "
    "the cited paragraph number and instrument date were verified against the "
    "published text or remain approximate, so that a record never asserts more "
    "precision than its source supports.",

    "The system and apparatus combining the ground-resolution module, the "
    "entitlement engine with its dated instrument registry, the constraint gate, "
    "the certificate authority with its dated key registry, and the verification "
    "service for auditing agricultural credit decisions.",
])

sub("Note on Section 3(k) of the Patents Act, 1970")
body("Section 3(k) excludes a mathematical method, a business method, a "
     "computer programme per se and algorithms. The three exclusions do not "
     "carry equal force and the distinction governs how this application should "
     "be drafted. The computer-programme exclusion is qualified by the words "
     "'per se', and a demonstrated technical effect answers it, as held in Ferid "
     "Allani v. Union of India. The business-method exclusion is not so "
     "qualified. The Guidelines for Examination of Computer Related Inventions, "
     "2025, issued 29 July 2025, confirm that where the substance of an "
     "invention is a business, commercial or financial activity it is excluded "
     "even if it involves a technical solution or demonstrates technical "
     "advancement. An argument resting on technical effect alone would therefore "
     "answer the wrong limb.", size=10)
body("The route through is the one taken in Comviva Technologies Ltd v. "
     "Assistant Controller of Patents and Designs (Delhi High Court, 12 November "
     "2024), where an electronic payment invention was held patentable because "
     "its substance was the authentication of a transaction rather than the "
     "transaction itself, and in Priya Randolph v. Deputy Controller (Madras "
     "High Court, 20 December 2023), where involvement of a business method did "
     "not by itself render a data-privacy invention unpatentable. Accordingly "
     "the claims should be drafted apparatus first, directed to a "
     "decision-verification system comprising a symbolic inference engine, an "
     "instrument registry storing for each clause a source reference, an "
     "effective date and an authority rank, a constraint module, and a "
     "certificate authority generating an append-only record cryptographically "
     "chained to its predecessor and signed, such that any alteration to any "
     "stored field is detectable by a verifier having no access to the "
     "predictive model or its training data. A method claim should follow, "
     "reciting measurable outputs: the provision identifier, the authority rank, "
     "the observed value and threshold, the date of law applied, the hash and "
     "the signature. The agricultural-credit provisions belong in the "
     "description as the worked embodiment; placing them in the independent "
     "claim would make the claim about lending. The distinction from the "
     "law-as-logic and loan-compliance prior art should be stated in the "
     "specification rather than left to the examiner.", size=10)
body("On technical effect, three consequences should be recited in the "
     "specification because each is a property of the machine rather than of the "
     "lending it is applied to, and each is measured above. First, "
     "reproducibility: an assessment re-executed after the rule set has been "
     "extended reproduces its record byte for byte, which is deterministic "
     "re-execution of a computation whose rule set has since mutated. Second, "
     "the resource requirement for independent re-verification falls from the "
     "whole decisioning system and its training data to a constant-size "
     "artifact and a thirty-two-byte key, with no network access - a ledger of "
     "200 records verifies in 77 milliseconds. Third, admitting a further "
     "instrument is a data insertion, so extension costs no change to executable "
     "logic and no retraining. An argument resting on the legal or economic "
     "benefit to a borrower would be read as a business effect and would answer "
     "the wrong limb.", size=10)
body("A registered patent agent should conduct a formal InPASS and Espacenet "
     "search before the complete specification is settled. The references above "
     "were located through public patent databases and are cited as found, "
     "including those, such as US 9,818,087, that are adverse on the temporal "
     "aspect. Citing them here is deliberate: art that the applicant has "
     "identified and distinguished is worth more than art the examiner finds "
     "first.", size=10)

# ---- 10. TRL ---------------------------------------------------------------
doc.add_page_break()
H("What is Technology readiness level of your invention? "
  "(Tick the appropriate TRL)")

trl = doc.add_table(rows=0, cols=9)
trl.style = "Table Grid"
trl.alignment = WD_TABLE_ALIGNMENT.CENTER
trl.autofit = False

r0 = trl.add_row().cells
for c in r0:
    c.width = Inches(0.8)
a = r0[0].merge(r0[1]).merge(r0[2])
b = r0[3].merge(r0[4]).merge(r0[5])
c_ = r0[6].merge(r0[7]).merge(r0[8])
for cell, lab in ((a, "Research"), (b, "Development"), (c_, "Deployment")):
    setc(cell, lab, bold=True, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
    shade(cell, "1F3B73")
    for para in cell.paragraphs:
        for run in para.runs:
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

r1 = trl.add_row().cells
for i in range(9):
    r1[i].width = Inches(0.8)
    setc(r1[i], f"TRL {i+1}", bold=True, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
    shade(r1[i], "DCE3F0" if i != 3 else "FCE9C8")

DESC = ["Basic principles observed", "Technology concept formulated",
        "Experimental proof of concept", "Technology validated in a lab",
        "Technology validated in a relevant environment",
        "Technology demonstrated in a relevant environment",
        "System prototype demonstration in an operational environment",
        "System complete and qualified",
        "Actual system proven in an operational environment"]
r2 = trl.add_row().cells
for i, dsc in enumerate(DESC):
    r2[i].width = Inches(0.8)
    setc(r2[i], dsc, size=7.5, align=WD_ALIGN_PARAGRAPH.CENTER)
    if i == 3:
        shade(r2[i], "FCE9C8")

r3 = trl.add_row().cells
for i in range(9):
    r3[i].width = Inches(0.8)
    if i == 3:
        setc(r3[i], "✓", bold=True, size=16, color=ACC,
             align=WD_ALIGN_PARAGRAPH.CENTER)
        shade(r3[i], "FCE9C8")
    else:
        setc(r3[i], "", size=9)

for row in trl.rows:
    trPr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    trPr.append(cant)

body("")
body("TRL 4, validated in the laboratory. The ground-resolution module, the "
     "symbolic engine with its dated instrument registry, the gate, the signed "
     "ledger and the verification service are implemented and exercised "
     "together, against an independent set of twenty-two hand-written cases, a "
     "synthetic corpus of 5,000 applications evaluated on two tracks, a "
     "certificate-integrity test and a set of supersession checks, with 63 "
     "automated tests passing. Reaching TRL 5 requires anonymised live decision "
     "records and a field trial with a lead bank or a grievance desk.", size=10)

doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("----------------------END OF THE DOCUMENT-----------------------------")
r.font.size = Pt(9)
r.font.color.rgb = CAP

out = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT
doc.save(out)
print(f"wrote {out}")
