# -*- coding: utf-8 -*-
"""Build the 20-slide Review-1 presentation for KisanCert.

Covers the four graded components: title and abstract, problem definition and
literature survey, objectives and scope, and the proposed architecture. Figures
are the same ones used in the Review-1 document, so the two stay consistent.

Usage:  python3 docs/build_review1_ppt.py [output.pptx]
"""
import os
import sys

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

HERE = os.path.dirname(os.path.abspath(__file__))
DIAG = os.path.join(HERE, "diagrams")
ASSETS = os.path.join(HERE, "review1_assets")
DEFAULT_OUT = os.path.join(
    os.path.expanduser("~"), "Documents", "my projects", "ganga",
    "SWE3004_Review1_KisanCert_22MIS0340.pptx")

NAVY = RGBColor(0x1F, 0x3B, 0x73)
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x55, 0x5F, 0x6C)
SEAL = RGBColor(0x0E, 0x7C, 0x66)
CRIT = RGBColor(0xC0, 0x49, 0x2F)
GOLD = RGBColor(0x9A, 0x6F, 0x16)
LIGHT = RGBColor(0xF2, 0xF4, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

SW = prs.slide_width
SH = prs.slide_height
FOOT = "22MIS0340 – Hariharan S  |  SWE3004 Review-1"

_n = {"i": 0}


def tb(slide, x, y, w, h, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.paragraphs[0].alignment = align
    return tf


def put(tf, text, size=18, bold=False, color=INK, space=8, first=False,
        align=None, italic=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.space_after = Pt(space)
    if align is not None:
        p.alignment = align
    r = p.add_run(); r.text = text
    f = r.font
    f.size = Pt(size); f.bold = bold; f.italic = italic
    f.color.rgb = color; f.name = "Calibri"
    return p


def bullet(tf, text, size=17, color=INK, space=9, indent=0, first=False, bold=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.space_after = Pt(space)
    p.level = indent
    r = p.add_run(); r.text = ("•  " if indent == 0 else "–  ") + text
    f = r.font
    f.size = Pt(size); f.color.rgb = color; f.name = "Calibri"; f.bold = bold
    return p


def band(slide):
    """Thin navy band at the top of a content slide."""
    from pptx.enum.shapes import MSO_SHAPE
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, Inches(0.06))
    s.fill.solid(); s.fill.fore_color.rgb = NAVY
    s.line.fill.background()
    s.shadow.inherit = False


def slide(title, sub=None):
    _n["i"] += 1
    s = prs.slides.add_slide(BLANK)
    band(s)
    t = tb(s, 0.6, 0.34, 12.1, 0.8)
    put(t, title, 30, True, NAVY, 2, first=True)
    if sub:
        st = tb(s, 0.6, 1.06, 12.1, 0.5)
        put(st, sub, 15, False, MUTED, 0, first=True)
    # footer + slide number
    f = tb(s, 0.6, 6.95, 9.0, 0.35)
    put(f, FOOT, 10, False, MUTED, 0, first=True)
    n = tb(s, 12.2, 6.95, 0.6, 0.35, align=PP_ALIGN.RIGHT)
    put(n, str(_n["i"]), 10, True, NAVY, 0, first=True, align=PP_ALIGN.RIGHT)
    return s


def pic(slide, fname, x, y, w):
    path = os.path.join(DIAG, fname)
    if not os.path.exists(path):
        raise SystemExit("missing " + path)
    slide.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(w))


def card(slide, x, y, w, h, head, body, accent=NAVY, hsize=15, bsize=13):
    from pptx.enum.shapes import MSO_SHAPE
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                 Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid(); box.fill.fore_color.rgb = LIGHT
    box.line.color.rgb = accent; box.line.width = Pt(1.25)
    box.shadow.inherit = False
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.16); tf.margin_right = Inches(0.16)
    tf.margin_top = Inches(0.12)
    put(tf, head, hsize, True, accent, 4, first=True)
    for line in body:
        put(tf, line, bsize, False, INK, 3)
    return box


# ---------------------------------------------------------------- 1 title
s = prs.slides.add_slide(BLANK)
from pptx.enum.shapes import MSO_SHAPE
hero = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, Inches(0.11))
hero.fill.solid(); hero.fill.fore_color.rgb = NAVY
hero.line.fill.background(); hero.shadow.inherit = False

