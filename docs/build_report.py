# -*- coding: utf-8 -*-
"""Assemble the final project report."""
import os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

g = runpy.run_path(os.path.join(HERE, "build_final_report.py"))
globals().update(g)

def part(name):
    exec(compile(open(os.path.join(HERE, name), encoding="utf-8").read(),
                 name, "exec"), globals())

part("report_front.py")

# --- a new section so the body can carry arabic numbering -------------------
body_sec = d.add_section(WD_SECTION.NEW_PAGE)
body_sec.page_width, body_sec.page_height = Inches(8.27), Inches(11.69)
body_sec.left_margin = Inches(1.5)
body_sec.right_margin = Inches(1.0)
body_sec.top_margin = Inches(1.0)
body_sec.bottom_margin = Inches(1.0)
body_sec.footer.is_linked_to_previous = False

for _f in ["report_c1.py", "report_add_c1.py",
           "report_c2.py", "report_add_c2.py", "report_add_c2b.py", "report_extras_246.py",
           "report_c3.py", "report_ch3_extra.py", "report_add_c3.py",
           "report_c4.py", "report_extras_4.py", "report_add_c4.py",
           "report_c5.py", "report_ch5_extra.py", "report_add_c5.py", "report_add_c5b.py",
           "report_c6.py", "report_extras_6.py", "report_add_c6.py",
           "report_c7.py", "report_ch7_extra.py", "report_add_c7.py", "report_add_c7b.py", "report_add_ethics.py",
           "report_c8.py", "report_add_c8.py", "report_add_c8b.py",
           "report_refs.py", "report_extras_appx.py"]:
    part(_f)

# --- backfill the two lists in the front matter -----------------------------
from docx.text.paragraph import Paragraph

def fill_list(anchor, heading, rows, col_label):
    el = anchor._p
    def after(prev, text, *, bold=False, size=BODY, align=None, left=0.0,
              space_after=2, tab=True):
        p_el = OxmlElement("w:p")
        prev.addnext(p_el)
        p = Paragraph(p_el, d._body)
        f = p.paragraph_format
        f.line_spacing = 1.5; f.space_after = Pt(space_after)
        f.left_indent = Inches(left)
        f.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.LEFT
        if tab:
            f.tab_stops.add_tab_stop(Inches(0.8))
            f.tab_stops.add_tab_stop(Inches(5.3), 2, 1)
        return p_el, p

    cur = el
    cur, p = after(cur, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16,
                   tab=False)
    _run(p, heading, bold=True, size=14)
    cur, p = after(cur, "", space_after=6)
    _run(p, col_label, bold=True); _run(p, "\tTitle\tPage No.", bold=True)
    for num, caption in rows:
        cur, p = after(cur, "")
        _run(p, num); _run(p, "\t" + caption); _run(p, "\t–")
    el.getparent().remove(el)

fill_list(LOF_ANCHOR, "LIST OF FIGURES", FIGURES, "Figure No.")
fill_list(LOT_ANCHOR, "LIST OF TABLES", TABLES, "Table No.")

# --- page numbers: roman through the front matter, arabic from Chapter 1 ----
page_numbers(d.sections[0], "lowerRoman")
page_numbers(d.sections[1], "decimal", start=1)
# the cover carries no visible number
d.sections[0].different_first_page_header_footer = True

d.save(OUT)
print("saved:", OUT)
print(f"  figures {len(FIGURES)}, tables {len(TABLES)}")
