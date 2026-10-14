# -*- coding: utf-8 -*-
"""Build the Review-2 document from the official template so that the page
borders, page size and styles are inherited rather than re-created."""
import copy, os, shutil
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# The official template is only used for its styles, header, footer and final section
# properties (page size and borders): the body is emptied below. If it is not at the path
# in KISANCERT_REVIEW2_TEMPLATE, the committed Review-2 document stands in, which carries
# the same ones.
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the repository root
SHOTS = os.path.join(PROJ, "docs", "review2_figures")
BWDIR = os.path.join(PROJ, "docs", "figures_bw")
# Set KISANCERT_BW=1 to build the version for a black-and-white print:
# the figures come from docs/figures_bw, where fills have been remapped
# onto separated greys rather than merely desaturated.
BW = os.environ.get("KISANCERT_BW") == "1"
OUT = os.path.join(PROJ, "docs",
    "SWE3004_Review2_KisanCert_22MIS0340"
    + ("_print.docx" if os.environ.get("KISANCERT_BW") == "1" else ".docx"))

BODY_FONT, BODY_SZ = "Cambria", 12
TITLE_FONT = "Palatino Linotype"

_TPL = os.environ.get("KISANCERT_REVIEW2_TEMPLATE") or os.path.join(
    PROJ, "docs", "SWE3004_Review2_KisanCert_22MIS0340.docx")
d = Document(_TPL)

# --- empty the body, keep the final sectPr (it carries the page borders) ----
body = d.element.body
sectPr = body.find(qn("w:sectPr"))
for child in list(body):
    if child is not sectPr:
        body.remove(child)

def _run(p, text, *, bold=False, italic=False, size=BODY_SZ, font=BODY_FONT,
         color=None, mono=False):
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    r.font.size = Pt(size)
    r.font.name = "Consolas" if mono else font
    if color:
        r.font.color.rgb = RGBColor(*color)
    rpr = r._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.append(rf)
    rf.set(qn("w:eastAsia"), "Consolas" if mono else font)
    return r

def P(text="", *, bold=False, italic=False, size=BODY_SZ, font=BODY_FONT,
      align=None, space_after=6, space_before=0, indent=None, mono=False,
      color=None, line=None):
    p = d.add_paragraph()
    pf = p.paragraph_format
    pf.space_after = Pt(space_after); pf.space_before = Pt(space_before)
    if line: pf.line_spacing = line
    if align is not None: p.alignment = align
    if indent is not None: pf.left_indent = Inches(indent)
    if text: _run(p, text, bold=bold, italic=italic, size=size, font=font,
                  mono=mono, color=color)
    return p

def RICH(parts, *, align=None, space_after=6, indent=None, size=BODY_SZ, line=None):
    """parts: list of (text, bold) or (text, bold, mono)."""
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    if line: p.paragraph_format.line_spacing = line
    if align is not None: p.alignment = align
    if indent is not None: p.paragraph_format.left_indent = Inches(indent)
    for t in parts:
        txt, bold = t[0], t[1]
        mono = t[2] if len(t) > 2 else False
        _run(p, txt, bold=bold, size=size, mono=mono,
             font="Consolas" if mono else BODY_FONT)
    return p

def H(text, *, size=BODY_SZ, before=14, after=8):
    """A heading must not be left stranded at the foot of a page."""
    para = P(text, bold=True, size=size, space_before=before, space_after=after)
    para.paragraph_format.keep_with_next = True
    return para

def _listpara(indent, marker):
    """The template carries no List styles, so bullets are drawn by hand with a
    hanging indent."""
    p = d.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Inches(indent + 0.3)
    pf.first_line_indent = Inches(-0.3)
    pf.space_after = Pt(5)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    _run(p, marker)
    return p

def BUL(items, indent=0.3):
    for it in items:
        p = _listpara(indent, "\u2022\t")
        if isinstance(it, (list, tuple)):
            for t in it:
                _run(p, t[0], bold=t[1], size=BODY_SZ,
                     mono=(len(t) > 2 and t[2]),
                     font="Consolas" if (len(t) > 2 and t[2]) else BODY_FONT)
        else:
            _run(p, it, size=BODY_SZ)

def NUMLIST(items, indent=0.3):
    for i, it in enumerate(items, 1):
        p = _listpara(indent, f"{i}.\t")
        _run(p, it, size=BODY_SZ)

def set_cell(cell, text, *, bold=False, size=10.5, mono=False, align=None):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    if align is not None: p.alignment = align
    _run(p, text, bold=bold, size=size, mono=mono,
         font="Consolas" if mono else BODY_FONT)

#: The table-header tint. Light blue reads as a near-white grey on a mono
#: printer and loses the header, so the print build uses a real grey.
HEADER_FILL = "D9D9D9" if BW else "D9E2F3"

def shade(cell, hex_fill=None):
    hex_fill = hex_fill or HEADER_FILL
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hex_fill)
    tcPr.append(sh)

def borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    el = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "0"); e.set(qn("w:color"), "auto")
        el.append(e)
    tblPr.append(el)

def TABLE(rows, widths, *, header=True, sizes=10.5, mono_cols=()):
    t = d.add_table(rows=len(rows), cols=len(rows[0]))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders(t)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            c = t.cell(ri, ci)
            set_cell(c, str(val), bold=(header and ri == 0), size=sizes,
                     mono=(ci in mono_cols and ri > 0))
            if header and ri == 0:
                shade(c)
    # Word ignores cell widths unless the table layout is fixed and autofit off.
    t.autofit = False
    tblPr = t._tbl.tblPr
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)
    for ci, w in enumerate(widths):
        t.columns[ci].width = Inches(w)
        for r in t.rows:
            r.cells[ci].width = Inches(w)
    d.add_paragraph().paragraph_format.space_after = Pt(4)
    return t

def _fig_path(path):
    """In BW mode take the greyscale twin if one exists."""
    if BW:
        bw = os.path.join(BWDIR, os.path.basename(path))
        if os.path.exists(bw):
            return bw
    return path

def FIG(path, caption, width=6.1):
    path = _fig_path(path)
    if not os.path.exists(path):
        P(f"[figure missing: {os.path.basename(path)}]", italic=True)
        return
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True     # caption stays with the figure
    p.add_run().add_picture(path, width=Inches(width))
    cap = P(caption, bold=True, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER,
            space_after=12)
    cap.paragraph_format.keep_together = True

def CODE(lines, size=8.8):
    t = d.add_table(rows=1, cols=1)
    borders(t)
    c = t.cell(0, 0)
    c.text = ""
    for i, ln in enumerate(lines):
        p = c.paragraphs[0] if i == 0 else c.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        _run(p, ln if ln else " ", size=size, mono=True)
    shade(c, "F2F2F2")
    d.add_paragraph().paragraph_format.space_after = Pt(4)

def PAGEBREAK():
    d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

def fix_footer():
    """The template footer carries a placeholder roll number and name."""
    for sec in d.sections:
        for part in (sec.footer, sec.first_page_footer, sec.even_page_footer):
            if part is None:
                continue
            for para in part.paragraphs:
                for r in para.runs:
                    if "22MIS0000" in r.text:
                        r.text = r.text.replace("22MIS0000", "22MIS0340")
                    if "Name" in r.text and "22MIS0340" in r.text:
                        r.text = r.text.replace("Name", "Hariharan S")
                    elif r.text.strip() == "Name":
                        r.text = "Hariharan S"
                    # the template's page total is literal text, not a field
                    if r.text.strip().startswith("/") and r.text.strip()[1:].strip().isdigit():
                        _numpages(r)


def _numpages(run):
    """Turn a literal "/ 8" into "/ " followed by a real NUMPAGES field."""
    run.text = "/ "
    r = run._element
    parent = r.getparent()
    i = list(parent).index(r)

    def mk(tag, **attrs):
        e = OxmlElement(tag)
        for k, v in attrs.items():
            e.set(qn(k.replace("_", ":")), v)
        return e

    new = OxmlElement("w:r")
    # copy the run's formatting so the total matches the page number
    rPr = r.find(qn("w:rPr"))
    if rPr is not None:
        new.append(copy.deepcopy(rPr))
    fc1 = mk("w:fldChar", w_fldCharType="begin")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = " NUMPAGES   \\* MERGEFORMAT "
    fc2 = mk("w:fldChar", w_fldCharType="separate")
    tx = OxmlElement("w:t"); tx.text = "1"
    fc3 = mk("w:fldChar", w_fldCharType="end")
    for el in (fc1, it, fc2, tx, fc3):
        new.append(el)
    parent.insert(i + 1, new)