logo = os.path.join(ASSETS, "image1.jpeg")
if os.path.exists(logo):
    s.shapes.add_picture(logo, Inches(4.72), Inches(0.5), width=Inches(3.9))

t = tb(s, 0.9, 1.75, 11.5, 1.9, align=PP_ALIGN.CENTER)
put(t, "KisanCert", 46, True, NAVY, 6, first=True, align=PP_ALIGN.CENTER)
put(t, "A Neuro-Symbolic Entitlement-Compliance Auditor for Priority-Sector "
       "Agricultural Credit with Verifiable Statutory Compliance Certificates",
    19, False, INK, 0, align=PP_ALIGN.CENTER)

m = tb(s, 0.9, 3.95, 11.5, 2.4, align=PP_ALIGN.CENTER)
put(m, "22MIS0340  –  Hariharan S", 20, True, INK, 12, first=True, align=PP_ALIGN.CENTER)
put(m, "Under the Guidance of", 14, False, MUTED, 2, align=PP_ALIGN.CENTER)
put(m, "Dr. ____________________", 16, True, INK, 14, align=PP_ALIGN.CENTER)
put(m, "SWE3004 – Software Design and Development Project    |    Review-1",
    14, False, INK, 3, align=PP_ALIGN.CENTER)
put(m, "Department of Software and Systems Engineering", 13, False, MUTED, 2,
    align=PP_ALIGN.CENTER)
put(m, "School of Computer Science Engineering and Information Systems", 13,
    False, MUTED, 2, align=PP_ALIGN.CENTER)
put(m, "Fall Semester 2026-2027    |    Date: 13.8.2026", 13, False, MUTED, 0,
    align=PP_ALIGN.CENTER)
_n["i"] = 1

# ---------------------------------------------------------------- 2 outline
s = slide("Outline")
tf = tb(s, 0.95, 1.7, 5.6, 5.0)
for i, x in enumerate(["Background and motivation", "Problem statement",
                       "Literature survey", "Findings and the gap"], start=1):
    put(tf, f"{i}.   {x}", 20, False, INK, 20, first=(i == 1))
tf2 = tb(s, 7.0, 1.7, 5.6, 5.0)
for i, x in enumerate(["Objectives and scope", "Proposed system",
                       "Architecture and UML", "Methodology and summary"], start=5):
    put(tf2, f"{i}.   {x}", 20, False, INK, 20, first=(i == 5))

# ---------------------------------------------------------------- 3 background
s = slide("Background: the Kisan Credit Card scheme",
          "Agricultural credit in India is delivered through a scheme that grants measurable legal rights")
tf = tb(s, 0.85, 1.75, 11.6, 2.2)
bullet(tf, "Over seven crore KCC accounts; the principal channel for short-term crop credit.",
       18, INK, 12, first=True)
bullet(tf, "RBI instruments give the borrower specific, checkable entitlements, not vague protections.",
       18, INK, 12)
card(s, 0.85, 3.5, 3.7, 1.55, "Collateral-free ceiling",
     ["Rs 2,00,000 per borrower", "RBI/2024-2025/96, from 01-01-2025"], SEAL)
card(s, 4.82, 3.5, 3.7, 1.55, "Subvented crop loan",
     ["Up to Rs 3,00,000 at 7%", "3% prompt-repayment incentive → 4%"], SEAL)
card(s, 8.79, 3.5, 3.7, 1.55, "Eligibility without title",
     ["Tenant farmers, oral lessees,", "share croppers, SHG and JLG members"], SEAL)
tf3 = tb(s, 0.85, 5.35, 11.6, 1.0)
put(tf3, "These are numeric, checkable thresholds. That is precisely what makes them "
         "encodable as executable logic.", 17, True, NAVY, 0, first=True)

# ---------------------------------------------------------------- 4 motivation
s = slide("Motivation: the failure is documented, not hypothetical")
tf = tb(s, 0.85, 1.75, 11.6, 2.4)
bullet(tf, "Banks refuse entitled farmers because a scoring model reads a thin credit "
           "file as high risk.", 19, INK, 14, first=True)
