# -*- coding: utf-8 -*-
"""Build the Review-1 presentation for KisanCert.

Follows the visual system of the reference deck used in this course: cream
ground, deep-green primary, gold accent rule under every title, Cambria for
headings and Calibri for body, footer strip with the project name and slide
number. 13.33 x 7.5 inches.

Datasets named on slide 13 are real and publicly obtainable; the one thing that
must stay rule-derived is the legal label, because no lending dataset anywhere
records which statutory clause governed a refusal.

Usage:  python3 docs/build_review1_ppt.py [output.pptx]
"""
import os
import sys

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

HERE = os.path.dirname(os.path.abspath(__file__))
DIAG = os.path.join(HERE, "diagrams")
DEFAULT_OUT = os.path.join(
    os.path.expanduser("~"), "Documents", "my projects", "ganga",
    "SWE3004_Review1_KisanCert_22MIS0340.pptx")

# ---- palette lifted from the reference deck ----
CREAM = RGBColor(0xF7, 0xF5, 0xEF)
GREEN = RGBColor(0x1F, 0x4D, 0x3A)
DGREEN = RGBColor(0x16, 0x3A, 0x2B)
GOLD = RGBColor(0xD9, 0x8E, 0x04)
RED = RGBColor(0xB2, 0x3A, 0x48)
CREAMT = RGBColor(0xE8, 0xDC, 0xC0)
INK = RGBColor(0x2B, 0x2B, 0x28)
MUTED = RGBColor(0x6B, 0x6B, 0x63)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

HEADF = "Cambria"
BODYF = "Calibri"

PROJECT = "KisanCert  •  Neuro-Symbolic Entitlement-Compliance Auditor"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height

_num = {"n": 0}


# ------------------------------------------------------------------ helpers
def rect(s, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, lw=1.0):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(lw)
    sh.shadow.inherit = False
    return sh


def txt(s, x, y, w, h, text, size=14, color=INK, bold=False, font=BODYF,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, space=3, italic=False):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        r = p.add_run(); r.text = line
        r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic
        r.font.color.rgb = color; r.font.name = font
    return box


def base(s):
    """Cream ground on every slide."""
    rect(s, 0, 0, 13.333, 7.5, CREAM)


def chrome(s):
    """Footer strip and slide number, as in the reference deck."""
    txt(s, 0.50, 7.13, 9.0, 0.30, PROJECT, 10.5, MUTED, font=BODYF)
    txt(s, 12.20, 7.13, 0.70, 0.30, str(_num["n"]), 10.5, GREEN, bold=True,
        align=PP_ALIGN.RIGHT)


def slide(title, sub=None):
    _num["n"] += 1
    s = prs.slides.add_slide(BLANK)
    base(s)
    txt(s, 0.70, 0.45, 11.4, 0.72, title, 30, GREEN, bold=True, font=HEADF)
    rect(s, 0.70, 1.22, 1.10, 0.05, GOLD)          # gold rule
    if sub:
        txt(s, 0.70, 1.34, 11.4, 0.40, sub, 13.5, MUTED)
    chrome(s)
    return s


def pic(s, fname, x, y, w):
    path = os.path.join(DIAG, fname)
    if not os.path.exists(path):
        raise SystemExit("missing diagram: " + path)
    s.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(w))


def bullets(s, x, y, w, items, size=15, gap=0.72, marker=GOLD, mw=0.11):
    """Small square marker + text, matching the reference introduction slide."""
    for i, t in enumerate(items):
        yy = y + i * gap
        rect(s, x, yy + 0.10, mw, mw, marker)
        txt(s, x + 0.30, yy, w - 0.30, gap - 0.06, t, size, INK)


def card(s, x, y, w, h, head, body, accent=GREEN):
    rect(s, x, y, w, h, WHITE, accent, MSO_SHAPE.ROUNDED_RECTANGLE, 1.1)
    rect(s, x, y, w, 0.07, accent)
    txt(s, x + 0.16, y + 0.20, w - 0.32, 0.52, head, 15, accent, bold=True, font=HEADF)
    txt(s, x + 0.16, y + 0.76, w - 0.32, h - 0.90, body, 12.5, INK)