# ============================== COVER PAGE ==================================
C = WD_ALIGN_PARAGRAPH.CENTER
J = WD_ALIGN_PARAGRAPH.JUSTIFY

P("School of Computer Science Engineering and Information Systems",
  bold=True, size=16, font=TITLE_FONT, align=C, space_after=2)
P("Fall Semester 2026-2027", bold=True, size=16, font=TITLE_FONT, align=C,
  space_after=14)
P("Department of Software and Systems Engineering", bold=True, size=14,
  font=TITLE_FONT, align=C, space_after=10)
P("SWE3004 - Software Design and Development Project", bold=True, size=14,
  font=TITLE_FONT, align=C, space_after=10)
P("REVIEW - 2", bold=True, size=14, font=TITLE_FONT, align=C, space_after=10)
P("Date: 05.10.2026", bold=True, size=14, font=TITLE_FONT, align=C,
  space_after=24)

P("KisanCert — A Neuro-Symbolic Entitlement-Compliance Auditor "
  "for Indian Agricultural Credit", bold=True, size=19, align=C, space_after=8)
P("Issuing Verifiable, Date-Bound Certificates of Lawfulness for "
  "Kisan Credit Card and Priority-Sector Lending Decisions",
  italic=True, size=12.5, align=C, space_after=26)

P("22MIS0340 - HARIHARAN S", bold=True, size=14, align=C, space_after=22)

P("Under the Guidance of", bold=True, align=C, space_after=4)
P("Dr. Priya V", bold=True, align=C, space_after=4)
P("Assistant Professor Senior Grade", bold=True, align=C, space_after=4)
P("Department of Software and Systems Engineering, SCORE", bold=True,
  align=C, space_after=30)

P("SCORE", bold=True, align=C, space_after=34)

P("Guide Signature with date", bold=True, align=C, space_after=4)
P("Dr. Priya V", align=C, space_after=34)

p = P(space_after=4); p.alignment = C
_run(p, "Internal Examiner -1", bold=True)
_run(p, "\t\t\t\t")
_run(p, "Internal Examiner-2", bold=True)
p = P(space_after=4); p.alignment = C
_run(p, "Signature", bold=True)
_run(p, "\t\t\t\t\t\t")
_run(p, "Signature", bold=True)

PAGEBREAK()

# ================================ ABSTRACT ==================================
H("ABSTRACT:", before=0)
P("Indian banking law already protects the smallest farmers. The Reserve Bank "
  "of India's Master Circular on the Kisan Credit Card Scheme extends "
  "eligibility by name to tenant farmers, oral lessees and share croppers; the "
  "Priority Sector Lending Directions oblige banks to lend a defined share to "
  "small and marginal farmers; collateral-free limits and interest-subvention "
  "ceilings are fixed by dated circulars. Yet the National Sample Survey 77th "
  "round, covering 58,035 rural households, records that a cultivator holding "
  "under one-hundredth of a hectare draws only 28.0 per cent of credit from "
  "institutional sources while a holder of four to ten hectares draws 80.5 per "
  "cent. The gap is not in the rule. It is that no party verifies whether an "
  "individual refusal obeyed the rule in force on the day it was taken.", align=J)
P("KisanCert is a neuro-symbolic compliance auditor that closes this "
  "verification gap. A gradient-boosted risk model stands in for the lender's "
  "existing credit engine; a symbolic rule base written in SWI-Prolog encodes "
  "fourteen dated RBI instruments; and a one-directional gate reconciles them, "
  "able to stop a refusal that rests on an impermissible ground but never able "
  "to create one. Every assessment is bound to a citable provision, signed with "
  "Ed25519 and written to a hash-chained, signed ledger whose certificates a "
  "third party holding the issuer's public key can verify offline, without the "
  "lender's model or data. Because each "
  "instrument carries its own validity window, a decision is judged against the "
  "law of the day it was taken, and the assessment reproduces byte for byte "
  "after the law has moved on.", align=J)
P("Evaluation uses real government data throughout. The population is drawn "
  "from NSS 77 and cross-checked against the Agriculture Census 2015-16 "
  "(146.45 million holdings); the risk model is benchmarked on the UCI German "
  "Credit dataset (AUC 0.82 on one split and about 0.78 averaged over 100 "
  "random splits; it says nothing about Indian farm lending). Twenty-two "
  "golden cases written by hand from circular text pass, no edit to a "
  "certificate by a party without the signing key goes undetected over 100 "
  "mutations, "
  "and the governing provision is correct at all 53 registry date boundaries. "
  "Nineteen defects were found and fixed, four of them sharing one pattern: a "
  "silent fallback where there should have been a refusal.", align=J)

P()
RICH([("Keywords: ", True),
      ("Neuro-symbolic artificial intelligence; regulatory compliance; "
       "agricultural credit; Kisan Credit Card; priority sector lending; "
       "logic programming; Prolog; explainable AI; temporal reasoning; "
       "verifiable certificates; hash chain; Ed25519; algorithmic "
       "accountability; financial inclusion.", False)], align=J)

PAGEBREAK()

# ============================= 1. INTRODUCTION ==============================
H("[1]. INTRODUCTION:", before=0)
P("Agricultural credit in India is governed by a dense and frequently amended "
  "body of regulation. The Reserve Bank of India issues Master Circulars, "
  "Master Directions and scheme notifications that fix who is eligible for a "
  "Kisan Credit Card (KCC), which advances count towards priority sector "
  "targets, the loan ceiling below which no collateral may be demanded, and "
  "the concessional interest rate payable under the Modified Interest "
  "Subvention Scheme. These instruments are public, precise and binding.", align=J)
P("The compliance problem is not one of drafting. It is one of verification at "
  "the level of the individual decision. When a branch refuses an application, "
  "the refusal is recorded internally, the applicant is told little, and no "
  "independent party establishes whether the ground relied upon was lawful "
  "under the instruments in force on that date. Supervisory oversight operates "
  "on aggregates — shortfall against a priority-sector target, a penalty on a "
  "bank — and aggregates do not tell an individual farmer whether the reason "
  "given for refusing him was permitted.", align=J)
P("Two properties make this problem a poor fit for a purely statistical "
  "system. First, compliance is not a prediction: given correct facts and a "
  "correct reading of the provision, the answer is determined, and a model "
  "that is ninety-five per cent accurate is simply wrong five per cent of the "
  "time with no way to say which. Second, the law changes on dates. The "
  "collateral-free ceiling was Rs 1,60,000 until 1 January 2025 and "
  "Rs 2,00,000 after it, so the same conduct is lawful on one day and a breach "
  "on the next. A model trained on historical decisions has no representation "
  "of that boundary.", align=J)
P("KisanCert therefore adopts a neuro-symbolic architecture. The statistical "
  "component is deliberately ordinary — it stands in for the risk engine a "
  "lender already operates, and nothing is claimed for it. The contribution "
  "lies in the symbolic layer: a dated instrument registry, a one-directional "
  "gate, and a signed certificate that makes the resulting judgement portable "
  "and independently checkable.", align=J)

# ========================== 2. PROBLEM STATEMENT ============================
H("[2]. PROBLEM STATEMENT:")
P("No mechanism exists by which an individual agricultural-credit refusal in "
  "India can be checked, at the time it is made, against the specific "
  "regulatory provision in force on that date, in a form that the applicant "
  "can carry to a grievance forum and that a third party can verify without "
  "the lender's cooperation.", align=J, space_after=10)
