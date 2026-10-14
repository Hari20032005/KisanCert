# -*- coding: utf-8 -*-
"""Fill the IDF-B template in place, so the header, page size, margins and the
document-control tables stay exactly as the IPR cell issued them."""
import copy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import idf_b_content as C

TPL = "/Users/hariharansundaramoorthy/Downloads/Invention_Disclosure_Format_B-3.docx"
PROJ = "/Users/hariharansundaramoorthy/Documents/my projects/kisancert"
OUT = os.path.join(PROJ, "docs", "IDF-B_KisanCert_22MIS0340_v2.docx")

FONT, SZ = "Arial", 11
INK = RGBColor(0x1A, 0x1A, 0x1A)

d = Document(TPL)
body = d.element.body

# The issued form carries a 0.19in bottom margin and 0.39in right margin, so
# filled text runs to the edge of the sheet and reads as crammed. Widen both.
# The header sits on its own offset and is unaffected.
for _sec in d.sections:
    _sec.bottom_margin = Inches(0.85)
    _sec.right_margin = Inches(0.90)
    _sec.left_margin = Inches(0.95)

def runfmt(r, *, bold=False, italic=False, size=SZ, font=FONT, color=INK):
    r.bold, r.italic = bold, italic
    r.font.size = Pt(size); r.font.name = font; r.font.color.rgb = color
    rpr = r._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.append(rf)
    rf.set(qn("w:eastAsia"), font)

def new_para(after, text="", *, bold=False, italic=False, size=SZ,
             align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=11, indent=0.0,
             hanging=None):
    """Build a fresh <w:p> and insert it after `after`.

    `after` may be a paragraph or a table element, so the paragraph is created
    from scratch rather than cloned.
    """
    from docx.text.paragraph import Paragraph
    p = OxmlElement("w:p")
    after.addnext(p)
    para = Paragraph(p, d._body)
    pf = para.paragraph_format
    pf.space_after = Pt(space_after); pf.space_before = Pt(0)
    pf.line_spacing = 1.45
    para.alignment = align
    if hanging is not None:
        pf.left_indent = Inches(indent + hanging)
        pf.first_line_indent = Inches(-hanging)
    elif indent:
        pf.left_indent = Inches(indent)
    if text:
        runfmt(para.add_run(text), bold=bold, italic=italic, size=size)
    return p, para


def borders(table):
    el = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "0"); e.set(qn("w:color"), "auto")
        el.append(e)
    table._tbl.tblPr.append(el)

def shade(cell, fill):
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(sh)

def new_table(after, rows, widths, *, size=9.5, header=True):
    t = d.add_table(rows=len(rows), cols=len(rows[0]))
    borders(t)
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    t.autofit = False
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed")
    t._tbl.tblPr.append(lay)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            c = t.cell(ri, ci)
            c.text = ""
            c.margin_left = Inches(0.11); c.margin_right = Inches(0.10)
            c.margin_top = Inches(0.07); c.margin_bottom = Inches(0.07)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.25
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            runfmt(p.add_run(str(val)), bold=(header and ri == 0), size=size)
    for ci, w in enumerate(widths):
        t.columns[ci].width = Inches(w)
        for r in t.rows:
            r.cells[ci].width = Inches(w)
    for _r in t.rows:                       # never split a row across pages
        _trPr = _r._tr.get_or_add_trPr()
        _trPr.append(OxmlElement("w:cantSplit"))
    after.addnext(t._tbl)
    # a table that butts straight into the next paragraph reads as crowded
    gap, _g = new_para(t._tbl, "", size=5, space_after=0)
    return gap

