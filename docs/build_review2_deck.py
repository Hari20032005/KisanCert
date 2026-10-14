# -*- coding: utf-8 -*-
"""Review-2 deck. Twenty slides, 16:9, built to be read from the back row."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the repository root
# Set KISANCERT_BW=1 to build the version for a black-and-white print:
# the figures come from docs/figures_bw, where fills have been remapped
# onto separated greys rather than merely desaturated.
BW = os.environ.get("KISANCERT_BW") == "1"
OUT = os.path.join(PROJ, "docs",
    "SWE3004_Review2_KisanCert_22MIS0340"
    + ("_print.pptx" if os.environ.get("KISANCERT_BW") == "1" else ".pptx"))
if BW:
    DIAG = SHOT = os.path.join(PROJ, "docs", "figures_bw")
else:
    DIAG = os.path.join(PROJ, "docs", "diagrams")
    SHOT = os.path.join(PROJ, "docs", "review2_figures")

# --- palette: deep green and earth, nothing decorative ---------------------
INK      = RGBColor(0x1A, 0x1A, 0x1A)
MUTED    = RGBColor(0x5A, 0x6B, 0x61)
GREEN    = RGBColor(0x1B, 0x43, 0x32)
GREEN_MD = RGBColor(0x2D, 0x6A, 0x4F)
EARTH    = RGBColor(0x8B, 0x5E, 0x34)
AMBER    = RGBColor(0xB4, 0x7E, 0x1E)
RED      = RGBColor(0x9B, 0x2C, 0x2C)
PAPER    = RGBColor(0xFA, 0xFA, 0xF7)
RULE     = RGBColor(0xD8, 0xDE, 0xD9)
WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
BAND     = RGBColor(0xF2, 0xF5, 0xF2)

HEAD = "Georgia"
BODY = "Calibri"
MONO = "Consolas"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
W, H = 13.333, 7.5
BLANK = prs.slide_layouts[6]
N = [0]

def _tf(shape):
    tf = shape.text_frame
    tf.word_wrap = True
    return tf

def box(sl, x, y, w, h):
    return sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))

def para(tf, text, *, size=18, bold=False, color=INK, font=BODY, space_after=6,
         align=PP_ALIGN.LEFT, space_before=0, first=False, line=1.0):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    p.space_before = Pt(space_before)
    p.line_spacing = line
    r = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = bold
    r.font.color.rgb = color; r.font.name = font
    return p

def rich(tf, parts, *, size=18, space_after=6, first=False, align=PP_ALIGN.LEFT,
         line=1.0):
    """parts: (text, bold, color, font) with the last two optional."""
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after); p.line_spacing = line
    for t in parts:
        txt = t[0]; bold = t[1]
        col = t[2] if len(t) > 2 else INK
        fnt = t[3] if len(t) > 3 else BODY
        r = p.add_run(); r.text = txt
        r.font.size = Pt(size); r.font.bold = bold
        r.font.color.rgb = col; r.font.name = fnt
    return p

def rect(sl, x, y, w, h, fill, line=None):
    s = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
                            Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line; s.line.width = Pt(0.75)
    s.shadow.inherit = False
    return s

def slide(title, kicker=None, *, notes=""):
    """A content slide: title, hairline rule, running foot."""
    sl = prs.slides.add_slide(BLANK)
    rect(sl, 0, 0, W, H, PAPER)
    tb = box(sl, 0.62, 0.42, W - 1.24, 0.95)
    tf = _tf(tb)
    para(tf, title, size=30, bold=True, color=GREEN, font=HEAD, first=True,
         space_after=0)
    y = 1.38
    if kicker:
        kb = box(sl, 0.62, 1.30, W - 1.24, 0.42)
        para(_tf(kb), kicker, size=15, color=MUTED, first=True, space_after=0)
        y = 1.80
    rect(sl, 0.62, y - 0.10, W - 1.24, 0.022, GREEN_MD)
    N[0] += 1
    fb = box(sl, 0.62, H - 0.56, W - 1.24, 0.34)
    rich(_tf(fb), [("KisanCert  ·  22MIS0340  ·  SWE3004 Review 2", False, MUTED)],
         size=10.5, first=True)
    nb = box(sl, W - 1.35, H - 0.56, 0.75, 0.34)
    para(_tf(nb), str(N[0]), size=11, color=MUTED, align=PP_ALIGN.RIGHT,
         first=True)
    if notes:
        sl.notes_slide.notes_text_frame.text = notes
    return sl, y + 0.16

def bullets(sl, y, items, *, x=0.72, w=None, size=18, gap=0.055, line=1.06):
    w = w or (W - 1.44)
    tb = box(sl, x, y, w, H - y - 0.9)
    tf = _tf(tb)
    for i, it in enumerate(items):
        parts = it if isinstance(it, list) else [(it, False)]
        p = rich(tf, [("•   ", False, GREEN_MD)] + parts, size=size,
                 space_after=Pt(10).pt, first=(i == 0), line=line)
        p.space_after = Pt(gap * 72)
    return tb

def stat(sl, x, y, value, label, *, w=2.5, color=GREEN, vsize=40, lsize=12.5):
    b = box(sl, x, y, w, 1.5)
    tf = _tf(b)
    para(tf, value, size=vsize, bold=True, color=color, font=HEAD, first=True,
         space_after=2, align=PP_ALIGN.CENTER)
    para(tf, label, size=lsize, color=MUTED, align=PP_ALIGN.CENTER,
         space_after=0, line=1.05)
    return b

def table(sl, x, y, w, rows, widths, *, header=True, size=13, hsize=12.5,
          rowh=0.42, headh=0.40):
    nr, nc = len(rows), len(rows[0])
    shp = sl.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w),
                              Inches(headh + rowh * (nr - 1)))
    t = shp.table
    t.first_row = header
    for ci, cw in enumerate(widths):
        t.columns[ci].width = Inches(cw)
    t.rows[0].height = Inches(headh)
    for ri in range(1, nr):
        t.rows[ri].height = Inches(rowh)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            c = t.cell(ri, ci)
            c.margin_left = Inches(0.1); c.margin_right = Inches(0.07)
            c.margin_top = Inches(0.03); c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            c.fill.fore_color.rgb = (GREEN if (header and ri == 0)
                                     else (WHITE if ri % 2 else BAND))
            tf = c.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]; p.space_after = Pt(0)
            r = p.add_run(); r.text = str(val)
            r.font.size = Pt(hsize if (header and ri == 0) else size)
            r.font.bold = (header and ri == 0)
            r.font.name = BODY
            r.font.color.rgb = WHITE if (header and ri == 0) else INK
    return t

def picture(sl, path, *, y, max_w, max_h, x=None):
    from PIL import Image
    iw, ih = Image.open(path).size
    ar = iw / ih
    w = max_w; h = w / ar
    if h > max_h:
        h = max_h; w = h * ar
    x = x if x is not None else (W - w) / 2
    sl.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    return w, h

def callout(sl, x, y, w, text, *, tone=GREEN_MD, size=16, h=None):
    lines = max(1, len(text) // 95 + 1)
    h = h or (0.42 + 0.30 * lines)
    rect(sl, x, y, w, h, BAND)
    rect(sl, x, y, 0.055, h, tone)
    tb = box(sl, x + 0.26, y + 0.12, w - 0.46, h - 0.2)
    para(_tf(tb), text, size=size, color=INK, first=True, space_after=0,
         line=1.12)
# ========================= 1 · TITLE =======================================
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, W, H, GREEN)
rect(sl, 0, 0, 0.22, H, EARTH)
tb = box(sl, 1.15, 1.75, 11.0, 2.9)
tf = _tf(tb)
para(tf, "KisanCert", size=54, bold=True, color=WHITE, font=HEAD, first=True,
     space_after=6)
para(tf, "A Neuro-Symbolic Entitlement-Compliance Auditor",
     size=26, color=RGBColor(0xD8, 0xE8, 0xDC), font=HEAD, space_after=2)
para(tf, "for Indian Agricultural Credit",
     size=26, color=RGBColor(0xD8, 0xE8, 0xDC), font=HEAD, space_after=16)
rect(sl, 1.18, 4.62, 3.0, 0.03, EARTH)
tb2 = box(sl, 1.15, 4.85, 11.0, 1.6)
tf2 = _tf(tb2)
rich(tf2, [("Hariharan S", True, WHITE), ("   ·   22MIS0340", False,
            RGBColor(0xB9, 0xCF, 0xC2))], size=19, first=True, space_after=6)
para(tf2, "Guide: Dr. Priya V, Assistant Professor Senior Grade", size=15,
     color=RGBColor(0xB9, 0xCF, 0xC2), space_after=4)
para(tf2, "SWE3004 Software Design and Development Project  ·  Review 2  ·  "
          "Department of Software and Systems Engineering, SCORE, VIT",
     size=13, color=RGBColor(0x9D, 0xB8, 0xA9), space_after=0)
sl.notes_slide.notes_text_frame.text = (
 "Open by naming the one-sentence claim: this system checks whether an "
 "individual farm-loan refusal obeyed the RBI rule that was in force on the "
 "day it was taken, and issues a certificate anybody can verify. Do not open "
 "with architecture.")

# ========================= 2 · THE PROBLEM =================================
sl, y = slide("The protection exists. The verification does not.",
    "Where farm credit actually comes from — NSS 77th round, 58,035 rural "
    "households surveyed by the Government of India",
    notes="Lead with the data, not the software. Point at the first row and "
          "the second-to-last. A landless cultivator gets 28% of credit from "
          "banks and 56% from moneylenders; a farmer with 4-10 hectares gets "
          "80.5% from banks. That is a 52-point gap and it runs in exactly "
          "the opposite direction to RBI's own 10% small-and-marginal target.")
table(sl, 0.72, y + 0.05, 7.6, [
  ["Size class (ha)", "% indebted", "Institutional", "Moneylender"],
  ["< 0.01  (landless cultivator)", "38.5%", "28.0%", "56.0%"],
  ["0.01 – 0.40", "40.8%", "62.5%", "21.1%"],
  ["1.01 – 2.00", "57.4%", "70.8%", "20.3%"],
  ["4.01 – 10.00", "79.3%", "80.5%", "14.4%"],
  ["All sizes", "50.2%", "69.6%", "20.5%"],
], [3.1, 1.4, 1.6, 1.5], size=14, rowh=0.44)
stat(sl, 8.70, y + 0.30, "52", "percentage-point gap in\ninstitutional access,\nsmallest to largest", w=2.0, vsize=56)
stat(sl, 10.85, y + 0.30, "10%", "the RBI priority-sector\ntarget the gap runs\nagainst", w=2.0, vsize=48, color=EARTH)
callout(sl, 0.72, y + 3.55, W - 1.44,
  "The gap is not in the rule. It is that nobody checks whether an individual "
  "refusal obeyed the rule.", size=17)

# ========================= 3 · THE RULE ALREADY COVERS THEM ================
sl, y = slide("The rule already covers the people being refused",
    "Master Circular — Kisan Credit Card Scheme, RBI/2018-19/10, paragraph 4",
    notes="This is the slide that makes the project necessary. The law is not "
          "silent or ambiguous. It names tenant farmers, oral lessees and "
          "share croppers explicitly. So a refusal of a tenant farmer for "
          "'no land title' is not a hard legal question; it is an unchecked one.")
callout(sl, 0.72, y + 0.05, W - 1.44,
  "“The scheme covers tenant farmers, oral lessees and share croppers.”  "
  "— KCC Master Circular, para 4", size=19, tone=GREEN)
bullets(sl, y + 1.05, [
 [("Eligibility does not depend on land title. ", True),
  ("Landholding is not a condition of the scheme.", False)],
 [("Collateral is barred below a ceiling. ", True),
  ("₹2,00,000 since 1 January 2025; ₹1,60,000 before it.", False)],
 [("A concessional rate is payable. ", True),
  ("7% under the Modified Interest Subvention Scheme, 4% on prompt repayment.", False)],
 [("Banks must lend a defined share to small and marginal farmers. ", True),
  ("Priority Sector Lending Directions, para 9.4.", False)],
], size=18, gap=0.085)
callout(sl, 0.72, y + 3.55, W - 1.44,
  "Supervision operates on aggregates — a shortfall against a target, a "
  "penalty on a bank. An aggregate never tells one farmer whether the reason "
  "he was given was lawful.", size=16, tone=EARTH)

# ========================= 4 · WHY NOT ML ==================================
sl, y = slide("Why this is not a machine-learning problem",
    notes="Expect this question, so answer it before it is asked. Two "
          "reasons, and the second is the one most people miss.")
table(sl, 0.72, y + 0.10, W - 1.44, [
  ["", "A statistical model", "What compliance actually needs"],
  ["Nature of the answer",
   "A probability. 95% accurate means wrong 1 time in 20, with no way to say "
   "which.",
   "Determined. Given correct facts and a correct reading, the provision "
   "settles it."],
  ["Change over time",
   "Learns from historical decisions; has no representation of a date on "
   "which a rule changed.",
   "The collateral ceiling was ₹1,60,000 until 1 Jan 2025 and ₹2,00,000 "
   "after. Same conduct, opposite answers."],
  ["What it can show",
   "Feature importances. Not citable, not checkable without the model.",
   "A clause identifier and a circular number an ombudsman can look up."],
], [2.3, 4.6, 5.0], size=13.5, rowh=1.05)
callout(sl, 0.72, y + 3.95, W - 1.44,
  "So the statistical layer is deliberately ordinary — it stands in for the "
  "risk engine a lender already runs. The contribution is the symbolic layer.",
  size=16)

# ========================= 5 · OBJECTIVES ==================================
sl, y = slide("Objectives, each with a criterion that can fail",
    notes="Seven objectives. The point of the right-hand column is that none "
          "of these is self-assessed; each has a number attached to it that "
          "the evaluation either produces or does not.")
table(sl, 0.72, y + 0.02, W - 1.44, [
  ["", "Objective", "Success criterion", "Result"],
  ["O1", "Encode the governing RBI instruments as an executable rule base",
   "≥10 instruments; every provision checked against the circular",
   "14 instruments; 23 of 25 verbatim"],
  ["O2", "Judge a decision against the law in force on its own date",
   "Correct provision at every registry boundary", "53 / 53 and 13 / 13"],
  ["O3", "Bind every assessment to a citable provision, not a score",
   "Clause binding accuracy on the deployment path", "100%  (n = 1000)"],
  ["O4", "Stop an unlawful refusal; never create one",
   "Gate effectiveness and approval preservation", "56/56 and 665/665"],
  ["O5", "Certificate a holder of the public key can verify offline, without "
         "the lender's model or data",
   "No false negatives for edits by a party without the key", "100%  (100/100)"],
  ["O6", "Build the population from real government statistics",
   "Corpus marginals reproduce published figures", "within 0.94 points"],
  ["O7", "Reproduce an assessment after the law has moved on",
   "Payload byte-identical on re-run", "5 / 5 byte-identical"],
], [0.55, 4.3, 4.35, 2.7], size=12.5, rowh=0.62)
# ========================= 6 · LITERATURE ==================================
sl, y = slide("Literature: four strands, sixteen works",
    notes="Do not read the names. Say what each strand gives you and what it "
          "stops short of. The whole point is the fourth column.")
table(sl, 0.72, y + 0.05, W - 1.44, [
  ["Strand", "Representative work", "What it establishes", "Where it stops"],
  ["Law as executable logic",
   "Sergot et al. 1986; Bench-Capon 2012; Palmirani & Vitali 2011",
   "Statute can be run as a program; isomorphism with the source is the "
   "discipline",
   "Models change over time, but stops short of binding a live lending "
   "decision to the version in force"],
  ["Compliance reasoning",
   "Governatori & Rotolo 2010; Hashmi et al. 2018",
   "Defeasible logic separates binding from overridable obligations",
   "Names version-sensitivity as an open problem rather than closing it"],
  ["Neuro-symbolic integration",
   "Besold et al. 2017; Garcez & Lamb 2023",
   "Taxonomies for coupling a learned component to a symbolic one",
   "None of the legal systems reviewed restricts its intervention to "
   "applicant-favourable moves"],
  ["Explanation and accountability",
   "LIME 2016; SHAP 2017; Rudin 2019; Wachter et al. 2018",
   "Attribution methods, and the argument for interpretable models in "
   "high-stakes settings",
   "An attribution is not a provision and cannot be checked without the model"],
], [2.35, 2.95, 3.5, 3.05], size=12, rowh=1.02)

# ========================= 7 · THE GAP =====================================
sl, y = slide("The gap in the sixteen works reviewed",
    notes="This is the slide to slow down on. Three properties, each present "
          "somewhere in the literature, none present together in the sixteen "
          "works I reviewed. Say 'to the best of my search': found none is "
          "not proof of none. That conjunction is the contribution.")
cols = [
 ("Bound to a provision", "as it stood on the decision date",
  "Legal informatics has modelled how norms change over time, but stops short "
  "of binding one lending decision to the version in force and certifying it."),
 ("A one-way gate", "no code path turns an approval into a refusal",
  "Among the legal neuro-symbolic systems reviewed, none restricts its "
  "intervention to applicant-favourable moves. Its only cost: review latency."),
 ("Verifiable by a third party", "without the lender's model or data",
  "Post-hoc explanation requires the model, which the farmer and the "
  "ombudsman do not have."),
]
for i, (h, sub, body) in enumerate(cols):
    x = 0.72 + i * 4.08
    rect(sl, x, y + 0.05, 3.85, 2.95, WHITE, line=RULE)
    rect(sl, x, y + 0.05, 3.85, 0.055, GREEN_MD)
    tb = box(sl, x + 0.26, y + 0.28, 3.35, 2.6)
    tf = _tf(tb)
    para(tf, h, size=19, bold=True, color=GREEN, font=HEAD, first=True,
         space_after=3)
    para(tf, sub, size=13, color=EARTH, space_after=11)
    para(tf, body, size=14, color=MUTED, space_after=0, line=1.12)
callout(sl, 0.72, y + 3.30, W - 1.44,
  "Each has prior art. Among the sixteen works reviewed, none combines all "
  "three for one credit decision, and I found none elsewhere. That "
  "conjunction is what this project builds.", size=17, tone=EARTH)

# ========================= 8 · ARCHITECTURE ================================
sl, y = slide("System architecture",
  "Six layers. The statistical and symbolic components meet exactly once, at "
  "the gate, and that meeting is one-directional.",
  notes="Walk left to right in one breath. Application and the lender's "
        "decision in; a lawful outcome, a controlling provision and a signed "
        "certificate out. Stress that L5 verification is separable: it needs "
        "the certificate and a 32-byte key, nothing else.")
picture(sl, os.path.join(DIAG, "fig1_architecture.png"),
        y=y + 0.05, max_w=11.4, max_h=4.55)

# ========================= 9 · THE DATED REGISTRY ==========================
sl, y = slide("Every instrument carries its own validity window",
  "A rule never names a circular. It names a clause family, and the registry "
  "resolves which circular governed on the day.",
  notes="This is the most technically distinctive part of the project. Adding "
        "a later circular is a registry entry, not a code change — and "
        "because the registry is dynamic it can be extended at run time "
        "without changing the payload hash of any certificate already issued.")
tb = box(sl, 0.72, y + 0.02, 7.3, 3.3)
rect(sl, 0.72, y + 0.02, 7.3, 2.62, RGBColor(0xF4, 0xF6, 0xF4), line=RULE)
tf = _tf(box(sl, 0.95, y + 0.18, 6.9, 2.4))
for i, ln in enumerate([
  "instrument('COLL-19',",
  "   'Collateral free agricultural loans, RBI/2018-19/118',",
  "   '2019-02-07', '2019-02-07', '2025-01-01', binding, verified).",
  "",
  "instrument('COLL-24',",
  "   'Collateral free agricultural loans, RBI/2024-2025/96',",
  "   '2024-12-06', '2025-01-01', open, binding, verified).",
  "",
  "collateral_free_ceiling(D, 200000) :- in_force('COLL-24', D), !.",
  "collateral_free_ceiling(D, 160000) :- in_force('COLL-19', D), !.",
]):
    para(tf, ln if ln else " ", size=12.5, font=MONO, color=INK,
         first=(i == 0), space_after=1.5)
stat(sl, 8.55, y + 0.10, "14", "dated instruments\nin the registry", w=2.1, vsize=46)
stat(sl, 10.75, y + 0.10, "7 / 7", "rule families with a\nsupersession chain", w=2.1, vsize=40)
stat(sl, 8.55, y + 1.70, "66", "temporal assertions\nunder test", w=2.1, vsize=46, color=EARTH)
stat(sl, 10.75, y + 1.70, "2010–2027", "span of law\ncurrently encoded", w=2.1, vsize=26, color=EARTH)
callout(sl, 0.72, y + 3.32, W - 1.44,
  "A decision is judged against the law of the day it was taken — not "
  "today's law.", size=17)

# ========================= 10 · THE GATE ===================================
sl, y = slide("The one-directional gate",
  "It can stop a refusal. It has no path by which an approval becomes a refusal.",
  notes="Say plainly why this matters: a compliance auditor that can turn an "
        "approval into a refusal is unsafe at any accuracy. This is a design "
        "invariant of the control flow, not a threshold or a statistical "
        "property. The corpus count is a regression check on it, and a "
        "property test searches random inputs for a counter-example.")
picture(sl, os.path.join(DIAG, "fig2_gate.png"), y=y + 0.02, max_w=8.3,
        max_h=3.65, x=0.72)
stat(sl, 9.35, y + 0.35, "56 / 56", "unlawful refusals\nstopped", w=3.3, vsize=38)
stat(sl, 9.35, y + 1.95, "665 / 665", "approvals never turned\ninto refusals", w=3.3, vsize=38)
callout(sl, 0.72, y + 3.85, W - 1.44,
  "A design invariant, checked over the corpus and by a property test over "
  "random inputs. It makes a compliance auditor safe to place in front of a "
  "lending decision; its only cost to an applicant is review latency.",
  size=16)
# ========================= 11 · SAME FACTS, TWO DATES ======================
sl, y = slide("The same facts, judged on two dates",
  "Nothing about the application changes. Only the day it is judged on.",
  notes="Demo beat. Load the preset 'Same facts, judged in 2024' and compare "
        "against 2026-09-01. A ₹1,80,000 loan with security taken is "
        "lawful in June 2024 and a breach in September 2026, because the "
        "ceiling moved. Do not use the ₹1,20,000 flagship case here: it "
        "sits under the ceiling on both dates and shows the same breach twice.")
picture(sl, os.path.join(DIAG, "fig6_temporal.png"), y=y + 0.02, max_w=11.0,
        max_h=3.25)
table(sl, 2.35, y + 3.42, 8.6, [
  ["₹1,80,000 with security taken", "Ceiling in force", "Outcome"],
  ["Judged on 2024-06-01", "₹1,60,000  (COLL-19)", "Lawful — no breach"],
  ["Judged on 2026-09-01", "₹2,00,000  (COLL-24)", "Breach — COLL-24/collateral-demand"],
], [3.5, 2.5, 2.6], size=13.5, rowh=0.42, headh=0.38)

# ========================= 12 · THE CERTIFICATE ============================
sl, y = slide("A signed certificate a third party can check",
  "SHA-256 hash chain, Ed25519 signature, tamper-evident ledger",
  notes="Each record's fingerprint includes the previous record's, so "
        "altering anything breaks the chain from that point on. The key "
        "point for a farmer: verification needs the certificate and the "
        "issuer's 32-byte public key. It does not need the bank's model, "
        "data or cooperation, and a Python caller can run it offline. Be "
        "exact about the limits: the verifier never takes its key from the "
        "certificate; truncating the ledger or re-issuing a record by the "
        "key holder needs third-party copies or an anchored head; and this "
        "is not Certificate Transparency, which has Merkle proofs, monitors "
        "and witnesses.")
picture(sl, os.path.join(DIAG, "fig3_certificate.png"), y=y + 0.02,
        max_w=8.0, max_h=3.55, x=0.72)
items = [
 [("Three-state verification. ", True), ("intact, altered, or unattributable "
  "(unverified). A key printed on the certificate is never trusted.", False)],
 [("Dated key registry. ", True), ("rotation and revocation; the key id sits "
  "inside the signed payload, so a record cannot be re-attributed.", False)],
 [("Reproducible. ", True), ("re-running after the registry gains later law "
  "produces a byte-identical payload.", False)],
]
tb = box(sl, 9.05, y + 0.20, 3.6, 3.4)
tf = _tf(tb)
for i, it in enumerate(items):
    p = rich(tf, [("•  ", False, GREEN_MD)] + it, size=14, first=(i == 0),
             line=1.1)
    p.space_after = Pt(14)
stat(sl, 9.05, y + 3.20, "100 / 100", "edits caught (no key held)", w=3.6, vsize=34)

# ========================= 13 · TWO READERS ================================
sl, y = slide("Two readers, two interfaces",
  "A grievance-desk caseworker and the farmer need different things from the "
  "same assessment.",
  notes="The console is dense on purpose: clause identifiers, the registry, "
        "the ledger. The farmer's page is the other reader — plain "
        "language, his own language, on a phone, with a QR code an officer "
        "can scan. Point out that the citation stays in English: a "
        "translated circular number is useless to the officer who has to "
        "look it up.")
picture(sl, os.path.join(SHOT, "shot1_console.png"), y=y + 0.05, max_w=6.55,
        max_h=3.5, x=0.72)
picture(sl, os.path.join(SHOT, "shot2_farmer_tamil_3col.png"), y=y + 0.05,
        max_w=5.5, max_h=3.5, x=7.55)
tb = box(sl, 0.72, y + 3.62, 6.3, 0.5)
para(_tf(tb), "Caseworker console — clause, registry, ledger, audit log",
     size=13, color=MUTED, first=True, align=PP_ALIGN.CENTER)
tb = box(sl, 7.55, y + 3.62, 5.5, 0.5)
para(_tf(tb), "Farmer's certificate in Tamil — five languages, QR "
     "verification, citation left in English", size=13, color=MUTED,
     first=True, align=PP_ALIGN.CENTER)

# ========================= 14 · METHODOLOGY ================================
sl, y = slide("Rules read off the circular, not from memory",
  notes="This is the methodological commitment, and it is what found defects "
        "18 and 19. Every encoded provision was compared word by word with "
        "the sentence in the downloaded circular. Two did not match, and "
        "both were real bugs in my code, not in the circular.")
bullets(sl, y + 0.02, [
 [("Download the instrument from rbi.org.in, convert to text, locate the "
   "governing sentence, quote it.", False)],
 [("Compare the encoded predicate with that sentence, word by word.", False)],
 [("Record the comparison in ", False), ("docs/RULE_PROVENANCE.md", False, EARTH, MONO),
  (" so a reader can repeat it.", False)],
], size=17, gap=0.06)
stat(sl, 0.85, y + 1.50, "25", "encoded items\nchecked", w=2.2, vsize=44)
stat(sl, 3.15, y + 1.50, "23", "matched the published\ntext exactly", w=2.2, vsize=44)
stat(sl, 5.45, y + 1.50, "2", "did not — and both\nwere real defects", w=2.2,
     vsize=44, color=RED)
rect(sl, 8.05, y + 1.34, 4.55, 2.72, WHITE, line=RULE)
tf = _tf(box(sl, 8.28, y + 1.48, 4.1, 2.5))
para(tf, "Defect 18", size=16, bold=True, color=RED, font=HEAD, first=True,
     space_after=4)
para(tf, "PSL para 9.4(iii) had lost its published qualifier, so a share "
     "cropper farming 20 hectares was being classified as small or marginal.",
     size=13.5, color=INK, space_after=10, line=1.1)
para(tf, "Defect 19", size=16, bold=True, color=RED, font=HEAD, space_after=4)
para(tf, "The subvention allied-activity ceiling had been narrowed to two "
     "named activities where the circular leaves the list open.",
     size=13.5, color=INK, space_after=0, line=1.1)

# ========================= 15 · THE DATASETS ===============================
sl, y = slide("The population is real; the decision layer is modelled",
  "and the project says so rather than letting a reader assume otherwise",
  notes="Expect 'is the dataset real or synthetic'. The answer has two "
        "halves and you should give both. Every characteristic of the farmer "
        "traces to a named table in a named government report. The bank's "
        "decision is modelled because no such data is public anywhere — "
        "and its one free parameter is fitted to a real measured quantity, "
        "not chosen by hand.")
table(sl, 0.72, y + 0.05, W - 1.44, [
  ["Source", "What it supplies", "Scale", "Role"],
  ["NSS 77th round, Report 587",
   "State weights, size class, indebtedness, institutional access, income, "
   "farmer category", "58,035 households", "Population marginals"],
  ["Agriculture Census 2015-16",
   "Independent denominator for the small-and-marginal share",
   "146.45m holdings", "External cross-check"],
  ["UCI German Credit",
   "Real repayment outcomes for the risk model benchmark", "1,000 files",
   "Out-of-domain benchmark"],
], [3.0, 4.6, 2.2, 2.1], size=13, rowh=0.80)
stat(sl, 0.85, y + 3.05, "0.94 pts", "largest deviation from\nmeasured access", w=2.6, vsize=32)
stat(sl, 3.70, y + 3.05, "87.95 / 86.07", "corpus vs AgCensus\nsmall & marginal share", w=3.1, vsize=26)
stat(sl, 7.05, y + 3.05, "0.82 | 0.78", "German Credit AUC: one\nsplit | mean of 100", w=2.6, vsize=24)
stat(sl, 9.90, y + 3.05, "0.65", "AUC in-domain, against\na modelled label", w=2.6,
     vsize=32, color=MUTED)
# ========================= 16 · EVALUATION =================================
sl, y = slide("Six evaluation tracks, weighted by what can actually fail",
  notes="Read these in order of weight, and say so. The 100% figures in track "
        "B are two implementations of one reading agreeing — a "
        "consistency check, not validation. It did catch a real defect. But "
        "the 22 golden cases, written by hand from circular text, are where "
        "the engine can genuinely be shown wrong.")
table(sl, 0.72, y + 0.02, W - 1.44, [
  ["", "Track", "What it tests", "Result", "Weight as evidence"],
  ["A", "Independent golden cases",
   "22 cases written by hand from instrument text", "22 / 22", "Strongest"],
  ["B", "Corpus consistency", "Prolog engine vs a Python mirror, n = 1000",
   "100% on all nine measures", "Consistency only"],
  ["C", "Certificate integrity",
   "100 edits across six payload fields by a party without the key",
   "100 / 100 detected", "By construction"],
  ["D", "Temporal correctness",
   "Governing clause at every registry boundary; outcome by date",
   "53 / 53  and  13 / 13", "Strong"],
  ["E", "Corpus calibration", "Corpus marginals vs NSS 77 and AgCensus",
   "max deviation 0.94 points", "External"],
  ["F", "Reproducibility", "Re-run after the registry gains later law",
   "5 / 5 byte-identical", "Strong"],
], [0.45, 2.6, 4.5, 2.6, 1.75], size=13, rowh=0.52)
r = y + 3.72
stat(sl, 0.85, r, "586", "automated tests", w=2.3, vsize=40)
stat(sl, 3.30, r, "19 + 5", "defects fixed (+5 from a\npre-review audit)", w=2.3, vsize=34)
stat(sl, 5.75, r, "5.4 ms", "median audit latency", w=2.3, vsize=36)
stat(sl, 8.20, r, "14", "instruments encoded", w=2.3, vsize=40)
stat(sl, 10.65, r, "11,100", "lines of Python\nand Prolog", w=2.3, vsize=34)

# ========================= 17 · DEFECT 16 ==================================
sl, y = slide("A defect that defeated the system's own purpose",
  "Defect 16 — the most instructive result in the project",
  notes="Give this a full slide and do not rush it. Every project shows what "
        "worked. Showing that you attacked your own system, found something "
        "that defeated its core purpose, and fixed it, is what separates "
        "engineering from a demo. Four of the nineteen defects shared this "
        "shape: a silent fallback where there should have been a refusal.")
tb = box(sl, 0.72, y + 0.02, W - 1.44, 1.0)
tf = _tf(tb)
para(tf, "Dates are compared as text. That is correct for ISO format.",
     size=19, color=INK, first=True, space_after=8)
rect(sl, 0.72, y + 0.62, W - 1.44, 1.72, RGBColor(0xFD, 0xF6, 0xF6),
     line=RGBColor(0xE8, 0xC9, 0xC9))
tf = _tf(box(sl, 1.0, y + 0.78, 11.6, 1.5))
rich(tf, [("2026-09-01", False, GREEN, MONO),
          ("     →   mandatory_review  —  the tenant farmer is protected",
           False, INK)], size=16, first=True, space_after=9)
rich(tf, [("01/09/2026", False, RED, MONO),
          ("     →   sorted ", False, INK),
          ("before every instrument in the registry", True, RED),
          (".  No law in force. No protection.", False, INK)],
     size=16, space_after=4)
para(tf, "The ordinary Indian date format. It produced no error. It silently "
     "gave the wrong answer — on the exact case the system exists to catch.",
     size=15, color=MUTED, space_after=0, line=1.1)
bullets(sl, y + 2.58, [
 [("Non-ISO dates are now refused rather than guessed at. ", True),
  ("Twenty-six tests cover the behaviour.", False)],
 [("Four of the nineteen defects shared one shape: ", True),
  ("a silent fallback where there should have been a refusal.", False)],
 [("It was found by deliberately attacking the inputs, ", True),
  ("not by a test that was expected to pass.", False)],
], size=17, gap=0.07)

# ========================= 18 · REAL CASES =================================
sl, y = slide("Tested against real reported incidents",
  "Eight fact patterns reconstructed from named sources",
  notes="Name the sources: a Maharashtra government order, the Tamil Nadu "
        "farmers' protest of 2025, an RBI penalty on a bank for taking "
        "collateral it should not have. "
        "Six are addressed. Two are not, and both are documented rather than "
        "quietly dropped. Say what each gap is, because the second one is a "
        "limit of the whole approach rather than a missing rule.")
stat(sl, 1.1, y + 0.15, "6 of 8", "fact patterns the system\naddresses correctly",
     w=3.0, vsize=46)
stat(sl, 4.5, y + 0.15, "2", "documented gaps", w=2.4, vsize=46, color=AMBER)
stat(sl, 7.3, y + 0.15, "0", "unexpected misses", w=2.9, vsize=46)
rect(sl, 0.72, y + 1.80, W - 1.44, 2.25, WHITE, line=RULE)
tf = _tf(box(sl, 1.0, y + 1.95, 11.6, 2.0))
para(tf, "The two gaps, stated rather than hidden", size=17, bold=True,
     color=GREEN, font=HEAD, first=True, space_after=9)
rich(tf, [("Tamil Nadu has no standing direction ", True),
          ("equivalent to Karnataka's, so none was invented.", False)],
     size=15, space_after=7)
rich(tf, [("A cooperative's demand for a no-objection certificate is not a "
           "reason at all. ", True),
          ("A reason-based auditor cannot see it. That is a limit of the "
           "approach, not a missing rule.", False)], size=15, space_after=0,
     line=1.1)

# ========================= 19 · LIMITATIONS ================================
sl, y = slide("Limitations, stated plainly",
  notes="Do not soften these. A reviewer who finds a limitation you did not "
        "declare trusts nothing else on the slide deck. The reason-code "
        "attack is the one that matters most: the system checks what the "
        "bank says, not what it did.")
table(sl, 0.72, y + 0.02, W - 1.44, [
  ["Limitation", "Why it exists", "What was done about it"],
  ["A lender can defeat the gate by recording a different reason code",
   "The auditor checks the ground the bank states, not the ground it acted on",
   "Partial mitigation: the certificate reports when the recorded ground is "
   "contradicted by the applicant's own file"],
  ["The bank's decision layer is modelled, not observed",
   "No public dataset records an individual Indian farm-credit refusal with "
   "its reason",
   "Its single free parameter is fitted to a measured quantity; Part E "
   "reports how close it lands"],
  ["The machine-learning extension is safe but nearly silent",
   "35 real refusal phrasings forced the confidence floor from 0.93 to 0.99",
   "Reported as a negative result. Ranks correctly 31/35, acts on 1 of 17. "
   "The floor was not lowered"],
  ["One ground is accepted but no rule tests it",
   "kcc_registered reaches no violation rule, so a PSL-entitled farmer "
   "refused for lacking a KCC is left refused",
   "Recorded as a third known gap and pinned by a test; no rule invented "
   "without instrument text"],
], [3.5, 4.4, 4.0], size=12.5, rowh=0.86)
callout(sl, 0.72, y + 4.06, W - 1.44,
  "TRL 4 — validated in the laboratory. The step to TRL 5 needs real bank "
  "records, which is a data-access problem, not a programming one.", size=16,
  tone=EARTH)

# ========================= 20 · CONCLUSION =================================
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, W, H, GREEN)
rect(sl, 0, 0, 0.22, H, EARTH)
tb = box(sl, 1.15, 0.72, 11.2, 1.1)
para(_tf(tb), "Where the project stands", size=34, bold=True, color=WHITE,
     font=HEAD, first=True, space_after=0)
rect(sl, 1.18, 1.72, 2.6, 0.03, EARTH)
rows = [("All 15 requirements from the Review-1 proposal",
         "implemented and evidenced"),
        ("586 automated tests, six evaluation tracks",
         "22/22 golden cases; 100/100 edits caught; 53/53 boundaries"),
        ("14 dated instruments, 7 of 7 families chained",
         "a decision judged against the law of its own day"),
        ("19 defects found and fixed, plus 5 from a pre-review audit",
         "four of the 19 a silent fallback")]
tf = _tf(box(sl, 1.15, 1.95, 11.2, 2.5))
for i, (a, b) in enumerate(rows):
    p = rich(tf, [("✓   ", False, RGBColor(0x8F, 0xD0, 0xA8)),
                  (a + "  ", True, WHITE),
                  ("—  " + b, False, RGBColor(0xB9, 0xCF, 0xC2))],
             size=16, first=(i == 0), line=1.1)
    p.space_after = Pt(13)
rect(sl, 1.15, 4.62, 11.2, 1.62, RGBColor(0x16, 0x38, 0x29))
tf = _tf(box(sl, 1.42, 4.78, 10.7, 1.4))
para(tf, "Next", size=15, bold=True, color=EARTH, font=HEAD, first=True,
     space_after=7)
para(tf, "A second reader to write expected outcomes from circular text, so "
     "the reading of the law is not one person's work  ·  native-speaker "
     "verification of the four translations  ·  an externally anchored "
     "ledger head  ·  a lender adapter and "
     "anonymised live decision records — the defined step from TRL 4 to "
     "TRL 5", size=14, color=RGBColor(0xC8, 0xDA, 0xCE), space_after=0,
     line=1.18)
tf = _tf(box(sl, 1.15, 6.42, 11.2, 0.6))
para(tf, "The rules already protect these farmers. The gap was that nobody "
     "checked. Now something does, and leaves a signed record.",
     size=16, bold=True, color=WHITE, font=HEAD, first=True, space_after=0)
sl.notes_slide.notes_text_frame.text = (
 "Close on the honesty, not on a recovery. The last line is the thesis of "
 "the whole project; say it slowly and stop. If asked what you would do "
 "next, the answer is a second human reader of the law — it is the "
 "largest remaining credibility gap and it costs an afternoon.")

prs.save(OUT)
print("saved:", OUT)
print("slides:", len(prs.slides.__iter__.__self__._sldIdLst))