P("This decomposes into four deficiencies:", align=J)
BUL([
 [("No provision-level binding. ", True),
  ("Existing credit-decisioning and loan-origination software records an "
   "outcome and an internal reason code. It does not identify the instrument, "
   "clause and date that settle whether the outcome was lawful.", False)],
 [("No temporal correctness. ", True),
  ("Rule engines in production encode the current rule. A decision taken in "
   "June 2024 must be judged against the ceiling that applied in June 2024, "
   "not against today's.", False)],
 [("No independent verifiability. ", True),
  ("Where an explanation is produced at all, confirming it requires access to "
   "the lender's model and data, which the farmer and the ombudsman do not "
   "have.", False)],
 [("No asymmetry guarantee. ", True),
  ("A naive reconciliation of a statistical score with a rule base can make an "
   "applicant worse off than the lender's own decision. A compliance auditor "
   "that can convert an approval into a refusal is unsafe at any accuracy.", False)],
])
# ============================== 3. OBJECTIVES ===============================
H("[3]. OBJECTIVES:")
P("The project is framed around seven objectives, each stated so that it can "
  "be shown to have been met or not met by a named piece of evidence.", align=J)
TABLE(
 [["#", "Objective", "Measurable success criterion", "Status"],
  ["O1", "Encode the governing RBI instruments for KCC eligibility, priority "
         "sector entitlement, collateral-free lending and interest subvention "
         "as an executable rule base",
   "At least 10 instruments encoded; every encoded provision checked "
   "word-by-word against the downloaded circular",
   "Met — 14 instruments; 23 of 25 provisions verbatim, 2 defects found and "
   "fixed"],
  ["O2", "Make every instrument carry its own validity window so a decision "
         "is judged against the law in force on its own date",
   "Correct governing provision at every registry date boundary",
   "Met — 53 of 53 boundaries; 13 of 13 outcome-by-date cases"],
  ["O3", "Bind every assessment to a citable provision rather than to a score",
   "Clause binding accuracy on the deployment path; every emitted clause "
   "resolves to a named instrument",
   "Met — 100% on n=1000; automated traceability test over all clause "
   "identifiers"],
  ["O4", "Guarantee that the auditor can stop an unlawful refusal but can "
         "never create one",
   "Gate effectiveness and approval-preservation measured over the whole "
   "corpus",
   "Met — protection 100% (56/56); approvals never turned into refusals "
   "100% (665/665)"],
  ["O5", "Issue a tamper-evident certificate that a holder of the public key "
         "can verify offline, without the "
         "lender's model or data",
   "No false negatives for edits by a party without the key; verification "
   "requires only the certificate and a pinned public key",
   "Met — 100% over 100 mutations (by construction); Ed25519 + SHA-256 hash "
   "chain"],
  ["O6", "Build the evaluation population from real government statistics "
         "rather than invented distributions",
   "Corpus marginals reproduce published figures within a stated tolerance",
   "Met — max deviation 0.94 points on institutional access; 0.57 on size "
   "class"],
  ["O7", "Produce an assessment that reproduces exactly after the registry "
         "has been extended with later law",
   "Certificate payload byte-identical on re-run after registry extension",
   "Met — 5 of 5 reproduced byte for byte"]],
 [0.4, 1.85, 2.2, 1.85], sizes=9.5)

# ============================ 4. SCOPE ======================================
H("[4]. SCOPE OF THE PROJECT:")
RICH([("In scope. ", True),
      ("Short-term crop credit and KCC-linked advances to individual "
       "cultivators, covering KCC eligibility, priority-sector classification, "
       "small-and-marginal classification, the collateral-free ceiling and the "
       "Modified Interest Subvention Scheme concessional rate. Fourteen "
       "central instruments and two state advisories are encoded, spanning "
       "2010 to 2027. The system audits a decision the lender has already "
       "taken; it does not originate credit, score applicants for a lender, or "
       "disburse funds.", False)], align=J)
RICH([("Deliberately out of scope. ", True),
      ("Field validation against live lender decision records. No such dataset "
       "is public anywhere, and obtaining one requires an institutional "
       "arrangement with a lead bank or NABARD. This is the defined step from "
       "Technology Readiness Level 4 to TRL 5 and belongs on the roadmap, not "
       "in the completion denominator. Long-term investment credit, allied "
       "activities beyond the subvention sub-limit, and state schemes outside "
       "Karnataka and Maharashtra are likewise excluded; each is a registry "
       "entry rather than new code.", False)], align=J)

# ========================== 5. PROPOSED SYSTEM ==============================
H("[5]. PROPOSED SYSTEM:")
P("The proposed system receives an application, the lender's decision, the "
  "ground recorded for a refusal and the date the decision was taken, and "
  "returns a lawful outcome bound to a citable provision together with a "
  "signed certificate. It is organised in six layers.", align=J)
TABLE(
 [["Layer", "Name", "Responsibility", "Realisation"],
  ["L1", "Ground resolution",
   "Determine the ground the refusal rests on: the lender's recorded "
   "adverse-action code where present, a classifier reading of free text where "
   "it is confident, model attribution only where no reason was recorded",
   "REASON_CODE_MAP; TF-IDF character n-gram classifier with abstention; "
   "XGBoost SHAP attribution"],
  ["L2", "Symbolic engine and dated registry",
   "Derive entitlements and detect breaches from the instruments in force on "
   "the decision date",
   "SWI-Prolog via pyswip; instrument/7 registry with in_force/2 and "
   "active_clause/3"],
  ["L3", "One-directional gate",
   "Reconcile the lender's decision with the lawful outcome without ever "
   "turning an approval into a refusal",
   "apply_gate; checked over the full corpus and by property tests"],
  ["L4", "Certificate ledger",
   "Issue a signed, hash-chained record of each assessment",
   "SHA-256 chain, Ed25519 signatures, dated key registry with rotation and "
   "revocation, SQLite ledger"],
  ["L5", "Verification",
   "Confirm a certificate against the key registry or a pinned key, and "
   "re-walk the ledger, reporting the first broken link",
   "Three-state verification: intact, altered, unattributable (unverified); "
   "never trusts a key carried on the certificate"],
  ["L6", "Interfaces",
   "Serve two different readers: a grievance-desk caseworker and the farmer",
   "FastAPI with API-key auth, rate limiting and audit log; dense console and "
   "a mobile-first certificate page in five languages"]],
 [0.55, 1.35, 2.35, 2.05], sizes=9.5)

RICH([("The defining property. ", True),
      ("The gate is one-directional by construction. It may convert a refusal "
       "into a mandatory human review where the ground relied upon is "
       "impermissible under a provision in force; it has no path by which an "
       "approval can become a refusal. This is a design invariant of the "
       "control flow, not a tuning choice and not a statistical property; its "
       "only possible cost to an applicant is review latency. It is the "
       "property that makes a compliance auditor safe to place in front of a "
       "lending decision at all.", False)],
     align=J)
PAGEBREAK()
# ========================= 6. LITERATURE SURVEY =============================
H("[6]. LITERATURE SURVEY:", before=0)
P("Sixteen works were reviewed across four strands that together bound the "
  "design space of this project: the encoding of law as executable logic; "
  "neuro-symbolic integration; explanation and accountability in automated "
  "decisions; and the empirical literature on agricultural credit exclusion "
  "in India.", align=J)

H("6.1 Law as executable logic", before=10, after=6)
P("The foundational demonstration that statute can be executed rather than "
  "merely described is Sergot et al. (1986), which rendered the British "
  "Nationality Act as a Prolog program and established both the feasibility "
  "and the characteristic difficulties — open texture, counterfactual "
  "provisions, and the need to separate the formalisation from the "
  "interpretation. Bench-Capon et al. (2012) survey twenty-five years of AI "
  "and Law and show that isomorphism between the legal source and the encoded "
  "rule remains the central methodological commitment of the field. Palmirani "
  "and Vitali (2011) address the representation of legislative text itself, "
  "including the versioning of provisions over time, which is directly "
  "relevant to the dated registry used here. Hoekstra et al. (2007) provide an "
  "ontology of basic legal concepts intended to make such encodings portable.",
  align=J)
P("On compliance specifically, Governatori and Rotolo (2010) formalise "
  "business process compliance using defeasible logic, separating obligations "
  "that may be overridden from those that may not — the distinction this "
  "project realises as binding instruments versus state advisories. Hashmi et "
  "al. (2018) survey the state of the art and identify, as an open problem, "
  "the absence of compliance checking that is sensitive to the version of the "
  "regulation in force at the time of the act.", align=J)

H("6.2 Neuro-symbolic integration", before=10, after=6)
P("Besold et al. (2017) survey neural-symbolic learning and classify "
  "architectures by how tightly the two components are coupled. d'Avila Garcez "
  "and Lamb (2023) argue that robust reasoning requires symbolic structure "
  "rather than scale alone, and set out an agenda in which a learned component "
  "proposes and a symbolic component disposes. That division is the one "
  "adopted here, with the additional constraint that the symbolic side is "
  "authoritative and the learned side can only widen what it sees.", align=J)

