import re
import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt

DOCX = "docs/SWE3004_Final_Report_KisanCert_22MIS0340_Final.docx"
d = docx.Document(DOCX)


def set_run(r, size=None, bold=None, italic=None):
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    if size is not None:
        r.font.size = Pt(size)
    if bold is not None:
        r.bold = bold
    if italic is not None:
        r.italic = italic


def cover_font(p, size, bold, italic=False):
    for r in p.runs:
        set_run(r, size, bold, italic)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER


# Cover page and duplicate title page.
for base in (0, 17):
    cover_font(d.paragraphs[base + 0], 20, True)
    cover_font(d.paragraphs[base + 1], 18, False)
    cover_font(d.paragraphs[base + 2], 14, False, True)
    cover_font(d.paragraphs[base + 3], 20, True)
    cover_font(d.paragraphs[base + 4], 14, False, False)
    cover_font(d.paragraphs[base + 5], 18, True)
    cover_font(d.paragraphs[base + 6], 14, False, True)
    cover_font(d.paragraphs[base + 7], 16, True)
    cover_font(d.paragraphs[base + 8], 16, True)
    cover_font(d.paragraphs[base + 9], 16, False)
    cover_font(d.paragraphs[base + 10], 16, True)
    cover_font(d.paragraphs[base + 11], 12, False)
    cover_font(d.paragraphs[base + 12], 12, True)
    cover_font(d.paragraphs[base + 13], 12, True)
    cover_font(d.paragraphs[base + 15], 12, True)
    for r in d.paragraphs[base + 15].runs:
        if r.text.strip():
            r.text = "November, 2026"

# Chapter 2 subheadings.
for idx in (328, 332, 341, 344):
    p = d.paragraphs[idx]
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = None
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    for r in p.runs:
        set_run(r, 12, True, False)

# 7.16 had been replaced by a stale contents line.
p = d.paragraphs[724]
for tab in list(p._p.iter(qn("w:tab"))):
    tab.getparent().remove(tab)
for r in p.runs[1:]:
    r.text = ""
if p.runs:
    p.runs[0].text = "7.16  Cost Analysis"
for r in p.runs:
    set_run(r, 12, True, False)
p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.paragraph_format.left_indent = None
p.paragraph_format.first_line_indent = None
p.paragraph_format.space_before = Pt(14)
p.paragraph_format.space_after = Pt(6)
p.paragraph_format.line_spacing = 1.5
p.paragraph_format.keep_with_next = True

# First paragraph of Chapter 2 must not carry a first-line tab.
p = d.paragraphs[329]
p.paragraph_format.first_line_indent = Pt(0)

# Each front-matter list starts on its own page.
for p in d.paragraphs:
    if p.text.strip() in ("List of Figures", "List of Tables",
                          "List of Abbreviations", "Symbols and Notations"):
        p.paragraph_format.page_break_before = True
        p.paragraph_format.keep_with_next = True

# Keep every table caption with its table; repeat header rows; avoid row splits.
for p in d.paragraphs:
    nxt = p._p.getnext()
    if nxt is not None and nxt.tag == qn("w:tbl") and re.match(r"^Table\s+[A-Z0-9]+\.\d+\s", p.text.strip()):
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.keep_together = True

for table in d.tables:
    rows = table.rows
    if not rows:
        continue
    trPr = rows[0]._tr.get_or_add_trPr()
    if trPr.find(qn("w:tblHeader")) is None:
        trPr.append(trPr.makeelement(qn("w:tblHeader"), {}))
    for row in rows:
        trPr = row._tr.get_or_add_trPr()
        if trPr.find(qn("w:cantSplit")) is None:
            trPr.append(trPr.makeelement(qn("w:cantSplit"), {}))
    if len(rows) <= 8:
        for row in rows[:-1]:
            for cell in row.cells:
                for cp in cell.paragraphs:
                    cp.paragraph_format.keep_with_next = True

# Keep each figure with its caption.
for i, p in enumerate(d.paragraphs):
    if p._p.findall(".//" + qn("w:drawing")):
        p.paragraph_format.keep_with_next = True

# Suppress page numbers in the appendix section only.
s = d.sections[2]
footer = s.footer
footer.is_linked_to_previous = False
for child in list(footer._element):
    if child.tag != qn("w:pPr"):
        footer._element.remove(child)

d.save(DOCX)
print("template compliance pass applied")