bullet(tf, "Karnataka issued a written instruction to banks to stop applying credit "
           "scores to farm loans.", 19, INK, 14)
bullet(tf, "A model trained on history penalises exactly the farmers the regulation "
           "protects for having thin files.", 19, INK, 14)
card(s, 0.85, 4.35, 5.6, 2.0, "What the bank can say today",
     ["credit_score      −0.29", "existing_debt     −0.18", "",
      "A number. No law named. Not auditable,", "and not appealable."], CRIT, 17, 15)
card(s, 6.85, 4.35, 5.6, 2.0, "What the farmer actually needs",
     ["The provision that governs the refusal,",
      "whether it was lawful, and proof of that",
      "assessment usable at a grievance forum."], SEAL, 17, 15)

# ---------------------------------------------------------------- 5 problem statement
s = slide("Problem statement",
          "Automated agricultural credit decisions cannot presently be shown to comply with the rules governing them")
card(s, 0.85, 1.85, 3.75, 2.5, "1. No legal ground",
     ["An attribution names the variable that",
      "moved a score, never the provision that",
      "decides whether the outcome was lawful."], CRIT, 17, 14)
card(s, 4.79, 1.85, 3.75, 2.5, "2. Descriptive only",
     ["Every method runs after the decision.",
      "None can prevent a refusal resting on a",
      "ground the rules disallow."], CRIT, 17, 14)
card(s, 8.73, 1.85, 3.75, 2.5, "3. Approvals unchecked",
     ["A sanctioned loan may still demand",
      "collateral below the ceiling or charge",
      "above the capped rate. Nothing records it."], CRIT, 17, 14)
tf = tb(s, 0.85, 4.75, 11.6, 1.9)
put(tf, "Problem addressed", 18, True, NAVY, 8, first=True)
put(tf, "For each automated agricultural credit decision, determine the controlling "
        "regulatory provision, block the decision when it rests on an impermissible "
        "ground, and produce tamper-evident proof of that assessment which can be "
        "verified without access to the lender's model or data.", 18, False, INK, 0)

# ---------------------------------------------------------------- 6 why existing fails
s = slide("Why existing explainability is not enough")
tbl_x, tbl_y = 0.85, 1.8
rows = [
    ("", "Attribution (SHAP, LIME)", "What compliance requires"),
    ("Output", "Ranked feature contributions", "The controlling statutory provision"),
    ("Timing", "After the decision is issued", "Before the decision is issued"),
    ("Audit", "Needs the model to reproduce", "Verifiable offline by any party"),
    ("Effect", "Describes the refusal", "Prevents an unlawful refusal"),
]
tbl = s.shapes.add_table(len(rows), 3, Inches(tbl_x), Inches(tbl_y),
                         Inches(11.6), Inches(3.5)).table
tbl.columns[0].width = Inches(1.9)
tbl.columns[1].width = Inches(4.85)
tbl.columns[2].width = Inches(4.85)
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        para = cell.text_frame.paragraphs[0]
        para.alignment = PP_ALIGN.LEFT
        if para.runs:
            f = para.runs[0].font
            f.size = Pt(15); f.name = "Calibri"
            f.bold = (r == 0) or (c == 0)
            f.color.rgb = WHITE if r == 0 else (NAVY if c == 0 else INK)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if r == 0 else (
            LIGHT if r % 2 == 0 else WHITE)
tf = tb(s, 0.85, 5.6, 11.6, 0.9)
put(tf, "The gap is not accuracy. It is legal accountability.", 20, True, NAVY, 0,
    first=True)

# ---------------------------------------------------------------- 7 lit survey scope
s = slide("Literature survey", "Twenty peer-reviewed works, each verified against its publisher record before inclusion")
card(s, 0.85, 1.9, 2.82, 2.5, "Agricultural credit",
     ["Panja & Chowdhury 2026", "Chai et al. 2025", "Kumar et al. 2021", "S & Singh 2025"], SEAL, 16, 14)
card(s, 3.92, 1.9, 2.82, 2.5, "Explainability",
     ["Barredo Arrieta et al. 2020", "Dastile & Celik 2021", "Dastile et al. 2022",
      "Bücker et al. 2022", "Wachter et al. 2017"], NAVY, 16, 14)