H("6.3 Explanation, accountability and automated decisions", before=10, after=6)
P("Ribeiro et al. (2016) and Lundberg and Lee (2017) provide the dominant "
  "post-hoc attribution methods, LIME and SHAP; the latter is used in this "
  "project, but only to attribute the lender's model, never to justify a legal "
  "conclusion. Rudin (2019) argues that post-hoc explanation of a black box is "
  "the wrong instrument for high-stakes decisions and that an inherently "
  "interpretable model should be preferred — an argument this project accepts "
  "for the compliance layer, which is a rule base and not a model at all. "
  "Doshi-Velez and Kim (2017) set out why 'interpretability' must be defined "
  "against a task before it can be evaluated.", align=J)
P("On the legal and normative side, Barocas and Selbst (2016) show how "
  "facially neutral data practices reproduce disparate impact, which is "
  "precisely the mechanism by which a credit-score requirement excludes a "
  "farmer who is statutorily entitled. Burrell (2016) distinguishes three "
  "kinds of opacity and shows that only one is addressed by technical "
  "explanation. Goodman and Flaxman (2017) and Wachter et al. (2018) examine "
  "what a 'right to explanation' can and cannot require, concluding that a "
  "counterfactual or a specific ground is more actionable to a data subject "
  "than a feature-importance vector. This project's certificate is designed on "
  "that conclusion: it names a clause, not a weight.", align=J)

H("6.4 Agricultural credit exclusion in India", before=10, after=6)
P("The empirical basis is official rather than academic. The NSS 77th round "
  "Situation Assessment of Agricultural Households (NSSO, 2021), covering "
  "58,035 rural households, is the authoritative measurement of where farm "
  "credit actually comes from by size class. The Agriculture Census 2015-16 "
  "All India Report provides an independent denominator of 146.45 million "
  "operational holdings. The RBI Internal Working Group to Review Agricultural "
  "Credit (2019) is the regulator's own diagnosis, and states plainly that "
  "tenant farmers, share croppers, oral lessees and landless labourers face "
  "difficulty accessing institutional credit for want of documentary evidence, "
  "recommending that banks not insist on land-title documents where digitised "
  "records are available. Chen and Guestrin (2016) supply the gradient-boosting "
  "method used for the stand-in risk model.", align=J)

H("[6.1]. FINDINGS IN LITERATURE SURVEY:", before=16)
TABLE(
 [["S.NO", "TITLE", "MERITS", "DEMERITS"],
  ["1", "Sergot et al., The British Nationality Act as a Logic Program (1986)",
   "Proves statute can be executed as logic; establishes isomorphism between "
   "source and code as a design discipline.",
   "No temporal dimension: encodes one version of the Act. No mechanism for "
   "judging an act against the law in force on its own date."],
  ["2", "Bench-Capon et al., A History of AI and Law in 50 Papers (2012)",
   "Comprehensive framing of the field; confirms provision-level traceability "
   "as the central commitment.",
   "Survey only; no implemented artefact and no treatment of financial "
   "regulation or of verifiability by a third party."],
  ["3", "Palmirani & Vitali, Akoma-Ntoso for Legal Documents (2011)",
   "Standard XML representation of legislation including point-in-time "
   "versioning of provisions.",
   "Concerned with representing the text, not with deciding a case under it; "
   "no reasoning engine and no decision binding."],
  ["4", "Hoekstra et al., The LKIF Core Ontology of Basic Legal Concepts (2007)",
   "Reusable ontology making legal encodings portable across jurisdictions.",
   "Abstract vocabulary; substantial effort is still required for any concrete "
   "regulation and none is supplied for credit."],
  ["5", "Governatori & Rotolo, A Conceptually Rich Model of Business Process "
        "Compliance (2010)",
   "Defeasible logic separates overridable from non-overridable obligations, "
   "matching binding instruments versus advisories.",
   "Applied to process models rather than to an individual adverse decision; "
   "no artefact a complainant can carry to a forum."],
  ["6", "Hashmi et al., Are We Done with Business Process Compliance? (2018)",
   "Identifies regulation-version sensitivity as an explicit open problem.",
   "States the gap rather than closing it; no implementation and no "
   "verifiable output."],
  ["7", "Besold et al., Neural-Symbolic Learning and Reasoning: A Survey (2017)",
   "Systematic taxonomy of coupling between learned and symbolic components.",
   "Does not address which component should be authoritative where the "
   "symbolic side is law, nor safety asymmetry."],
  ["8", "d'Avila Garcez & Lamb, Neurosymbolic AI: The 3rd Wave (2023)",
   "Argues reasoning needs symbolic structure; proposes learned components "
   "that propose and symbolic ones that dispose.",
   "Agenda-setting rather than applied; no regulated-domain case study and no "
   "guarantee against the learned side worsening an outcome."],
  ["9", "Ribeiro et al., \"Why Should I Trust You?\" LIME (2016)",
   "Model-agnostic local explanation; widely adopted and easy to deploy.",
   "Explains a model, not a legal position. An attribution is not a ground of "
   "refusal and cannot be cited to an ombudsman."],
  ["10", "Lundberg & Lee, A Unified Approach to Interpreting Model "
         "Predictions (SHAP) (2017)",
   "Additive attributions with desirable theoretical properties; used here for "
   "the stand-in risk model.",
   "Same limitation: feature importance is not a provision. Unstable under "
   "correlated features common in credit data."],
  ["11", "Rudin, Stop Explaining Black Box Models for High-Stakes "
         "Decisions (2019)",
   "Argues for inherently interpretable models in consequential settings; "
   "directly supports a rule base over a classifier for the legal layer.",
   "Offers no construction for domains where the lender's own model is given "
   "and cannot be replaced, which is the situation an auditor faces."],
  ["12", "Doshi-Velez & Kim, Towards a Rigorous Science of Interpretable "
         "Machine Learning (2017)",
   "Insists interpretability be defined against a task before being measured.",
   "Methodological; supplies no mechanism for binding an explanation to a "
   "legal instrument."],
  ["13", "Barocas & Selbst, Big Data's Disparate Impact (2016)",
   "Shows how neutral criteria reproduce exclusion — the exact mechanism by "
   "which a credit-score cutoff excludes an entitled farmer.",
   "Legal analysis without a technical remedy; proposes no detection "
   "instrument at the level of a single decision."],
  ["14", "Burrell, How the Machine 'Thinks' (2016)",
   "Separates three kinds of opacity and shows technical explanation "
   "addresses only one.",
   "Diagnostic; no artefact and no verification mechanism."],
  ["15", "Wachter, Mittelstadt & Russell, Counterfactual Explanations Without "
         "Opening the Black Box (2018)",
   "Argues an actionable, specific statement serves a data subject better than "
   "a feature vector; motivates naming a clause.",
   "Counterfactuals are generated from the model, so they inherit its errors "
   "and remain unverifiable by an outside party."],
  ["16", "RBI, Report of the Internal Working Group to Review Agricultural "
         "Credit (2019)",
   "The regulator's own diagnosis: tenant farmers and oral lessees are "
   "excluded for want of documentary evidence; recommends banks not insist on "
   "land-title documents.",
   "A policy recommendation addressed to states and banks, with no monitoring "
   "instrument at the level of the individual refusal."]],
 [0.45, 1.6, 2.1, 2.1], sizes=8.8)

H("Gap identified", before=12, after=6)
P("Across the sixteen works a single space is left open. The legal-informatics "
  "strand can encode a provision and has modelled how norms change over time "
  "(the Akoma Ntoso versioning work of Palmirani and Vitali, 2011, is one "
  "example), and rules-as-code engines such as OpenFisca evaluate "
  "against dated parameters; but the work surveyed does not bind a live "
  "decision to the version in force and certify it. The neuro-symbolic strand "
  "supplies architectures for coupling learning and reasoning; among the legal "
  "and compliance systems reviewed, none restricts its intervention to "
  "applicant-favourable moves. "
  "The explanation strand produces attributions over a model's features, which "
  "are not citable and cannot be checked by anyone who lacks the model. The "
  "empirical strand, including the regulator's own working group, documents "
  "the exclusion in detail and then recommends policy, without any instrument "
  "that operates on one refusal.", align=J)
