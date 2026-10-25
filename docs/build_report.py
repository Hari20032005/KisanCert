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
           "report_c2.py", "report_extras_246.py", "report_add_c2.py", "report_add_c2b.py",
           "report_c3.py", "report_ch3_extra.py", "report_add_c3.py",
           "report_c4.py", "report_extras_4.py", "report_add_c4.py",
           "report_c5.py", "report_ch5_extra.py", "report_add_c5.py", "report_add_c5b.py",
           "report_c6.py", "report_extras_6.py", "report_add_c6.py",
           "report_c7.py", "report_ch7_extra.py", "report_add_c7.py", "report_add_c7b.py", "report_add_ethics.py",
           "report_c8.py", "report_add_c8.py", "report_add_c8b.py",
           "report_refs.py", "report_extras_appx.py"]:
    part(_f)

# --- the Contents and the two lists, built from what the chapters registered ------
from docx.text.paragraph import Paragraph

TEXT_W = 5.77                       # A4 less the 1.5in and 1in margins
EXPECTED_EQUATIONS = {"in_force": "Eqn. 3.1", "argmax": "Eqn. 3.2", "weight": "Eqn. 3.3",
                      "ground": "Eqn. 5.1", "hash": "Eqn. 5.2", "sign": "Eqn. 5.3",
                      "refuse": "Eqn. 5.4"}
assert EQ_TAGS == EXPECTED_EQUATIONS, ("an equation moved: the text cites the numbers "
                                       "in EXPECTED_EQUATIONS", EQ_TAGS)


class _Cursor:
    """Insert paragraphs one after another from an anchor, then remove the anchor."""
    def __init__(self, anchor):
        self.anchor, self.last = anchor._p, anchor._p

    def row(self, *, left=0.0, hang=0.0, right=0.0, space_after=3, align=None,
            stops=(), before=0, line=1.15):
        el = OxmlElement("w:p")
        self.last.addnext(el)
        self.last = el
        p = Paragraph(el, d._body)
        f = p.paragraph_format
        f.line_spacing = line
        f.space_before = Pt(before); f.space_after = Pt(space_after)
        f.left_indent = Inches(left + hang)
        f.first_line_indent = Inches(-hang) if hang else None
        if right:
            f.right_indent = Inches(right)
        f.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.LEFT
        for pos, kind, leader in stops:
            f.tab_stops.add_tab_stop(Inches(pos), kind, leader)
        return p

    def done(self):
        self.anchor.getparent().remove(self.anchor)


LEFT, RIGHT = WD_TAB_ALIGNMENT.LEFT, WD_TAB_ALIGNMENT.RIGHT
NOLEAD, DOTS = WD_TAB_LEADER.SPACES, WD_TAB_LEADER.DOTS


def fill_contents(anchor):
    cur = _Cursor(anchor)
    hdr = cur.row(align=RIGHT, space_after=6)
    _run(hdr, "Page No.", bold=True)
    front = [("Acknowledgement", "tocfmack"), ("Executive Summary", "tocfmexec"),
             ("Table of Contents", "tocfmtoc"),
             ("List of Figures", "tocfmlof"), ("List of Tables", "tocfmlot"),
             ("List of Abbreviations", "tocfmabbr"),
             ("Symbols and Notations", "tocfmsym")]
    for label, bm in front:
        p = cur.row(right=0.5, stops=[(TEXT_W, RIGHT, DOTS)])
        _run(p, label); _run(p, "\t" + str(PAGES.get(bm, "0")))     # roman: plain text, see PAGEREF
    cur.row(space_after=4)
    last_ch, last_minor = 0, 0
    seen = set()
    for level, num, title, bm in TOC:
        assert bm not in seen, f"duplicate heading {num}"
        seen.add(bm)
        if level == 1:
            last_ch, last_minor = int(num), 0
            p = cur.row(left=0.0, hang=0.45, right=0.5, before=4,
                        stops=[(0.45, LEFT, NOLEAD), (TEXT_W, RIGHT, DOTS)])
            _run(p, num, bold=True); _run(p, "\t" + title.upper(), bold=True)
            _run(p, "\t", bold=True); PAGEREF(p, bm, bold=True)
        else:
            major, minor = (int(x) for x in num.split("."))
            assert major == last_ch, f"section {num} sits under Chapter {last_ch}"
            assert minor == last_minor + 1, f"section {num} is out of order (after {last_ch}.{last_minor})"
            last_minor = minor
            p = cur.row(left=0.45, hang=0.55, right=0.5,
                        stops=[(1.0, LEFT, NOLEAD), (TEXT_W, RIGHT, DOTS)])
            _run(p, num); _run(p, "\t" + title); _run(p, "\t"); PAGEREF(p, bm)
    cur.row(space_after=4)
    for label, bm in [("REFERENCES", "tocrefs"), ("APPENDIX A", "tocappx")]:
        p = cur.row(right=0.5, stops=[(TEXT_W, RIGHT, DOTS)])
        _run(p, label, bold=True); _run(p, "\t", bold=True); PAGEREF(p, bm, bold=True)
    cur.done()


def fill_list(anchor, heading, bookmark, rows, col_label, prefix):
    cur = _Cursor(anchor)
    p = cur.row(align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
    _run(p, heading, bold=True, size=14)
    BM(p, bookmark)
    p = cur.row(space_after=6, stops=[(1.0, LEFT, NOLEAD), (TEXT_W, RIGHT, NOLEAD)])
    _run(p, col_label, bold=True); _run(p, "\tTitle\tPage No.", bold=True)
    for num, caption in rows:
        p = cur.row(left=0.0, hang=1.0, right=0.5, space_after=2,
                    stops=[(1.0, LEFT, NOLEAD), (TEXT_W, RIGHT, DOTS)])
        _run(p, num); _run(p, "\t" + caption); _run(p, "\t")
        PAGEREF(p, f"{prefix}{num.replace('.', 'x')}")
    cur.done()


fill_contents(CONTENTS_ANCHOR)
fill_list(LOF_ANCHOR, "List of Figures", "tocfmlof", FIGURES, "Figure No.", "fig")
fill_list(LOT_ANCHOR, "List of Tables", "tocfmlot", TABLES, "Table No.", "tab")

# --- page numbers: roman through the front matter, arabic from Chapter 1 ----
page_numbers(d.sections[0], "lowerRoman")
page_numbers(d.sections[1], "decimal", start=1)
# the cover carries no visible number
d.sections[0].different_first_page_header_footer = True
# the appendix is its own section with an empty footer: "no page numbers required"
assert len(d.sections) == 3, "the appendix should be its own section"
assert d.sections[2].footer.is_linked_to_previous is False

# document properties: the file's own metadata should name its author, not the library
import datetime
cp = d.core_properties
cp.title = TITLE
cp.author = f"Hariharan S ({REGNO})"
cp.last_modified_by = "Hariharan S"
cp.subject = "SWE3004 – Software Design and Development Project, VIT"
cp.comments = ""
cp.keywords = "neuro-symbolic; legal compliance; Kisan Credit Card; SWI-Prolog; hash-chained ledger"
cp.created = cp.modified = datetime.datetime.now()

# a page border on every page, and Word's schema order for properties
from ooxml_tidy import tidy
tidy(d)

d.save(OUT)
print("saved:", OUT)
print(f"  figures {len(FIGURES)}, tables {len(TABLES)}, equations {len(EQ_TAGS)}, "
      f"contents entries {len(TOC)}")