card(s, 6.99, 1.9, 2.82, 2.5, "Benchmarks",
     ["Lessmann et al. 2015", "Gunnarsson et al. 2021", "Moscato et al. 2021",
      "Dastile et al. 2020"], NAVY, 16, 14)
card(s, 10.06, 1.9, 2.42, 2.5, "Neuro-symbolic",
     ["Sergot et al. 1986", "Wang et al. 2025", "DeLong et al. 2025",
      "Badreddine et al. 2022", "Manhaeve et al. 2021"], GOLD, 16, 14)
tf = tb(s, 0.85, 4.75, 11.6, 1.8)
put(tf, "Venues include IEEE TPAMI, IEEE TNNLS, IEEE Access, European Journal of "
        "Operational Research, Artificial Intelligence, Information Fusion, Expert "
        "Systems with Applications and IIMB Management Review.", 16, False, MUTED, 10,
    first=True)
put(tf, "Every entry carries a DOI checked against CrossRef. No citation was written "
        "from memory.", 17, True, SEAL, 0)

# ---------------------------------------------------------------- 8 lit agri
s = slide("Literature: agricultural and rural credit scoring")
tf = tb(s, 0.85, 1.7, 11.6, 4.6)
put(tf, "Panja & Chowdhury (2026), IIMB Management Review", 18, True, NAVY, 3, first=True)
bullet(tf, "Merit: the closest work to this domain. A KCC-specific scoring model "
           "combining NLP on application text with machine learning.", 16, INK, 3, 1)
bullet(tf, "Demerit: produces a score. Never tests whether a refusal is lawful, cites "
           "no provision, cannot stop a refusal, leaves no verifiable record.", 16, CRIT, 12, 1)
put(tf, "Chai, Abedin, Yang & Shi (2025), Pacific-Basin Finance Journal", 18, True, NAVY, 3)
bullet(tf, "Merit: explainable hybrid ensemble aimed specifically at farmers in "
           "microfinance.", 16, INK, 3, 1)
bullet(tf, "Demerit: explains a statistical score, not a legal outcome. No entitlement "
           "test and no way to prevent an unlawful refusal.", 16, CRIT, 12, 1)
put(tf, "Kumar, Sharma & Mahdavi (2021), Risks  ·  S & Singh (2025), Indian J. Agricultural Sciences",
    18, True, NAVY, 3)
bullet(tf, "Merit: establish the thin-file problem and the scale of KCC uptake "
           "empirically.", 16, INK, 3, 1)
bullet(tf, "Demerit: a review and an economic study. Neither offers a method for "
           "assessing an individual lending decision.", 16, CRIT, 0, 1)

# ---------------------------------------------------------------- 9 lit xai
s = slide("Literature: explainability in credit decisions")
tf = tb(s, 0.85, 1.7, 11.6, 4.6)
put(tf, "Barredo Arrieta et al. (2020), Information Fusion", 18, True, NAVY, 3, first=True)
bullet(tf, "Merit: the standard XAI survey; argues explanations must be framed for a "
           "specific audience.", 16, INK, 3, 1)
bullet(tf, "Demerit: stays within statistical explanation, never connecting an "
           "explanation to a legal provision.", 16, CRIT, 10, 1)
put(tf, "Dastile et al. (2021, 2022), IEEE Access  ·  Bueff et al. (2022), ESWA",
    18, True, NAVY, 3)
bullet(tf, "Merit: counterfactuals tell an applicant what change would flip the "
           "outcome, which is more actionable.", 16, INK, 3, 1)
bullet(tf, "Demerit: a counterfactual still cannot show that a refusal breached a "
           "rule, nor prevent it.", 16, CRIT, 10, 1)
put(tf, "Bücker et al. (2022), JORS  ·  Wachter et al. (2017), Harvard JOLT", 18, True, NAVY, 3)
bullet(tf, "Merit: the closest work on auditability, and the clearest statement of why "
           "automated decisions need justification in law.", 16, INK, 3, 1)
bullet(tf, "Demerit: auditability via interpretable modelling and documentation. No "
           "provision cited, no tamper-evident artifact.", 16, CRIT, 0, 1)