RICH([("Among the sixteen works reviewed, none produces, for an individual "
       "credit decision, a judgement bound to a named provision as it stood on "
       "the decision date, issued by an auditor that can only escalate a "
       "refusal and never create one, and checkable by a third party who "
       "holds neither the lender's model nor its data. Each property has prior "
       "art, and to the best of the author's search none of the works found "
       "combines them; not finding one is not proof that none exists. That "
       "conjunction is the gap this project addresses.", True)],
     align=J)
PAGEBREAK()
# ============================ 7. METHODOLOGY ================================
H("[7]. METHODOLOGY:", before=0)

H("7.1 Rule acquisition — read off the circular, not from memory", before=8, after=6)
P("Each instrument was downloaded from rbi.org.in, converted to text, and the "
  "governing sentence located and quoted. The encoded predicate was then "
  "compared word by word with that sentence. Twenty-five encoded items were "
  "checked; twenty-three matched the published text exactly and two did not. "
  "Both discrepancies were real defects. Paragraph 9.4(iii) of the Priority "
  "Sector Directions had lost its published qualifier, so a share cropper "
  "farming twenty hectares was being classified as small or marginal; and the "
  "subvention allied-activity ceiling had been narrowed to two named "
  "activities where the circular leaves the list open. This procedure, and "
  "its outcome, is recorded in docs/RULE_PROVENANCE.md.", align=J)

H("7.2 The dated instrument registry", before=10, after=6)
P("Every instrument is a fact carrying its citation, issue date, the window "
  "during which it was in force, its legal weight and the status of its "
  "source. Entitlement rules never reference a circular directly; they "
  "reference the clause family, and the registry resolves which instrument "
  "governed on the decision date. Adding a later circular is therefore a "
  "registry entry rather than a code change, and because the registry is "
  "declared dynamic it can be extended at run time without altering the "
  "payload hash of any assessment already issued.", align=J)
CODE([
 "% An instrument carries its own validity window.",
 "instrument('COLL-19',",
 "           'Credit Flow to Agriculture - Collateral free agricultural loans,",
 "            RBI/2018-19/118, FIDD.CO.FSD.BC.No.13/05.05.010/2018-19',",
 "           '2019-02-07', '2019-02-07', '2025-01-01', binding, verified).",
 "",
 "instrument('COLL-24',",
 "           'Credit Flow to Agriculture - Collateral free agricultural loans,",
 "            RBI/2024-2025/96, FIDD.CO.FSD.BC.No.10/05.05.010/2024-25',",
 "           '2024-12-06', '2025-01-01', open, binding, verified).",
 "",
 "collateral_free_ceiling(Date, 200000) :- in_force('COLL-24', Date), !.",
 "collateral_free_ceiling(Date, 160000) :- in_force('COLL-19', Date), !.",
 "collateral_free_ceiling(Date, 100000) :- in_force('COLL-10', Date), !.",
])

H("7.3 Construction of the evaluation population", before=10, after=6)
P("The population is not invented. State weights, size-class distribution, "
  "indebtedness, institutional access share, monthly income and farmer "
  "category shares are all sampled from published NSS 77 marginals, and the "
  "small-and-marginal share is cross-checked against the Agriculture Census. "
  "Only the lender's decision layer is modelled, because no public dataset "
  "records an individual Indian farm-credit refusal with its reason. That "
  "layer has exactly one free parameter — a latent credit-score mean per size "
  "class — and it is fitted by bisection so that the corpus reproduces the "
  "measured institutional-access share rather than being chosen by hand. "
  "Part E of the evaluation reports how close it lands: within 0.94 "
  "percentage points on access and 0.57 on size class.", align=J)

H("7.4 The one-directional gate", before=10, after=6)
P("The gate takes the lender's decision and the lawful outcome and returns a "
  "final outcome. Where the lender approved, the approval stands regardless of "
  "what the rule base concluded. Where the lender refused and the ground is "
  "impermissible under a provision in force, the refusal is converted to "
  "mandatory human review. There is no transition from approve to deny. The "
  "property is a design invariant of the control flow, not a statistical one, "
  "and it is checked rather than asserted: over the whole corpus approvals "
  "were never turned into refusals in 665 of 665 cases, protection fired in "
  "56 of 56 cases where it should have, and a property-based test searches "
  "random applications, decisions and dates for a counter-example.", align=J)
FIG(os.path.join(PROJ, "docs/diagrams/fig2_gate.png"),
    "Fig. 7.1  The one-directional gate. No path leads from approve to deny.",
    width=5.4)

H("7.5 Evaluation design", before=10, after=6)
P("Six independent tracks were built, deliberately weighted so that the "
  "strongest evidence is the kind that can genuinely fail.", align=J)
TABLE(
 [["Track", "What it tests", "Why it can fail"],
  ["A — Golden cases", "22 cases written by hand from instrument text",
   "Independent of the implementation; a misreading of the circular shows up "
   "here and nowhere else"],
  ["B — Corpus consistency", "Prolog engine against a Python mirror, n=1000",
   "Two implementations of one reading; caught defect 12, but agreement is "
   "not evidence the reading is right"],
  ["C — Certificate integrity", "100 mutations across six payload fields",
   "Any undetected alteration fails the track"],
  ["D — Temporal correctness", "53 registry boundaries, 13 outcome-by-date cases",
   "An off-by-one at a validity boundary changes the governing provision"],
  ["E — Corpus calibration", "Corpus marginals against NSS 77 and AgCensus",
   "An external check; the published figure is not under the project's control"],
  ["F — Reproducibility", "Re-run after the registry is extended with later law",
   "Any payload drift breaks byte-identity"]],
 [1.25, 2.1, 2.9], sizes=9.5)

# ====================== 8. SOFTWARE REQUIREMENTS ============================
PAGEBREAK()
H("[8]. SOFTWARE REQUIREMENTS:", before=0)
H("Functional Requirements", before=6, after=6)
TABLE(
 [["#", "Requirement", "Evidence", "State"],
  ["FR1", "Accept an application, the lender's decision and the ground given "
          "for a refusal", "KisanCert.audit(); POST /api/audit", "Done"],
  ["FR2", "Derive KCC eligibility, PSL entitlement, collateral-free status, "
          "subvention eligibility and effective rate",
   "kcc_psl.pl; 100% agreement on all four flags, n=1000", "Done"],
  ["FR3", "Identify the controlling provision and return its citation, date "
          "and legal weight", "Clause binding 100% (1000/1000); golden 22/22",
   "Done"],
  ["FR4", "Detect every breach that holds, including breaches alongside an "
          "approval", "violation/3; golden cases G02, G05, G17", "Done"],
  ["FR5", "Block a refusal resting on an impermissible ground, substitute the "
          "lawful outcome and escalate", "apply_gate; 56/56 protection", "Done"],
  ["FR6", "Issue a hash-chained, digitally signed certificate for every "
          "audited decision", "SHA-256 chain + Ed25519; 100/100 tamper "
          "detection", "Done"],
  ["FR7", "Verify a certificate and re-walk the ledger, reporting the first "
          "broken link", "verify_certificate, verify_chain; three-state "
          "verification", "Done"],
  ["FR8", "Expose audit, verify and ledger-verify through an interface usable "
          "by a caseworker", "FastAPI, browser console, 9 endpoints", "Done"]],
 [0.5, 2.3, 2.35, 0.6], sizes=9.5)

H("Non-Functional Requirements", before=10, after=6)
TABLE(
 [["#", "Requirement", "Evidence", "State"],
  ["NFR1", "Correctness — identical facts always yield the same controlling "
           "provision", "Deterministic derivation; Part F byte-identical", "Done"],
  ["NFR2", "Auditability — verification needs neither the lender's model nor "
           "its data", "verify.py takes a certificate and a 32-byte key", "Done"],
  ["NFR3", "Integrity — any alteration to a stored certificate is detectable",
   "100% detection across six mutated fields", "Done"],
  ["NFR4", "Traceability — every clause emitted resolves to a named instrument",
   "Automated test walks all clause identifiers", "Done"],
  ["NFR5", "Performance — a single audit completes within interactive time",
   "5.4 ms median, 6.0 ms p95, warm engine, 200 runs", "Done"],
  ["NFR6", "Maintainability — regulatory constants declared in one place",
   "Registry at the head of kcc_psl.pl; runtime-extensible", "Done"],
  ["NFR7", "Portability — open-source components on a standard workstation",
   "SWI-Prolog, XGBoost, scikit-learn, FastAPI, cryptography, poppler", "Done"]],
 [0.6, 2.3, 2.25, 0.6], sizes=9.5)

