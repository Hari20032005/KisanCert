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
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = (os.environ.get("KC_REPORT_OUT")
       or os.path.join(PROJ, "docs", "SWE3004_Final_Report_KisanCert_22MIS0340.docx"))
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
LST_N = {}                        # listings are numbered apart from tables
TOC = []                          # (level, number, title, bookmark): chapters and N.M sections
EQ_N, EQ_TAGS = {}, {}            # equations: per-chapter counter, and key -> "Eqn. n.n"

# Page numbers for the Contents and the two lists come from a pagination pass:
# docs/paginate_report.py renders the report, reads the page each bookmark landed on and
# writes this file; the next build reads it back. With no file the numbers read 0.
PAGES_FILE = (os.environ.get("KC_REPORT_PAGES")
              or os.path.join(PROJ, "docs", "report_pages.json"))
try:
    with open(PAGES_FILE, encoding="utf-8") as _fh:
        PAGES = json.load(_fh)
except (OSError, ValueError):
    PAGES = {}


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


def _runs(p, text, **kw):
    """Like _run, but _{x} and ^{x} in the text become real subscript and superscript runs."""
    last = None
    for chunk in re.split(r"([_^]\{[^}]*\})", text):
        if not chunk:
            continue
        if chunk[0] in "_^" and chunk[1:2] == "{":
            last = _run(p, chunk[2:-1], **kw)
            if chunk[0] == "_":
                last.font.subscript = True
            else:
                last.font.superscript = True
        else:
            last = _run(p, chunk, **kw)
    return last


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
        _runs(p, text, bold=bold, italic=italic, size=size, caps=caps, font=font)
    return p


_BM_ID = [0]


def BM(p, name):
    """Bookmark a paragraph, so that a PAGEREF field (and the paginator) can find it.
    Names carry no underscore: LibreOffice escapes it in the PDF destinations it exports."""
    _BM_ID[0] += 1
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(_BM_ID[0])); start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(_BM_ID[0]))
    pPr = p._p.pPr
    if pPr is not None:
        pPr.addnext(start)
    else:
        p._p.insert(0, start)
    p._p.append(end)
    return p


def PAGEREF(p, bookmark, *, bold=False, size=BODY):
    """The page a bookmark is on, as a real field: Word refreshes it with F9. The cached
    text is what the pagination pass measured, so the document reads correctly unrefreshed.
    Only for arabic pages: LibreOffice shows a roman-numbered page's reference in arabic."""
    def piece(child):
        r = p.add_run()
        r.bold = bold; r.font.size = Pt(size); r.font.name = FONT
        r._element.append(child)
    begin = OxmlElement("w:fldChar"); begin.set(qn("w:fldCharType"), "begin")
    piece(begin)
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = f" PAGEREF {bookmark} \\h "
    piece(instr)
    sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate")
    piece(sep)
    shown = OxmlElement("w:t"); shown.text = str(PAGES.get(bookmark, "0"))
    piece(shown)
    end = OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"), "end")
    piece(end)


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
        _runs(p, t[0], bold=t[1], italic=(t[2] if len(t) > 2 else False), size=size)
    return p


def CHAPTER(num, title):
    """14pt, CAPS, bold, centred, on a new page. The new page is a paragraph property, not
    an empty paragraph holding a break: that can itself spill onto a page of its own."""
    head = P(f"CHAPTER {num}", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER,
             caps=True, space_after=6, keep=True)
    if num != 1:
        head.paragraph_format.page_break_before = True
    BM(head, f"tocch{num}")
    TOC.append((1, str(num), title, f"tocch{num}"))
    P(title, bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, caps=True,
      space_after=18, keep=True)
    FIG_N[num] = 0
    TAB_N[num] = 0
    return num


def H(text, *, size=BODY, before=14, after=6):
    """Sub heading: 12pt, no caps, bold, left. A two-level number (5.4) goes in the Contents."""
    p = P(text, bold=True, size=size, align=WD_ALIGN_PARAGRAPH.LEFT,
          space_before=before, space_after=after, keep=True)
    m = re.match(r"^(\d+\.\d+)  (\S.*)$", text)
    if m:
        name = "tocs" + m.group(1).replace(".", "x")
        BM(p, name)
        TOC.append((2, m.group(1), m.group(2), name))
    return p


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
    BM(cap, f"fig{chapter}x{FIG_N[chapter]}")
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
    BM(P(f"{tag} {caption}", size=10, align=WD_ALIGN_PARAGRAPH.CENTER,
         space_before=10, space_after=4, line=1.0, keep=True),
       f"tab{chapter}x{TAB_N[chapter]}")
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
        LST_N[chapter] = LST_N.get(chapter, 0) + 1
        P(f"Listing {chapter}.{LST_N[chapter]} {caption}", size=10,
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


# ------------------------------------------------------------------ equations
# Word's own equation format (OMML), so the equations are editable in Word's equation
# editor. Each is numbered at the right margin and cited in the text as "Eqn. 3.1".
def _mel(tag, *children, **attrs):
    el = OxmlElement("m:" + tag)
    for k, v in attrs.items():
        el.set(qn("m:" + k), v)
    for c in children:
        el.append(c)
    return el


def MR(text, plain=False):
    """A run of math text; plain=True is upright (names, operators), else italic (variables)."""
    r = _mel("r")
    if plain:
        r.append(_mel("rPr", _mel("nor")))
    wr = OxmlElement("w:rPr")
    rf = OxmlElement("w:rFonts")
    rf.set(qn("w:ascii"), "Cambria Math"); rf.set(qn("w:hAnsi"), "Cambria Math")
    wr.append(rf)
    r.append(wr)
    t = _mel("t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    r.append(t)
    return r


def MSUB(base, sub):
    return _mel("sSub", _mel("e", *base), _mel("sub", *sub))


def MSUP(base, sup):
    return _mel("sSup", _mel("e", *base), _mel("sup", *sup))


def MPAREN(*inner):
    return _mel("d", _mel("e", *inner))


def MLIMLOW(base, lim):
    return _mel("limLow", _mel("e", *base), _mel("lim", *lim))


def MHAT(*inner):
    return _mel("acc", _mel("accPr", _mel("chr", val="̂")), _mel("e", *inner))


def EQN(chapter, key, *parts):
    """A numbered display equation. Returns the tag the text cites ("Eqn. 3.1")."""
    EQ_N[chapter] = EQ_N.get(chapter, 0) + 1
    num = f"{chapter}.{EQ_N[chapter]}"
    EQ_TAGS[key] = f"Eqn. {num}"
    p = d.add_paragraph()
    f = p.paragraph_format
    f.line_spacing = 1.0
    f.space_before = Pt(6); f.space_after = Pt(10)
    f.alignment = WD_ALIGN_PARAGRAPH.LEFT
    f.keep_together = True
    f.tab_stops.add_tab_stop(Inches(2.885), WD_TAB_ALIGNMENT.CENTER)
    f.tab_stops.add_tab_stop(Inches(5.77), WD_TAB_ALIGNMENT.RIGHT)
    _run(p, "\t")
    p._p.append(_mel("oMath", *parts))
    _run(p, f"\t({num})")
    return EQ_TAGS[key]


def SYMRUNS(p, text, *, bold=False):
    _runs(p, text, bold=bold)