# ---------------------------------------------------------------- 10 lit neurosymbolic
s = slide("Literature: neuro-symbolic methods and law as logic")
tf = tb(s, 0.85, 1.7, 11.6, 3.3)
put(tf, "Sergot et al. (1986), Communications of the ACM", 18, True, GOLD, 3, first=True)
bullet(tf, "Merit: showed a statute can be executable Prolog and queried for "
           "entitlement. This project builds on that method.", 16, INK, 3, 1)
bullet(tf, "Demerit: reasons over facts a person supplies. No model decision to audit, "
           "no gate, no signed artifact.", 16, CRIT, 10, 1)
put(tf, "Wang et al. (2025) TPAMI  ·  DeLong et al. (2025) TNNLS  ·  Badreddine et al. "
        "(2022)  ·  Manhaeve et al. (2021)", 18, True, NAVY, 3)
bullet(tf, "Merit: establish neuro-symbolic integration as mature, including logic used "
           "as a learning constraint.", 16, INK, 3, 1)
bullet(tf, "Demerit: constraints are soft and probabilistic; a statutory threshold is "
           "exact. None produces a legal citation.", 16, CRIT, 0, 1)
card(s, 0.85, 5.25, 11.6, 1.2, "Note on novelty",
     ["Encoding law as logic is forty years old. This is stated openly rather than "
      "left for an examiner to find; the distinction is what the system does with it."],
     GOLD, 16, 15)

# ---------------------------------------------------------------- 11 findings / gap
s = slide("Findings: three traditions that do not meet")
card(s, 0.85, 1.9, 3.75, 2.3, "Credit scoring",
     ["Predicts risk accurately.", "", "Never asks whether a decision", "is lawful."], NAVY, 17, 15)
card(s, 4.79, 1.9, 3.75, 2.3, "Explainability",
     ["Makes a decision legible", "in statistical terms.", "",
      "Cannot name the provision."], NAVY, 17, 15)
card(s, 8.73, 1.9, 3.75, 2.3, "Law as logic",
     ["Encodes statute as", "executable rules.", "",
      "Judges a person, not a system."], GOLD, 17, 15)
tf = tb(s, 0.85, 4.5, 11.6, 2.0)
put(tf, "The gap this project fills", 19, True, SEAL, 8, first=True)
put(tf, "No reviewed work takes the ground on which an automated lending decision was "
        "made, tests that ground against the governing provision, prevents the decision "
        "when the ground is impermissible, and issues a verifiable record of the "
        "assessment.", 18, False, INK, 0)

# ---------------------------------------------------------------- 12 objectives
s = slide("Objectives")
tf = tb(s, 0.85, 1.7, 11.6, 5.0)
objs = [
    "Encode KCC, Priority Sector Lending and Modified Interest Subvention provisions as "
    "executable predicates, each resolving to a citable RBI instrument with a date and legal weight.",
    "Extract the ground on which an automated model refused an application and test it "
    "against the provision governing that ground.",
    "Block a refusal resting on an impermissible ground before it is issued, escalating "
    "the case to mandatory human review.",
    "Detect breaches that persist alongside an approval: collateral demanded below the "
    "Rs 2,00,000 ceiling, interest above the concessional rate.",
    "Issue a hash-chained, digitally signed compliance certificate verifiable offline, "
    "ranking a binding RBI direction above a state advisory.",
    "Evaluate against cases derived independently from the instrument text, and report "
    "the limits of the approach honestly.",
]
for i, o in enumerate(objs):
    bullet(tf, o, 17, INK, 14, first=(i == 0))

# ---------------------------------------------------------------- 13 scope
s = slide("Scope of the project")
tf = tb(s, 0.85, 1.75, 5.7, 4.6)
put(tf, "In scope", 20, True, SEAL, 10, first=True)
bullet(tf, "Short-term crop and allied-activity loans under the KCC scheme.", 16, INK, 9)
bullet(tf, "Owner cultivators, tenant farmers, oral lessees, share croppers, SHG and JLG members.", 16, INK, 9)
bullet(tf, "Risk model, rule engine, gate, certificate ledger, verification service and browser interface.", 16, INK, 9)
bullet(tf, "Evaluation on public and rule-consistent synthetic data.", 16, INK, 9)