def litrow(s, y, paper, did, gap_text, h=1.20):
    """Three-column literature row: paper | what they did | research gap."""
    for x, w, t, col, bold in [
        (0.70, 3.70, paper, GREEN, True),
        (4.55, 3.05, did, INK, False),
        (7.75, 4.85, gap_text, RED, False),
    ]:
        rect(s, x, y, w, h, WHITE, RGBColor(0xE2, 0xDE, 0xD2), MSO_SHAPE.ROUNDED_RECTANGLE, 0.75)
        txt(s, x + 0.14, y + 0.10, w - 0.28, h - 0.20, t, 11.5, col, bold=bold,
            anchor=MSO_ANCHOR.MIDDLE)


def lithead(s, y=1.62):
    for x, w, t in [(0.70, 3.70, "Paper (Title & Year)"),
                    (4.55, 3.05, "What They Did"),
                    (7.75, 4.85, "Research Gap")]:
        rect(s, x, y, w, 0.48, GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        txt(s, x + 0.14, y + 0.07, w - 0.28, 0.34, t, 12.5, CREAMT, bold=True, font=HEADF)


def focus(s, text, y=6.30):
    rect(s, 0.70, y, 11.90, 0.50, DGREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(s, 0.90, y + 0.10, 11.5, 0.32, text, 12.5, CREAMT, bold=True, font=HEADF)


# ================================================================== 1 title
s = prs.slides.add_slide(BLANK)
base(s)
rect(s, 10.30, -1.80, 5.00, 5.00, RGBColor(0xEC, 0xE8, 0xDC), shape=MSO_SHAPE.OVAL)
rect(s, -1.60, 5.30, 4.00, 4.00, RGBColor(0xEC, 0xE8, 0xDC), shape=MSO_SHAPE.OVAL)
rect(s, 0.90, 0.70, 0.70, 0.70, GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
txt(s, 0.90, 0.86, 0.70, 0.40, "KC", 17, CREAMT, bold=True, font=HEADF, align=PP_ALIGN.CENTER)
txt(s, 1.78, 0.80, 8.0, 0.50, "FINAL YEAR PROJECT  •  REVIEW 1", 13, GOLD, bold=True)
txt(s, 0.90, 2.20, 11.6, 1.05, "KisanCert", 44, GREEN, bold=True, font=HEADF, space=2)
txt(s, 0.90, 3.20, 11.6, 0.85,
    "Auditing Farm-Loan Decisions Against the Law", 30, GREEN, bold=True, font=HEADF)
txt(s, 0.90, 4.25, 10.6, 0.80,
    "A neuro-symbolic auditor that blocks unlawful refusals of entitled farmers "
    "and issues verifiable statutory compliance certificates", 15.5, MUTED)
rect(s, 0.90, 5.42, 3.00, 0.05, GOLD)
txt(s, 0.90, 5.70, 9.0, 1.20,
    "Hariharan S  •  22MIS0340  •  Guide: Dr. Priya V", 16, INK, bold=True)
txt(s, 0.90, 6.15, 9.0, 0.90,
    "SWE3004 – Software Design and Development Project\n"
    "Department of Software and Systems Engineering  •  Fall Semester 2026-2027  •  12.8.2026",
    12.5, MUTED)
_num["n"] = 1

# ================================================================== 2 agenda
s = slide("Agenda")
items = ["Introduction", "Problem Statement", "Existing Approach", "Literature Survey",
         "Research Gap", "Objectives", "Proposed System", "Architecture",
         "Datasets", "Methodology", "Innovation", "Outcomes"]
for i, it in enumerate(items):
    col, row = divmod(i, 6)
    x = 0.70 + col * 6.10
    y = 1.80 + row * 0.84
    rect(s, x, y, 5.70, 0.72, WHITE, RGBColor(0xE2, 0xDE, 0xD2), MSO_SHAPE.ROUNDED_RECTANGLE, 0.75)
    rect(s, x + 0.18, y + 0.17, 0.38, 0.38, GREEN, shape=MSO_SHAPE.OVAL)
    txt(s, x + 0.18, y + 0.23, 0.38, 0.28, str(i + 1), 12, CREAMT, bold=True,
        align=PP_ALIGN.CENTER)
    txt(s, x + 0.72, y + 0.19, 4.80, 0.36, it, 15, INK, bold=True)

# ================================================================== 3 introduction
_num["n"] += 1
s = prs.slides.add_slide(BLANK)
base(s)
rect(s, 0.00, 0.00, 4.35, 7.50, GREEN)
rect(s, 2.60, 6.10, 2.30, 2.30, DGREEN, shape=MSO_SHAPE.OVAL)
rect(s, 1.35, 2.35, 1.60, 1.60, GOLD, shape=MSO_SHAPE.OVAL)
txt(s, 1.35, 2.90, 1.60, 0.60, "₹", 40, DGREEN, bold=True, font=HEADF, align=PP_ALIGN.CENTER)
txt(s, 0.55, 4.35, 3.30, 2.00,
    "Farm credit is a\nlegal entitlement,\nnot a favour", 22, CREAMT, bold=True,
    font=HEADF, space=4)
txt(s, 0.55, 5.75, 3.30, 1.00,
    "Over 7 crore Kisan Credit\nCard accounts in India", 12.5, RGBColor(0xB9, 0xC9, 0xC1))
# right side
txt(s, 5.10, 0.45, 7.6, 0.72, "Introduction", 30, GREEN, bold=True, font=HEADF)
rect(s, 5.10, 1.22, 1.10, 0.05, GOLD)
txt(s, 5.10, 7.13, 7.0, 0.30, PROJECT, 10.5, RGBColor(0x9A, 0x9A, 0x92))
txt(s, 12.20, 7.13, 0.70, 0.30, str(_num["n"]), 10.5, GREEN, bold=True, align=PP_ALIGN.RIGHT)
bullets(s, 5.10, 1.70, 7.55, [
    "The Kisan Credit Card scheme is the main channel for short-term farm credit in India.",
    "RBI rules give the borrower numeric, checkable rights: a ₹2,00,000 collateral-free "
    "ceiling and a 7% subvented rate up to ₹3,00,000.",
    "Eligibility expressly covers tenant farmers, oral lessees and share croppers, so "
    "having no land title is not a lawful ground for refusal.",
    "Lending is now automated. Models trained on history penalise thin credit files, "
    "which is exactly the group the regulation protects.",
], size=14.5, gap=1.05)

# ================================================================== 4 problem
s = slide("Problem Statement")
rect(s, 0.70, 1.60, 11.90, 1.15, GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
txt(s, 1.00, 1.78, 11.3, 0.85,
    "An automated farm-loan refusal cannot presently be shown to comply with the "
    "regulation that governs it.", 17, CREAMT, bold=True, font=HEADF)
cards = [
    ("No legal ground", "An attribution names the variable that moved a score, never the "
     "provision that decides whether the outcome was lawful."),
    ("Descriptive only", "Every explainability method runs after the decision. None can "
     "prevent a refusal resting on a ground the rules disallow."),
    ("Approvals unchecked", "A sanctioned loan may still demand collateral below the "
     "ceiling or charge above the capped rate. Nothing records it."),
    ("No proof to appeal", "The farmer receives no artifact a grievance forum can verify "
     "without the bank's own systems."),
]
for i, (h, b) in enumerate(cards):
    card(s, 0.70 + i * 3.02, 3.05, 2.82, 3.10, h, b, GREEN if i % 2 == 0 else RED)

# ================================================================== 5 existing
s = slide("Existing Approach: Attribution-Based Explainability")
rect(s, 0.70, 1.70, 5.75, 4.60, WHITE, RGBColor(0xE2, 0xDE, 0xD2), MSO_SHAPE.ROUNDED_RECTANGLE, 1.1)
rect(s, 0.70, 1.70, 5.75, 0.07, RED)
txt(s, 1.00, 1.95, 5.2, 0.50, "What banks can produce today", 16, RED, bold=True, font=HEADF)
bullets(s, 1.00, 2.60, 5.2, [
    "SHAP or LIME feature attributions",
    "Output: credit_score −0.29, existing_debt −0.18",
    "Patented by Block (US 11,922,495) and Capital One (US 12,050,975)",
    "Runs only after the decision is issued",
    "Needs the bank's model to reproduce",
], size=13.5, gap=0.72, marker=RED)

rect(s, 6.85, 1.70, 5.75, 4.60, WHITE, RGBColor(0xE2, 0xDE, 0xD2), MSO_SHAPE.ROUNDED_RECTANGLE, 1.1)
rect(s, 6.85, 1.70, 5.75, 0.07, GREEN)
txt(s, 7.15, 1.95, 5.2, 0.50, "What compliance actually requires", 16, GREEN, bold=True, font=HEADF)
bullets(s, 7.15, 2.60, 5.2, [
    "The controlling statutory provision, named",
    "Output: RBI/2024-2025/96, DTI 0.63 > 0.50 limit",
    "Intervention before the decision is issued",
    "Verifiable offline by a farmer or an auditor",
    "A record of breaches that survive an approval",
], size=13.5, gap=0.72, marker=GREEN)
focus(s, "The gap is not predictive accuracy. It is legal accountability.", 6.55)

# ================================================================== 6-8 literature
s = slide("Literature Survey (1/3)", "Agricultural and rural credit scoring")
lithead(s)
litrow(s, 2.20, "Contextual agricultural credit scoring for the KCC scheme\n2026 — Panja & Chowdhury, IIMB Mgmt Review",
       "NLP on application text plus ML to predict KCC default and repayment intention.",
       "Produces a score only. Never asks whether a refusal is lawful, cites no provision, cannot stop a refusal.")
litrow(s, 3.49, "Farmers' credit risk with an explainable hybrid ensemble\n2025 — Chai et al., Pacific-Basin Finance J.",
       "Explainable ensemble for farmer default risk in microfinance with feature importances.",
       "Explains a statistical score, not a legal outcome. No entitlement test, no enforcement.")
litrow(s, 4.78, "ML for digital credit scoring in rural finance\n2021 — Kumar, Sharma & Mahdavi, Risks",
       "Systematic review of rural credit scoring and alternative-data sources for thin files.",
       "A review, not a system. Records the thin-file problem without offering a remedy.")
focus(s, "Focus: prediction accuracy is solved. Legality of the decision is untouched.")

s = slide("Literature Survey (2/3)", "Explainability in credit decisions")
lithead(s)
litrow(s, 2.20, "Explainable AI (XAI): concepts, taxonomies, challenges\n2020 — Barredo Arrieta et al., Information Fusion",
       "The standard XAI survey; argues explanations must be framed for a specific audience.",
       "Stays within statistical explanation. Never connects an explanation to a legal provision.")
litrow(s, 3.49, "Model-agnostic counterfactual explanations in credit scoring\n2022 — Dastile, Celik & Vandierendonck, IEEE Access",
       "Counterfactuals tell an applicant which change would flip the credit outcome.",
       "A counterfactual cannot show a refusal breached a rule, and cannot prevent it.")
litrow(s, 4.78, "Counterfactual explanations and the GDPR\n2017 — Wachter, Mittelstadt & Russell, Harvard JOLT",
       "Connects automated-decision explanation directly to a legal right of the subject.",
       "Proposes counterfactuals as the remedy; still cannot cite the provision breached.")
focus(s, "Focus: explanations are legible to a data scientist, not to a regulator.")

s = slide("Literature Survey (3/3)", "Neuro-symbolic methods and law as executable logic")
lithead(s)
litrow(s, 2.20, "The British Nationality Act as a logic program\n1986 — Sergot et al., Communications of the ACM",
       "Showed a statute can be encoded as executable Prolog and queried for entitlement.",
       "Reasons over facts a person supplies. No model decision to audit, no gate, no signed artifact.")
litrow(s, 3.49, "Towards data- and knowledge-driven AI: neuro-symbolic computing\n2025 — Wang, Yang & Wu, IEEE TPAMI",
       "Authoritative survey establishing neuro-symbolic integration as a mature direction.",
       "General in scope. Does not treat regulatory compliance or verifiable artifacts.")
litrow(s, 4.78, "Logic tensor networks\n2022 — Badreddine et al., Artificial Intelligence",
       "Makes first-order logic differentiable so rules act as constraints during learning.",
       "Constraints are soft and probabilistic; a statutory threshold is exact.")
focus(s, "20 papers reviewed in total; the 9 most relevant are shown across these three slides.")

# ================================================================== 9 gap
s = slide("Research Gap")
three = [
    ("Credit scoring", "Predicts risk accurately.\n\nNever asks whether a\ndecision is lawful.", GREEN),
    ("Explainability", "Makes a decision legible\nin statistical terms.\n\nCannot name the provision.", GREEN),
    ("Law as logic", "Encodes statute as\nexecutable rules.\n\nJudges a person, not a\nmachine's decision.", GOLD),
]
for i, (h, b, c) in enumerate(three):
    card(s, 0.70 + i * 4.07, 1.85, 3.77, 2.45, h, b, c)
rect(s, 0.70, 4.60, 11.90, 1.55, GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
txt(s, 1.00, 4.80, 11.3, 0.40, "The gap this project fills", 16, GOLD, bold=True, font=HEADF)
txt(s, 1.00, 5.22, 11.3, 0.85,
    "No reviewed work takes the ground on which an automated lending decision was made, "
    "tests that ground against the governing provision, prevents the decision when the "
    "ground is impermissible, and issues a verifiable record of the assessment.",
    14.5, CREAMT)

# ================================================================== 10 objectives
s = slide("Objectives")
objs = [
    ("Encode the law", "KCC, Priority Sector Lending and MISS provisions as executable "
     "Prolog predicates, each resolving to a citable RBI circular."),
    ("Test the refusal ground", "Take the ground on which the model refused and test it "
     "against the provision that governs it."),
    ("Block, do not merely explain", "Stop a refusal resting on an impermissible ground "
     "before issue and escalate to mandatory human review."),
    ("Catch breaches in approvals", "Collateral demanded below ₹2,00,000; interest charged "
     "above the 7% concessional rate."),
    ("Issue verifiable proof", "A hash-chained, Ed25519-signed certificate any party can "
     "verify offline without the bank's systems."),
    ("Evaluate honestly", "Score against cases derived independently from the circular "
     "text and report the limits of the approach."),
]
for i, (h, b) in enumerate(objs):
    row, col = divmod(i, 2)          # 2 columns x 3 rows
    card(s, 0.70 + col * 6.10, 1.72 + row * 1.74, 5.70, 1.58, h, b,
         GREEN if col == 0 else GOLD)

# ================================================================== 11 proposed
s = slide("Proposed System", "Six layers. The system audits a lending decision rather than producing one")
layers = [
    ("L1", "Neural risk model", "XGBoost returns a default probability and, via SHAP, the leading ground for refusal.", GREEN),
    ("L2", "Symbolic entitlement engine", "SWI-Prolog derives entitlement, effective rate, controlling provision and every violation.", GREEN),
    ("L3", "Constraint gate", "An impermissible refusal is blocked before issue and escalated to human review.", GOLD),
    ("L4", "Certificate authority", "SHA-256 hash-chained, Ed25519-signed record appended to a ledger.", DGREEN),
    ("L5", "Verification service", "Per-certificate and whole-chain tamper checks, offline.", DGREEN),
    ("L6", "Interface", "FastAPI endpoints and a browser form for a caseworker.", GREEN),
]
for i, (tag, name, desc, col) in enumerate(layers):
    y = 1.72 + i * 0.86
    rect(s, 0.70, y, 11.90, 0.76, WHITE, RGBColor(0xE2, 0xDE, 0xD2), MSO_SHAPE.ROUNDED_RECTANGLE, 0.75)
    rect(s, 0.70, y, 0.90, 0.76, col, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(s, 0.70, y + 0.20, 0.90, 0.40, tag, 15, CREAMT, bold=True, font=HEADF, align=PP_ALIGN.CENTER)
    txt(s, 1.78, y + 0.09, 3.10, 0.32, name, 14.5, col, bold=True, font=HEADF)
    txt(s, 1.78, y + 0.40, 10.5, 0.32, desc, 12.5, INK)

# ================================================================== 12 architecture
s = slide("System Architecture")
pic(s, "fig1_architecture.png", 0.62, 1.75, 12.1)
rect(s, 0.70, 6.30, 11.90, 0.50, DGREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
txt(s, 0.90, 6.40, 11.5, 0.32,
    "The lender's decision enters at the left; a lawful outcome bound to a citable provision leaves at the right.",
    12.5, CREAMT, bold=True, font=HEADF)

# ================================================================== 13 datasets
s = slide("Datasets", "Real, publicly obtainable sources — with an honest note on what no dataset can supply")
ds = [
    ("NSSO 77th Round — Situation Assessment Survey of Agricultural Households (2019)",
     "MoSPI, Schedule 33.1  •  ~58,035 rural households  •  microdata.gov.in",
     "Real Indian farm households: landholding, tenancy status, income, and indebtedness "
     "including loan source, amount and the interest rate actually paid. Used to calibrate "
     "distributions and to test the MISS rate-overcharge rule against real reported rates.",
     GREEN),
    ("UCI Statlog German Credit  (Hofmann, 1994)",
     "1,000 applications × 20 attributes  •  archive.ics.uci.edu",
     "Real credit applications labelled good or bad risk. The standard benchmark used by "
     "Lessmann et al. (2015), which this project cites, so the risk model is trained and "
     "compared on an accepted dataset.", GREEN),
    ("Home Credit Default Risk  (Kaggle)",
     "~307,511 applications  •  kaggle.com/c/home-credit-default-risk",
     "Real lending data that deliberately targets thin-file and underbanked borrowers, the "
     "closest public analogue to the farmers this project protects. Used for scale testing.",
     GREEN),
    ("Open Government Data — Kisan Credit Card credit flow",
     "Year-wise agricultural credit and KCC disbursement  •  data.gov.in",
     "Official aggregates used to calibrate loan-amount and disbursement ranges so the "
     "modelled population matches the real scheme.", GOLD),
]
y = 1.80
for head, meta, body, col in ds:
    rect(s, 0.70, y, 11.90, 1.06, WHITE, RGBColor(0xE2, 0xDE, 0xD2), MSO_SHAPE.ROUNDED_RECTANGLE, 0.75)
    rect(s, 0.70, y, 0.08, 1.06, col)
    txt(s, 0.94, y + 0.07, 11.5, 0.30, head, 13.5, col, bold=True, font=HEADF)
    txt(s, 0.94, y + 0.34, 11.5, 0.24, meta, 11, GOLD, bold=True)
    txt(s, 0.94, y + 0.57, 11.4, 0.44, body, 11, INK)
    y += 1.14
rect(s, 0.70, 6.32, 11.90, 0.52, DGREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
txt(s, 0.90, 6.42, 11.5, 0.34,
    "No lending dataset in the world records which statutory clause governed a refusal. "
    "That single label is rule-derived — a limitation of the domain, not of the design.",
    12, CREAMT, bold=True, font=HEADF)

# ================================================================== 14 methodology
s = slide("Methodology")
steps = [
    ("1", "Data preparation", "Join real applicant features from the datasets above; derive the "
     "lawful-outcome label from the encoded rules."),
    ("2", "Risk modelling", "Train a gradient-boosted classifier; take its top SHAP contribution "
     "as the lender's stated ground for refusal."),
    ("3", "Rule encoding", "Write KCC, PSL and MISS provisions as Prolog predicates with an "
     "instrument registry mapping each clause to a real circular."),
    ("4", "Binding and gating", "Identify the controlling provision and all violations; block an "
     "impermissible refusal and substitute the lawful outcome."),
    ("5", "Certification", "Append to a ledger, hash with the previous record, sign with an "
     "Ed25519 key."),
    ("6", "Evaluation", "Twelve cases hand-written from the circular text, independent of the "
     "generator, plus a corpus consistency check and tamper testing."),
]
for i, (n, h, b) in enumerate(steps):
    y = 1.72 + i * 0.87
    rect(s, 0.70, y, 11.90, 0.78, WHITE, RGBColor(0xE2, 0xDE, 0xD2), MSO_SHAPE.ROUNDED_RECTANGLE, 0.75)
    rect(s, 0.92, y + 0.18, 0.42, 0.42, GOLD, shape=MSO_SHAPE.OVAL)
    txt(s, 0.92, y + 0.25, 0.42, 0.30, n, 13, WHITE, bold=True, align=PP_ALIGN.CENTER)
    txt(s, 1.52, y + 0.10, 2.90, 0.32, h, 14, GREEN, bold=True, font=HEADF)
    txt(s, 4.40, y + 0.13, 8.0, 0.55, b, 12.5, INK)

# ================================================================== 15 innovation
s = slide("Innovation Over Prior Work")
pic(s, "fig2_gate.png", 3.30, 1.62, 6.75)
rect(s, 0.70, 6.28, 11.90, 0.55, DGREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
txt(s, 0.90, 6.38, 11.5, 0.36,
    "An attribution method would explain the right-hand refusal fluently and let it stand. "
    "The gate acts before issue, so an unlawful refusal never reaches the farmer.",
    12.5, CREAMT, bold=True, font=HEADF)

# ================================================================== 16 outcomes
s = slide("Expected Outcomes", "What the project will deliver, and how success will be judged")

txt(s, 0.70, 1.72, 5.70, 0.40, "Deliverables", 17, GREEN, bold=True, font=HEADF)
dels = [
    ("Encoded rule base", "KCC, PSL and MISS provisions as executable predicates, each "
     "resolving to a citable RBI circular."),
    ("Working prototype", "Risk model, entitlement engine, constraint gate, certificate "
     "ledger, verifier and browser interface."),
    ("Verifiable certificates", "Hash-chained and digitally signed records that any party "
     "can check offline."),
    ("Evaluation framework", "Legal cases written independently from the circular text, "
     "plus corpus and tamper testing."),
]
y = 2.20
for h, b in dels:
    rect(s, 0.70, y, 5.70, 0.98, WHITE, RGBColor(0xE2, 0xDE, 0xD2), MSO_SHAPE.ROUNDED_RECTANGLE, 0.75)
    rect(s, 0.70, y, 0.07, 0.98, GREEN)
    txt(s, 0.94, y + 0.09, 5.30, 0.28, h, 13.5, GREEN, bold=True, font=HEADF)
    txt(s, 0.94, y + 0.37, 5.30, 0.55, b, 11.5, INK)
    y += 1.06

txt(s, 6.85, 1.72, 5.75, 0.40, "How success will be measured", 17, GOLD, bold=True, font=HEADF)
crit = [
    ("Rule fidelity", "Every hand-written legal case, derived from the circulars, must be "
     "answered with the correct controlling provision."),
    ("Gate effectiveness", "Every refusal identified as unlawful must be blocked before it "
     "is issued, with none allowed through."),
    ("No over-protection", "Refusals resting on genuine prudential grounds, such as a prior "
     "default, must still stand."),
    ("Tamper detection", "Any alteration to a stored certificate must be detected on "
     "verification, without exception."),
]
y = 2.20
for h, b in crit:
    rect(s, 6.85, y, 5.75, 0.98, WHITE, RGBColor(0xE2, 0xDE, 0xD2), MSO_SHAPE.ROUNDED_RECTANGLE, 0.75)
    rect(s, 6.85, y, 0.07, 0.98, GOLD)
    txt(s, 7.09, y + 0.09, 5.35, 0.28, h, 13.5, GOLD, bold=True, font=HEADF)
    txt(s, 7.09, y + 0.37, 5.35, 0.55, b, 11.5, INK)
    y += 1.06

focus(s, "Next: build the rule base and the gate, then evaluate against the independent "
         "legal cases and report the limits honestly at Review-2.", 6.55)

# ================================================================== 17 thanks
s = prs.slides.add_slide(BLANK)
_num["n"] += 1
base(s)
rect(s, 9.90, -2.10, 5.60, 5.60, RGBColor(0xEC, 0xE8, 0xDC), shape=MSO_SHAPE.OVAL)
rect(s, -1.80, 4.90, 4.60, 4.60, RGBColor(0xEC, 0xE8, 0xDC), shape=MSO_SHAPE.OVAL)
txt(s, 0.90, 2.55, 11.5, 1.10, "Thank You", 44, GREEN, bold=True, font=HEADF)
rect(s, 0.90, 3.75, 3.00, 0.05, GOLD)
txt(s, 0.90, 4.05, 11.0, 0.60,
    "Questions and suggestions welcome", 17, MUTED)
txt(s, 0.90, 4.85, 11.0, 0.90,
    "Hariharan S  •  22MIS0340  •  Guide: Dr. Priya V", 15, INK, bold=True)
chrome(s)

out = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT
prs.save(out)
print("SAVED:", out)
print("slides:", len(prs.slides._sldIdLst))