# ========================= 9. SYSTEM ARCHITECTURE ===========================
PAGEBREAK()
H("[9]. SYSTEM ARCHITECTURE:", before=0)
P("The architecture is a pipeline in which the statistical and symbolic "
  "components meet exactly once, at the gate, and in which the direction of "
  "that meeting is constrained. An application and the lender's decision enter "
  "at the left; a lawful outcome, a controlling provision and a signed "
  "certificate leave at the right.", align=J)
FIG(os.path.join(PROJ, "docs/diagrams/fig1_architecture.png"),
    "Fig. 9.1  System Architecture", width=6.2)
P("The risk model (L1) is deliberately ordinary. It stands in for the engine a "
  "lender already runs and is never permitted to decide a question of law; its "
  "only role in the compliance path is to supply a ground where the lender "
  "recorded none, and that case is marked inferred on the certificate. The "
  "symbolic engine (L2) consults the registry to determine which instruments "
  "governed on the decision date, derives entitlements and collects breaches. "
  "The gate (L3) reconciles. The certificate authority (L4) signs and chains. "
  "Verification (L5) is deliberately separable: it requires the certificate "
  "and a pinned 32-byte public key, nothing else, and it never takes its key "
  "from the certificate itself, so an ombudsman or auditor can check a record "
  "without the bank's cooperation.", align=J)
FIG(os.path.join(PROJ, "docs/diagrams/fig6_temporal.png"),
    "Fig. 9.2  Temporal resolution: the same facts judged under the law of two "
    "different dates", width=6.0)

# ============================= 10. UML ======================================
PAGEBREAK()
H("[10]. UML DIAGRAMS:", before=0)
H("10.1 Use Case Diagram", before=6, after=6)
P("Three actors interact with the system. The caseworker at a grievance desk "
  "audits a decision and inspects the registry; the farmer reads a certificate "
  "in plain language in one of five languages and verifies it by QR code; the "
  "ombudsman or auditor verifies a certificate against a pinned public key "
  "and re-walks the ledger.", align=J)
FIG(os.path.join(PROJ, "docs/diagrams/fig4_usecase.png"),
    "Fig. 10.1  Use Case Diagram", width=6.0)
H("10.2 Class Diagram", before=10, after=6)
FIG(os.path.join(PROJ, "docs/diagrams/fig5_class.png"),
    "Fig. 10.2  Class Diagram", width=6.2)
P("KisanCert is the façade: it owns a RiskModel, an EntitlementEngine wrapping "
  "the Prolog knowledge base, and a CertificateAuthority. AuditResult is the "
  "transfer object carrying the lawful outcome, the controlling clause, its "
  "citation and date, the list of violations and the derivation trace. "
  "Certificate verification is a free function rather than a method, precisely "
  "so that it can be performed by a party who does not instantiate the rest of "
  "the system.", align=J)
FIG(os.path.join(PROJ, "docs/diagrams/fig3_certificate.png"),
    "Fig. 10.3  Certificate structure and hash chain", width=5.8)
PAGEBREAK()
# =========================== 11. IMPLEMENTATION =============================
H("[11]. IMPLEMENTATION", before=0)
P("The system is implemented in approximately 10,700 lines of Python and "
  "Prolog, excluding generated artefacts. Implementation is complete against "
  "all fifteen requirements declared at Review 1; the figure below records "
  "what was built in each phase and the evidence for it.", align=J)

H("11.1. PROJECT PLAN", before=10, after=6)
TABLE(
 [["Phase", "Period", "Work", "Deliverable / evidence", "Status"],
  ["P1 Proposal and scoping", "Jul – Aug 2026",
   "Problem framing, literature survey, 15 requirements, architecture",
   "Review-1 document and deck", "Complete"],
  ["P2 Symbolic core", "Aug 2026",
   "Prolog rule base, 5 instruments, entitlement derivation, pyswip bridge",
   "kcc_psl.pl; 28 tests", "Complete"],
  ["P3 Gate and certificates", "Aug – Sep 2026",
   "One-directional gate, SHA-256 chain, Ed25519 signing, verification",
   "gating.py, certificate.py, verify.py; 63 tests", "Complete"],
  ["P4 Dated registry", "Sep 2026",
   "instrument/7 registry, in_force/2, supersession for all 7 rule families",
   "14 instruments; 66 temporal assertions", "Complete"],
  ["P5 Real data", "Sep 2026",
   "NSS 77 and AgCensus ingestion with checksum pinning; corpus calibration; "
   "German Credit benchmark",
   "9 extracted CSVs; Part E within 0.94 points", "Complete"],
  ["P6 Hardening", "Sep 2026",
   "Adversarial pass over inputs; key rotation and revocation; API auth, rate "
   "limiting, audit log",
   "Defects 11–19 fixed; 269 tests", "Complete"],
  ["P7 Interfaces", "Sep – Oct 2026",
   "Caseworker console; mobile-first farmer certificate in five languages; "
   "QR verification",
   "index.html, farmer.html", "Complete"],
  ["P8 Lender adapter (ML)", "Oct 2026",
   "Free-text reason classifier with abstention; harvest of 35 verbatim real "
   "refusal phrasings from SLBC and RBI sources",
   "reason_classifier.py; 345 tests", "Complete, negative result reported"],
  ["P9 Pre-review audit", "Oct 2026",
   "Shared-engine race, certificate-key forgery, concurrent ledger issuance, "
   "strict dates, fallback ground vocabulary, hostile-input hardening, factual "
   "corrections, property and boundary tests",
   "717 tests; 6 further defects fixed", "Complete"],
  ["P10 Field validation", "Not scheduled",
   "Validation against live lender decision records",
   "Requires institutional access — TRL 5", "Out of scope (declared)"]],
 [1.25, 0.95, 1.95, 1.65, 0.9], sizes=8.8)

H("11.2 SAMPLE CODE", before=12, after=6)
RICH([("(a) The one-directional gate. ", True),
      ("The safety property is visible in the control flow: there is no branch "
       "that returns a refusal where the lender approved.", False)], align=J)
CODE([
 "def apply_gate(bank_decision, lawful_decision, unlawful_denial, clause):",
 "    \"\"\"Reconcile the lender's decision with the lawful outcome.",
 "",
 "    One-directional by construction: a refusal may be stopped, an approval",
 "    may never be turned into a refusal.",
 "    \"\"\"",
 "    if bank_decision == 'approve':",
 "        return GateResult('approve', gated=False,          # untouchable",
 "                          rationale='Lender approved; the auditor does not",
 "                                     disturb an approval.')",
 "    if unlawful_denial:",
 "        return GateResult('mandatory_review', gated=True,",
 "                          rationale=f'Ground impermissible under {clause}.')",
 "    return GateResult('deny', gated=False,",
 "                      rationale='Refusal rests on a permitted ground.')",
])
RICH([("(b) Ground resolution, with the classifier strictly subordinate. ", True),
      ("A recorded reason code always wins; the classifier is consulted only "
       "for text the exact-string map does not recognise, and only where it "
       "clears its confidence floor.", False)], align=J)
CODE([
 "if deny_reason_code:",
 "    code = str(deny_reason_code).strip().lower()",
 "    if code in REASON_CODE_MAP or code in KNOWN_GROUNDS:",
 "        return REASON_CODE_MAP.get(code, code), 'recorded_reason_code', False",
 "    if classifier is not None:",
 "        verdict = classifier.classify(str(deny_reason_code))",
 "        if verdict.ground is not None:          # cleared the floor",
 "            return verdict.ground, 'classified_from_text', True",
 "    return code, 'recorded_reason_code', False  # abstained: unchanged",
 "if model_top_driver:",
 "    return model_top_driver, 'model_attribution', True",
 "return None, 'none', False",
])
RICH([("(c) A violation rule bound to a dated instrument. ", True),
      ("The rule names a clause family; the registry decides which circular "
       "governed on the day.", False)], align=J)