tf2 = tb(s, 6.85, 1.75, 5.7, 4.6)
put(tf2, "Out of scope", 20, True, CRIT, 10, first=True)
bullet(tf2, "Term loans, gold loans and non-agricultural retail lending.", 16, INK, 9)
bullet(tf2, "Integration with a live core banking system.", 16, INK, 9)
bullet(tf2, "Real borrower records; no loan-level KCC dataset is publicly available.", 16, INK, 9)
bullet(tf2, "Any determination that the facts supplied on an application are true.", 16, INK, 9)

# ---------------------------------------------------------------- 14 proposed system
s = slide("Proposed system", "Six layers. The system audits a lending decision rather than producing one")
L = [("L1  Neural", "Risk probability and the leading ground for refusal", NAVY),
     ("L2  Symbolic", "Entitlement, effective rate, controlling provision, violations", NAVY),
     ("L3  Gate", "Blocks an impermissible refusal before it is issued", GOLD),
     ("L4  Certificate", "Hash-chained and Ed25519-signed record in a ledger", SEAL),
     ("L5  Verification", "Per-certificate and whole-chain tamper checks, offline", SEAL),
     ("L6  Interface", "Audit, verify and ledger-verify endpoints with a browser form", NAVY)]
y = 1.75
for name, desc, col in L:
    card(s, 0.85, y, 11.6, 0.75, name + "   —   " + desc, [], col, 16, 13)
    y += 0.85

# ---------------------------------------------------------------- 15 architecture
s = slide("System architecture", "Fig. 9.1  The lender's decision enters at the left; a lawful, citable outcome leaves at the right")
pic(s, "fig1_architecture.png", 0.62, 1.85, 12.1)

# ---------------------------------------------------------------- 16 the gate
s = slide("Core contribution: the constraint gate",
          "The same entitled farmer, refused on two different grounds")
pic(s, "fig2_gate.png", 3.05, 1.55, 7.25)

# ---------------------------------------------------------------- 17 certificate
s = slide("Verifiable compliance certificate",
          "Editing any field changes that record's hash, invalidating its signature and breaking every later link")
pic(s, "fig3_certificate.png", 0.9, 1.95, 11.5)

# ---------------------------------------------------------------- 18 use case
s = slide("Use case diagram", "Fig. 10.1")
pic(s, "fig4_usecase.png", 1.75, 1.6, 9.8)

# ---------------------------------------------------------------- 19 class
s = slide("Class diagram", "Fig. 10.2  Drawn from the implemented classes, not an idealised design")
pic(s, "fig5_class.png", 1.5, 1.65, 10.3)

# ---------------------------------------------------------------- 20 methodology + summary
s = slide("Methodology and summary")
tf = tb(s, 0.85, 1.7, 5.7, 4.8)
put(tf, "Methodology", 20, True, NAVY, 8, first=True)
for x in ["Generate a rule-consistent synthetic corpus with ground-truth outcomes.",
          "Train a gradient-boosted risk model; take its top contribution as the refusal ground.",
          "Encode the provisions in Prolog with an instrument registry.",
          "Bind the decision to a clause; gate impermissible refusals.",
          "Append, hash-chain and sign each certificate.",
          "Evaluate on independent hand-written cases plus a corpus check."]:
    bullet(tf, x, 15, INK, 7)

tf2 = tb(s, 6.85, 1.7, 5.7, 4.8)
put(tf2, "Status and next steps", 20, True, NAVY, 8, first=True)
for x in ["Working prototype: model, rule engine, gate, ledger, verifier and interface.",
          "12 of 12 independent legal cases answered correctly.",
          "Every unlawful refusal blocked; genuine refusals preserved.",
          "Every mutated certificate rejected on verification."]:
    bullet(tf2, x, 15, INK, 7)
put(tf2, "Stated limits", 17, True, GOLD, 6)
for x in ["The certificate proves a record has not changed, not that its inputs were true.",
          "Inferring the refusal ground from an attribution is too loose; a deployment "
          "should use the lender's recorded reason code."]:
    bullet(tf2, x, 14, MUTED, 5)

out = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT
prs.save(out)
print("SAVED:", out)
print("slides:", len(prs.slides.__iter__.__self__._sldIdLst))