def add_picture_after(after, path, caption, width_in):
    el, para = new_para(after, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    para.add_run().add_picture(path, width=Inches(width_in))
    el2, _ = new_para(el, caption, size=8.2, italic=True,
                      align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
    return el2

# ---- locate each heading and the blank filler that follows it --------------
paras = d.paragraphs
def find(prefix):
    for i, p in enumerate(paras):
        if p.text.strip().startswith(prefix):
            return i
    raise KeyError(prefix)

HEADINGS = ["Title of the invention", "Field /Area of invention",
            "Prior Patents and Publications", "Summary and background",
            "Objective(s) of Invention", "Working principle",
            "Description of the invention", "Experimental validation",
            "What aspect(s) of the invention", "What is Technology readiness"]
idx = {h: find(h) for h in HEADINGS}

# delete the blank placeholder paragraphs between headings, keep the headings
order = sorted(idx.values())
to_delete = []
for a, b in zip(order, order[1:] + [len(paras)]):
    for j in range(a + 1, b):
        if j < len(paras) and not paras[j].text.strip():
            to_delete.append(paras[j])
# keep one blank before the TRL table heading region and the end marker
for p in to_delete:
    p._element.getparent().remove(p._element)

anchor = {h: d.paragraphs[[i for i, p in enumerate(d.paragraphs)
                           if p.text.strip().startswith(h)][0]]._element
          for h in HEADINGS}

# ============================ fill each section ============================
def fill(head, blocks):
    """blocks: list of ('p', text, kw) | ('b', text) | ('tbl', rows, widths)
       | ('fig', path, caption, width) | ('h', text)"""
    cur = anchor[head]
    for blk in blocks:
        kind = blk[0]
        if kind == "p":
            cur, _ = new_para(cur, blk[1], **(blk[2] if len(blk) > 2 else {}))
        elif kind == "h":
            cur, _p = new_para(cur, blk[1], bold=True, space_after=4,
                               align=WD_ALIGN_PARAGRAPH.LEFT)
            _p.paragraph_format.space_before = Pt(12)
            _p.paragraph_format.keep_with_next = True
        elif kind == "b":
            cur, _ = new_para(cur, "•  " + blk[1], indent=0.12, hanging=0.17)
        elif kind == "n":
            cur, _ = new_para(cur, blk[1], indent=0.12, hanging=0.25)
        elif kind == "tbl":
            cur = new_table(cur, blk[1], blk[2], size=blk[3] if len(blk) > 3 else 8.2)
        elif kind == "fig":
            cur = add_picture_after(cur, blk[1], blk[2], blk[3])
    return cur

# 1 Title
fill("Title of the invention", [("p", C.TITLE, dict(bold=True, size=10.5))])

# 2 Field
fill("Field /Area of invention", [("p", t) for t in C.FIELD])

# 3 Prior art
fill("Prior Patents and Publications",
     [("tbl", C.PRIOR_ART, [0.30, 1.78, 1.98, 2.34], 9.0),
      ("p", C.PRIOR_ART_NOTE, dict(space_after=4))])

# 4 Summary and background
fill("Summary and background", [("p", t) for t in C.SUMMARY])

# 5 Objectives
fill("Objective(s) of Invention",
     [("n", f"{i}.  {t}") for i, t in enumerate(C.OBJECTIVES, 1)])

# 6 Working principle
fill("Working principle", [("p", t) for t in C.PRINCIPLE])

# 7 Detailed description
blocks = [("p", t) for t in C.DESCRIPTION_INTRO]
for head, bodytext in C.DESCRIPTION:
    blocks.append(("h", head))
    blocks.append(("p", bodytext))
for path, cap, wd in C.FIGURES:
    full = os.path.join(PROJ, path)
    if os.path.exists(full):
        blocks.append(("fig", full, cap, wd))
fill("Description of the invention", blocks)

# 8 Experimental validation
fill("Experimental validation",
     [("p", t) for t in C.VALIDATION_INTRO]
     + [("tbl", C.VALIDATION_TABLE, [1.45, 2.60, 2.35], 9.2)]
     + [("p", t) for t in C.VALIDATION_NOTES])

# 9 What needs protection
blocks = [("p", t) for t in C.PROTECTION_INTRO]
for head, bodytext in C.PROTECTION:
    blocks.append(("h", head))
    blocks.append(("p", bodytext))
blocks += [("p", t) for t in C.PROTECTION_NOTE]
fill("What aspect(s) of the invention", blocks)

# 10 TRL — tick the cell, then explain
fill("What is Technology readiness", [("p", t) for t in C.TRL["text"]])

# Mark the TRL. Find the grid by its contents: inserting the prior-art and
# validation tables shifted every table index, and an earlier run of this
# script ticked the wrong table because it trusted d.tables[2].
trl = None
for t in d.tables:
    cells = [c.text.strip() for r in t.rows for c in r.cells]
    if "TRL 1" in cells and "TRL 9" in cells:
        trl = t
        break
if trl is None:
    raise SystemExit("TRL grid not found - refusing to tick a table blind")

col = row_trl = None
for ci in range(len(trl.columns)):
    for ri in range(len(trl.rows)):
        if trl.cell(ri, ci).text.strip() == "TRL %d" % C.TRL["level"]:
            col, row_trl = ci, ri
            break
    if col is not None:
        break
if col is None:
    raise SystemExit("TRL column not found")

cell = trl.cell(row_trl, col)
cell.text = ""
pp = cell.paragraphs[0]
pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
runfmt(pp.add_run("✓ TRL %d" % C.TRL["level"]), bold=True, size=9,
       color=RGBColor(0x00, 0x00, 0x00))
print("ticked TRL %d at column %d" % (C.TRL["level"], col))

# keep the TRL grid whole; it was spilling two rows onto a page of its own
for _r in trl.rows:
    _trPr = _r._tr.get_or_add_trPr()
    _trPr.append(OxmlElement("w:cantSplit"))

# the grid's trailing blank row was spilling onto a sheet of its own, taking
# the end-of-document marker with it
_last = trl.rows[-1]
if not "".join(c.text for c in _last.cells).strip():
    _last._tr.getparent().remove(_last._tr)

# The grid's cells carry the template's own paragraph spacing, which opens a
# blank line between every wrapped word and pushed the grid to the foot of the
# page, leaving the end-of-document marker stranded on a sheet of its own.
# Close the cell leading up. No text changes.
for _ri, _r in enumerate(trl.rows):
    for _c in _r.cells:
        _c.margin_top = Inches(0.03)
        _c.margin_bottom = Inches(0.03)
        for _cp in _c.paragraphs:
            _cpf = _cp.paragraph_format
            _cpf.space_before = Pt(0)
            _cpf.space_after = Pt(0)
            _cpf.line_spacing = 1.0
            # the descriptor columns wrap over eight or nine lines at 9pt and
            # are what makes the grid tall enough to push the end marker onto
            # a page of its own
            # the band headings and the TRL numbers carry the answer, so
            # they keep their size; only the descriptors below shrink
            if _ri >= 2:
                for _run in _cp.runs:
                    _run.font.size = Pt(7.5)

# a heading stranded at the foot of a page looks careless
for para in d.paragraphs:
    txt = para.text.strip()
    if any(txt.startswith(h) for h in HEADINGS):
        pf = para.paragraph_format
        pf.space_before = Pt(13)      # a clear break before each new section
        pf.space_after = Pt(8)
        pf.keep_with_next = True

# The template carries a section break inside the "What aspect(s)..." heading
# paragraph itself. In Word a paragraph holding a sectPr is the LAST paragraph
# of its section, so that heading was being pushed onto a page of its own with
# the claims following it overleaf. Both sections share the same page setup,
# so move the break back one paragraph: the section structure is preserved and
# the heading becomes an ordinary paragraph that keep_with_next can hold to its
# text.
_paras = d.paragraphs
for _i, _p in enumerate(_paras):
    _pPr = _p._p.find(qn("w:pPr"))
    if _pPr is None:
        continue
    _sect = _pPr.find(qn("w:sectPr"))
    if _sect is None or _i == 0:
        continue
    _prev = _paras[_i - 1]
    _prevPr = _prev._p.get_or_add_pPr()
    _pPr.remove(_sect)
    _prevPr.append(_sect)
    print("moved section break off %r" % _p.text.strip()[:42])

from ooxml_tidy import tidy
tidy(d)                      # page border like the review documents; Word-safe property order
d.save(OUT)
print("saved:", OUT)