CODE([
 "% Collateral demanded at or below the ceiling in force on the date.",
 "violation(F, Clause, 'Collateral demanded on an agricultural loan at or",
 "                      below the collateral-free ceiling') :-",
 "    collateral_demanded(F, 1),",
 "    decision_date(F, Date),",
 "    collateral_free_ceiling(Date, Ceil),",
 "    loan_amount(F, Amt), Amt =< Ceil,",
 "    active_clause(collateral_breach, Date, Clause).",
])

H("11.3 TESTING STRATEGIES", before=16, after=6)
P("Testing is organised in thirteen layers, and the project deliberately reports "
  "the weakest evidence as weak. Agreement between two implementations of one "
  "reading is a consistency check, not validation; the cases written by hand "
  "from circular text are where the engine can actually be shown wrong.",
  align=J)
TABLE(
 [["Layer", "Method", "Scale", "Result"],
  ["Unit and regression", "pytest over every module, one regression test per "
   "fixed defect", "717 tests", "717 passed, 1 opt-in skipped"],
  ["Independent golden cases", "Expected outcomes written by hand from "
   "instrument text before running the engine", "22 cases", "22 / 22"],
  ["Corpus consistency", "Prolog engine against an independent Python mirror",
   "n = 1000", "100% on all nine core measures"],
  ["Certificate integrity", "Systematic mutation of every payload and "
   "envelope field by a party without the key", "100 mutations",
   "100% detected (by construction)"],
  ["Temporal correctness", "Governing clause at every registry boundary; "
   "outcome by date", "53 + 13", "53/53 and 13/13"],
  ["Calibration", "Corpus marginals against NSS 77 and Agriculture Census",
   "6 marginals", "max deviation 0.94 points"],
  ["Reproducibility", "Re-run after extending the registry with later law",
   "5 assessments", "5/5 byte-identical"],
  ["Adversarial", "Prolog injection, malformed dates, malformed certificates, "
   "a certificate signed with the attacker's own key",
   "4 classes", "No forged outcome; defects 15–17 fixed; self-keyed forgery "
   "is UNVERIFIED"],
  ["Concurrency", "16 threads x 300 audits over two contrasting applications; "
   "320 concurrent HTTP audits on the live API", "5,120 audits",
   "Identical to sequential; ledger chain valid"],
  ["Property-based", "Hypothesis over random applications, decisions and "
   "dates: no approval becomes a refusal, one controlling clause, date shift in a "
   "validity window invisible", "5 properties",
   "Hold; the original gate bug is found"],
  ["Exhaustive grid", "Every combination of a boundary-value abstraction, in "
   "SWI-Prolog's plunit, plus check/0", "537,600 cases",
   "Exactly one controlling clause in each"],
  ["Boundary mutants", "Probes on both sides of every threshold and registry "
   "edge; each mutant of the rule base must change one", "107 probes, 33 "
   "mutants", "All 33 mutants killed"],
  ["Real reported cases", "8 fact patterns reconstructed from named incidents",
   "8 cases", "6 addressed, 2 documented gaps, 0 unexpected misses"]],
 [1.3, 2.25, 0.95, 1.65], sizes=9.3)

RICH([("The most instructive test outcome was a failure. ", True),
      ("Defect 16: dates are compared as text, which is correct for ISO "
       "format. A decision date written 01/09/2026 — the ordinary Indian "
       "format — sorted before every instrument in the registry. No law was in "
       "force, no protection applied, and a tenant farmer refused for having "
       "no land title was left refused. The system raised no error; it "
       "silently produced the wrong answer on the exact case it exists to "
       "catch. Non-ISO dates are now rejected, and twenty-six tests cover the "
       "behaviour. Four of the nineteen defects shared this shape: a silent "
       "fallback where there should have been a refusal.", False)], align=J)

H("11.4 SAMPLE SCREEN SHOTS", before=12, after=6)
FIG(os.path.join(SHOTS, "shot1_console.png"),
    "Fig. 11.1  Caseworker console. A tenant farmer in Bihar with no land in "
    "his own name is refused on the ground 'no_land_title'. The refusal is "
    "stopped before issuance under KCC-MC/4, and two further breaches are "
    "detected: collateral demanded below the ceiling, and interest charged "
    "above the concessional rate.", width=6.1)
PAGEBREAK()
FIG(os.path.join(SHOTS, "shot3_registry_2018.png"),
    "Fig. 11.2  The instrument registry as at 1 January 2018. Only four of "
    "the fourteen instruments were in force and no KCC eligibility rule "
    "existed yet; the system says so rather than borrowing a rule that did "
    "not govern.", width=6.1)
FIG(os.path.join(SHOTS, "shot2_farmer_tamil_3col.png"),
    "Fig. 11.3  The farmer's certificate, rendered in Tamil on a phone-width "
    "viewport. The citation KCC-MC/4 is deliberately left in English because a "
    "translated circular number is useless to the officer who must look it "
    "up, and an amber notice states that the translation has not been checked "
    "by a native speaker. The single tall page is shown here as three "
    "columns read left to right.", width=6.1)
PAGEBREAK()
# ============================== 12. SUMMARY =================================
H("[12]. SUMMARY:", before=0)
P("KisanCert audits an individual agricultural-credit decision against the "
  "Reserve Bank of India instruments in force on the day that decision was "
  "taken, and issues a signed, hash-chained certificate that names the "
  "controlling provision and can be checked by a third party who holds the "
  "issuer's public key but neither the lender's model nor its data. All "
  "eight functional and all seven "
  "non-functional requirements declared at Review 1 are implemented and "
  "evidenced.", align=J)
TABLE(
 [["Evidence", "Review 1", "Review 2", "Now"],
  ["Automated tests", "28", "63", "717"],
  ["Independent golden cases", "12", "22", "22"],
  ["Instruments encoded", "5", "10", "14"],
  ["Rule families with a supersession chain", "0", "5 of 7", "7 of 7"],
  ["Temporal assertions", "0", "8", "66"],
  ["Defects found and fixed", "—", "10", "19 (+4)"],
  ["Evaluation tracks", "2", "4", "6"]],
 [3.0, 1.0, 1.0, 1.1], sizes=10)

H("Completion assessment", before=12, after=6)
TABLE(
 [["Scope area", "Weight", "Done", "Note"],
  ["L1 risk model", "10%", "100%",
   "Deliberately ordinary; benchmarked on real outcomes (AUC 0.82 on one "
   "split, about 0.78 over 100 splits)"],
  ["L2 symbolic engine and registry", "25%", "100%",
   "14 instruments, 7 of 7 families chained, runtime-extensible"],
  ["L3 binding and gate", "15%", "100%", "One-directional; checked over the corpus and by property tests"],
  ["L4 certificate ledger", "15%", "100%", "Dated key registry, rotation, revocation"],
  ["L5 verification", "10%", "100%", "Three-state, pinned-key, chain-aware"],
  ["L6 API and interfaces", "10%", "100%",
   "Auth, rate limiting, audit log; two readers, five languages"],
  ["Evaluation harness", "15%", "100%", "Six tracks; corpus calibrated to 58,035 households"],
  ["Overall", "100%", "100%", "Software scope complete; field validation declared out of scope"]],
 [2.2, 0.75, 0.65, 2.5], sizes=9.5)

H("Limitations, stated rather than concealed", before=12, after=6)
P("Three gaps are documented and are not patched over. Tamil Nadu has no "
  "standing direction equivalent to Karnataka's, so none was invented. A "
  "cooperative society's demand for a no-objection certificate is not a "
  "reason at all, so a reason-based auditor cannot see it — a limit of the "
  "approach rather than a missing rule. And kcc_registered is accepted as a "
  "ground but no violation rule tests it, so a priority-sector-entitled "
  "farmer refused purely for not holding a KCC is left refused; no rule was "
  "written because no instrument text in hand settles the question, and the "
  "behaviour is pinned by a test instead.", align=J)
P("There is also a limit on the whole approach that no amount of engineering "
  "removes. The auditor checks the ground the lender records, not the ground "
  "the lender acted on. A lender determined to refuse unlawfully can record a "
  "permitted reason code. A partial mitigation reports whether the recorded "
  "ground is borne out by the applicant's own file, and the certificate says "
  "when it is not, but this is a mitigation and is described as one.", align=J)
