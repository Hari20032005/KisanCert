# -*- coding: utf-8 -*-
"""Final project report, built to the MTECH_SE template's page specification.

  Margins      left 1.5in, right/top/bottom 1in
  Body         Times New Roman 12pt, justified, 1.5 line spacing
  Chapter head 14pt, CAPS, bold
  Sub head     12pt, no caps
  Paragraphs   a chapter's first paragraph is flush; the rest take one tab
  Figures      centred, caption below, Title Case, TNR 10pt, "Fig. 2.4 ..."
  Tables       caption above, Title Case, TNR 10pt, "Table 6.1 ..."
  Page numbers roman through the front matter, arabic from Chapter 1
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PROJ, "docs", "SWE3004_Final_Report_KisanCert_22MIS0340.docx")
DIAG = os.path.join(PROJ, "docs", "diagrams")
SHOT = os.path.join(PROJ, "docs", "review2_figures")
CHART = os.path.join(PROJ, "docs", "report_figures")

FONT = "Times New Roman"
BODY = 12
INK = RGBColor(0, 0, 0)

d = Document()

# ------------------------------------------------------------------ page set
for s in d.sections:
    s.page_width, s.page_height = Inches(8.27), Inches(11.69)   # A4
    s.left_margin = Inches(1.5)
    s.right_margin = Inches(1.0)
    s.top_margin = Inches(1.0)
    s.bottom_margin = Inches(1.0)

normal = d.styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(BODY)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
pf = normal.paragraph_format
pf.line_spacing = 1.5
pf.space_after = Pt(0)
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

FIG_N, TAB_N = {}, {}
FIGURES, TABLES = [], []          # for the lists in the front matter


def _run(p, text, *, bold=False, italic=False, size=BODY, font=FONT,
         caps=False, color=INK, underline=False):
    r = p.add_run(text.upper() if caps else text)
    r.bold, r.italic, r.underline = bold, italic, underline
    r.font.size = Pt(size)
    r.font.name = font
    r.font.color.rgb = color
    rPr = r._element.get_or_add_rPr()
    rf = rPr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rPr.append(rf)
    rf.set(qn("w:eastAsia"), font)
    return r


def P(text="", *, bold=False, italic=False, size=BODY, align=None, indent=False,
      space_before=0, space_after=0, line=1.5, caps=False, keep=False,
      left=0.0, hanging=None, font=FONT):
    p = d.add_paragraph()
    f = p.paragraph_format
    f.line_spacing = line
    f.space_before = Pt(space_before)
    f.space_after = Pt(space_after)
    f.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent:
        f.first_line_indent = Inches(0.5)          # one tab
    if left:
        f.left_indent = Inches(left)
    if hanging is not None:
        f.left_indent = Inches(left + hanging)
        f.first_line_indent = Inches(-hanging)
    if keep:
        f.keep_with_next = True
    if text:
        _run(p, text, bold=bold, italic=italic, size=size, caps=caps, font=font)
    return p


def RICH(parts, *, indent=False, align=None, space_before=0, space_after=0,
         left=0.0, hanging=None, size=BODY, line=1.5):
    p = d.add_paragraph()
    f = p.paragraph_format
    f.line_spacing = line
    f.space_before = Pt(space_before); f.space_after = Pt(space_after)
    f.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent:
        f.first_line_indent = Inches(0.5)
    if left:
        f.left_indent = Inches(left)
    if hanging is not None:
        f.left_indent = Inches(left + hanging)
        f.first_line_indent = Inches(-hanging)
    for t in parts:
        _run(p, t[0], bold=t[1], italic=(t[2] if len(t) > 2 else False), size=size)
    return p


def CHAPTER(num, title):
    """14pt, CAPS, bold, centred, on a new page."""
    if num != 1:
        PAGEBREAK()
    P(f"CHAPTER {num}", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER,
      caps=True, space_after=6, keep=True)
    P(title, bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, caps=True,
      space_after=18, keep=True)
    FIG_N[num] = 0
    TAB_N[num] = 0
    return num


def H(text, *, size=BODY, before=14, after=6):
    """Sub heading: 12pt, no caps, bold, left."""
    return P(text, bold=True, size=size, align=WD_ALIGN_PARAGRAPH.LEFT,
             space_before=before, space_after=after, keep=True)


def BULLETS(items, *, left=0.3):
    """The template asks for a bullet glyph rather than numbering."""
    for it in items:
        parts = it if isinstance(it, list) else [(it, False)]
        RICH([("▪ ", False)] + parts, left=left, hanging=0.28,
             space_after=4)


def NUMBERED(items, *, left=0.3):
    for i, it in enumerate(items, 1):
        parts = it if isinstance(it, list) else [(it, False)]
        RICH([(f"{i}. ", False)] + parts, left=left, hanging=0.33,
             space_after=4)


def FIG(chapter, path, caption, width=5.6):
    FIG_N[chapter] = FIG_N.get(chapter, 0) + 1
    tag = f"Fig. {chapter}.{FIG_N[chapter]}"
    if not os.path.exists(path):
        P(f"[missing figure: {os.path.basename(path)}]", italic=True)
        return tag
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Inches(width))
    cap = P(f"{tag} {caption}", size=10, align=WD_ALIGN_PARAGRAPH.CENTER,
            space_after=12, line=1.0)
    FIGURES.append((f"{chapter}.{FIG_N[chapter]}", caption))
    return tag


def borders(table):
    el = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "0"); e.set(qn("w:color"), "auto")
        el.append(e)
    table._tbl.tblPr.append(el)


def TABLE(chapter, caption, rows, widths, *, size=10.5, header=True):
    TAB_N[chapter] = TAB_N.get(chapter, 0) + 1
    tag = f"Table {chapter}.{TAB_N[chapter]}"
    P(f"{tag} {caption}", size=10, align=WD_ALIGN_PARAGRAPH.CENTER,
      space_before=10, space_after=4, line=1.0, keep=True)
    t = d.add_table(rows=len(rows), cols=len(rows[0]))
    borders(t)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed")
    t._tbl.tblPr.append(lay)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            c = t.cell(ri, ci)
            c.text = ""
            c.margin_left = Inches(0.07); c.margin_right = Inches(0.06)
            c.margin_top = Inches(0.04); c.margin_bottom = Inches(0.04)
            pp = c.paragraphs[0]
            pp.paragraph_format.line_spacing = 1.0
            pp.paragraph_format.space_after = Pt(0)
            pp.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _run(pp, str(val), bold=(header and ri == 0), size=size)
        t.rows[ri]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    for ci, w in enumerate(widths):
        t.columns[ci].width = Inches(w)
        for r in t.rows:
            r.cells[ci].width = Inches(w)
    P("", space_after=8, line=1.0)
    TABLES.append((f"{chapter}.{TAB_N[chapter]}", caption))
    return tag


def PAGEBREAK():
    d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def _field(p, instr):
    r = p.add_run()
    fc1 = OxmlElement("w:fldChar"); fc1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve")
    it.text = instr
    fc2 = OxmlElement("w:fldChar"); fc2.set(qn("w:fldCharType"), "separate")
    tx = OxmlElement("w:t"); tx.text = "1"
    fc3 = OxmlElement("w:fldChar"); fc3.set(qn("w:fldCharType"), "end")
    for e in (fc1, it, fc2, tx, fc3):
        r._element.append(e)
    r.font.name = FONT; r.font.size = Pt(BODY)
    return r


def page_numbers(section, fmt, start=None):
    """fmt: 'lowerRoman' or 'decimal'."""
    sectPr = section._sectPr
    old = sectPr.find(qn("w:pgNumType"))
    if old is not None:
        sectPr.remove(old)
    el = OxmlElement("w:pgNumType")
    el.set(qn("w:fmt"), fmt)
    if start is not None:
        el.set(qn("w:start"), str(start))
    sectPr.append(el)
    f = section.footer
    f.is_linked_to_previous = False
    p = f.paragraphs[0] if f.paragraphs else f.add_paragraph()
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.0
    _field(p, " PAGE ")


def CODE(lines, *, size=9, caption=None, chapter=None):
    """A listing. Monospace, boxed, kept together where it will fit."""
    if caption and chapter:
        TAB_N[chapter] = TAB_N.get(chapter, 0) + 1
        P(f"Listing {chapter}.{TAB_N[chapter]} {caption}", size=10,
          align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10, space_after=4,
          line=1.0, keep=True)
    t = d.add_table(rows=1, cols=1)
    borders(t)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0)
    c.text = ""
    c.margin_left = Inches(0.1); c.margin_right = Inches(0.08)
    c.margin_top = Inches(0.06); c.margin_bottom = Inches(0.06)
    for i, ln in enumerate(lines):
        p = c.paragraphs[0] if i == 0 else c.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _run(p, ln if ln else " ", size=size, font="Consolas")
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    t.columns[0].width = Inches(5.6)
    t.rows[0].cells[0].width = Inches(5.6)
    P("", space_after=8, line=1.0)