P("A pre-review audit on 14 October 2026 added three limits that are stated "
  "here. The ledger is tamper-evident against anyone who cannot re-sign it, "
  "but the key holder could truncate it or re-issue a record, which only "
  "third-party copies or an externally anchored head would reveal; neither "
  "exists yet. The German Credit AUC of 0.82 is one 75/25 split of a 1970s "
  "German bank's files; averaged over 100 random splits it is about 0.78, and "
  "it says nothing about Indian farm lending. And where the lender records no "
  "reason, the model-attribution fallback named a feature (landholding_acres) "
  "that the rule base does not test (landholding), so it could not trigger the "
  "tenant-farmer rule: none of 118 landholding refusals in the corpus was "
  "named landholding. The two names are now aligned and tested; the fallback "
  "names landholding for 8 of the 118, is still a last resort, and is marked "
  "inferred on the certificate.", align=J)
P("Finally, the machine-learning extension added in the last phase produced a "
  "negative result that is reported as such. A classifier reads a ground from "
  "a bank's free text, and it demonstrably works — a refusal worded "
  "'Applicant could not furnish land ownership documents' now triggers "
  "KCC-MC/4 where it previously passed through untested. But when thirty-five "
  "real refusal phrasings were harvested from State Level Bankers' Committee "
  "agendas and RBI reports and machine-checked to appear verbatim in the "
  "fetched page, they forced the safe confidence floor from 0.93 to 0.99. At "
  "that floor the classifier ranks the correct ground first in 31 of 35 cases "
  "but acts on only 1 of 17. It is safe and nearly silent. The floor was not "
  "lowered to improve the figure.", align=J)

H("Next steps", before=12, after=6)
NUMLIST([
 "A second reader to write expected outcomes for a sample of golden cases "
 "directly from circular text, so that the reading of the law is not the work "
 "of one person.",
 "Verification of the four non-English renderings by native speakers, which "
 "would allow the unverified-translation notice to be withdrawn honestly.",
 "An externally anchored ledger head (a signed checkpoint with an RFC 3161 "
 "timestamp) and RFC 8785 canonical JSON, so that truncation is detectable "
 "and verification does not depend on Python.",
 "A lender adapter mapping one bank's adverse-action code set onto the ground "
 "vocabulary, and anonymised live decision records for field validation — the "
 "defined step from TRL 4 to TRL 5.",
])

PAGEBREAK()
# ============================== REFERENCES ==================================
H("REFERENCES:", before=0)
refs = [
 "Sergot, M. J., Sadri, F., Kowalski, R. A., Kriwaczek, F., Hammond, P., and "
 "Cory, H. T., “The British Nationality Act as a Logic Program,” "
 "Communications of the ACM, vol. 29, no. 5, pp. 370–386, 1986.",

 "Bench-Capon, T., Araszkiewicz, M., Ashley, K., et al., “A History of AI "
 "and Law in 50 Papers: 25 Years of the International Conference on AI and "
 "Law,” Artificial Intelligence and Law, vol. 20, pp. 215–319, 2012.",

 "Palmirani, M., and Vitali, F., “Akoma-Ntoso for Legal Documents,” "
 "in Legislative XML for the Semantic Web, Springer, 2011.",

 "Hoekstra, R., Breuker, J., Di Bello, M., and Boer, A., “The LKIF Core "
 "Ontology of Basic Legal Concepts,” in Proceedings of the Workshop on "
 "Legal Ontologies and Artificial Intelligence Techniques (LOAIT), CEUR Workshop Proceedings vol. 321, pp. 43–63, 2007.",

 "Governatori, G., and Rotolo, A., “A Conceptually Rich Model of Business "
 "Process Compliance,” in Proceedings of the 7th Asia-Pacific Conference "
 "on Conceptual Modelling (APCCM), CRPIT vol. 110, pp. 3–12, Australian Computer Society, 2010.",

 "Hashmi, M., Governatori, G., Lam, H.-P., and Wynn, M. T., “Are We Done "
 "with Business Process Compliance: State of the Art and Challenges "
 "Ahead,” Knowledge and Information Systems, vol. 57, pp. 79–133, "
 "2018.",

 "Besold, T. R., d’Avila Garcez, A., Bader, S., et al., "
 "“Neural-Symbolic Learning and Reasoning: A Survey and "
 "Interpretation,” arXiv:1711.03902, 2017.",

 "d’Avila Garcez, A., and Lamb, L. C., “Neurosymbolic AI: The 3rd "
 "Wave,” Artificial Intelligence Review, vol. 56, no. 11, pp. 12387–12406, "
 "2023.",

 "Ribeiro, M. T., Singh, S., and Guestrin, C., “‘Why Should I Trust "
 "You?’: Explaining the Predictions of Any Classifier,” in "
 "Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge "
 "Discovery and Data Mining (KDD), pp. 1135–1144, 2016.",

 "Lundberg, S. M., and Lee, S.-I., “A Unified Approach to Interpreting "
 "Model Predictions,” in Advances in Neural Information Processing "
 "Systems (NeurIPS) 30, 2017.",

 "Rudin, C., “Stop Explaining Black Box Machine Learning Models for High "
 "Stakes Decisions and Use Interpretable Models Instead,” Nature Machine "
 "Intelligence, vol. 1, no. 5, pp. 206–215, 2019.",

 "Doshi-Velez, F., and Kim, B., “Towards a Rigorous Science of "
 "Interpretable Machine Learning,” arXiv:1702.08608, 2017.",

 "Barocas, S., and Selbst, A. D., “Big Data’s Disparate Impact,” "
 "California Law Review, vol. 104, pp. 671–732, 2016.",

 "Burrell, J., “How the Machine ‘Thinks’: Understanding Opacity "
 "in Machine Learning Algorithms,” Big Data & Society, vol. 3, no. 1, "
 "2016.",

 "Goodman, B., and Flaxman, S., “European Union Regulations on "
 "Algorithmic Decision-Making and a ‘Right to Explanation’,” AI "
 "Magazine, vol. 38, no. 3, pp. 50–57, 2017.",

 "Wachter, S., Mittelstadt, B., and Russell, C., “Counterfactual "
 "Explanations Without Opening the Black Box: Automated Decisions and the "
 "GDPR,” Harvard Journal of Law & Technology, vol. 31, no. 2, "
 "pp. 841–887, 2018.",

 "Chen, T., and Guestrin, C., “XGBoost: A Scalable Tree Boosting "
 "System,” in Proceedings of the 22nd ACM SIGKDD International Conference "
 "on Knowledge Discovery and Data Mining (KDD), pp. 785–794, 2016.",

 "Reserve Bank of India, Report of the Internal Working Group to Review "
 "Agricultural Credit, Mumbai, September 2019.",

 "National Statistical Office, Situation Assessment of Agricultural Households "
 "and Land and Livestock Holdings of Households in Rural India, 2019, NSS 77th "
 "Round, Report No. 587, Ministry of Statistics and Programme Implementation, "
 "Government of India, 2021.",

 "Ministry of Agriculture and Farmers Welfare, Agriculture Census 2015-16: All "
 "India Report on Number and Area of Operational Holdings, Government of "
 "India, 2019.",

 "Reserve Bank of India, Master Circular — Kisan Credit Card (KCC) "
 "Scheme, RBI/2018-19/10, FIDD.CO.FSD.BC.No.6/05.05.010/2018-19, 2018.",

 "Reserve Bank of India, Master Directions — Priority Sector Lending "
 "(PSL) Targets and Classification, FIDD.CO.Plan.BC.5/04.09.01/2020-21, "
 "as updated.",
]
# 2 pt, not 4: at 4 the last two-line entry spilled alone onto a 24th page when the
# document is rendered by LibreOffice on macOS (the Linux render fits in 23).
for i, r in enumerate(refs, 1):
    p = d.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Inches(0.35)
    p.paragraph_format.first_line_indent = Inches(-0.35)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    _run(p, f"[{i}]  ", bold=True, size=10)
    _run(p, r, size=10)

fix_footer()
from ooxml_tidy import tidy
tidy(d)                      # the template's border is re-stated, and property order made Word-safe
d.save(OUT)
print("saved:", OUT)
