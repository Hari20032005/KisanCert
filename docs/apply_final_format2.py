# -*- coding: utf-8 -*-
"""Stage 2: renumber figures/tables/references, add cost analysis, rebuild TOC."""
import copy, re, sys
import docx
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

SRC = "docs/_stage1.docx"
OUT = sys.argv[1] if len(sys.argv) > 1 else "docs/_stage2.docx"
d = docx.Document(SRC)
body = d.element.body
paras = d.paragraphs
ch1_i = next(i for i, p in enumerate(paras) if p.text.strip() == "CHAPTER 1")

REF_RE = re.compile(r"\b(Chapter|Section|Table|Fig\.)\s+(\d+(?:\.\d+)*)")

TAB = {"3.1": "3.1", "3.2": "4.1", "3.3": "4.2", "3.4": "3.2", "3.5": "3.3",
       "3.6": "3.4", "3.7": "3.5", "3.8": "3.6",
       "5.1": "4.3", "5.2": "4.4", "5.3": "4.5",
       "4.1": "5.1", "4.2": "5.2", "4.3": "5.3", "4.4": "5.4", "4.5": "5.5", "4.6": "5.6"}
FIG = {"3.1": "3.1", "3.2": "4.1", "3.3": "4.2",
       "5.1": "4.3", "5.2": "4.4", "5.3": "4.5"}


def sec_map(n):
    if n.startswith("2.") and int(n.split(".")[1]) <= 10:
        a = n.split("."); a[1] = str(int(a[1]) + 4); return ".".join(a)
    if n.startswith("3.2"): return "4.2" + n[3:]
    if n.startswith("3.3"): return "4.3" + n[3:]
    if n.startswith("3.4"): return "4.4" + n[3:]
    if n.startswith("3.5"): return "3.2" + n[3:]
    if n.startswith("3.6"): return "3.3" + n[3:]
    if n.startswith("3.7"): return "3.4" + n[3:]
    if n.startswith("3.8"): return "3.5" + n[3:]
    if n.startswith("3.9"): return "3.6" + n[3:]
    if n.startswith("4."): return "5." + n.split(".", 1)[1]
    if n.startswith("5."):
        a = n.split("."); a[1] = str(int(a[1]) + 4); return ".".join(a)
    return n


def map_refs(text):
    def repl(m):
        kind, num = m.group(1), m.group(2)
        if kind == "Chapter":
            num = {"4": "5", "5": "4"}.get(num, num)
        elif kind == "Section":
            num = sec_map(num)
        elif kind == "Table":
            num = TAB.get(num, num)
        else:
            num = FIG.get(num, num)
        return f"{kind} {num}"
    return REF_RE.sub(repl, text)


merged = []
def remap_par(p):
    old = p.text
    if not old:
        return
    new = map_refs(old)
    if new == old:
        return
    for r in p.runs:
        if r.text:
            r.text = map_refs(r.text)
    if p.text == new:
        return
    # a reference spans runs: collapse to one run, preserving the first run's format
    first = p.runs[0]
    first.text = new
    for r in p.runs[1:]:
        r.text = ""
    merged.append(new[:80])


for i, p in enumerate(paras):
    if i >= ch1_i:
        remap_par(p)
for t in d.tables:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                remap_par(p)
if merged:
    print("merged runs in", len(merged), "paragraphs")
    for m in merged[:10]:
        print("  ", m)


# ---------------------------------------------------------------- cost analysis
ch8 = next(p for p in d.paragraphs if p.text.strip() == "CHAPTER 8")
h715 = next(p for p in d.paragraphs if p.text.strip().startswith("7.15"))
last715 = h715
ps_now = d.paragraphs
idx = next(i for i, q in enumerate(ps_now) if q._p is last715._p)
for p in ps_now[idx+1:]:
    if p.text.strip().startswith("CHAPTER 8"):
        break
    last715 = p

heading_tpl = h715
body_tpl = next(p for p in d.paragraphs
                if p.text.startswith("One ethical risk is not resolved"))


def new_par(after, text, indent=457200, bold=False):
    el = copy.deepcopy(body_tpl._p)
    after._p.addnext(el)
    p = Paragraph(el, body)
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    r = p.add_run(text); r.bold = bold
    p.paragraph_format.first_line_indent = None if indent is None else indent
    return p


def clone_heading(after, text, bm):
    el = copy.deepcopy(heading_tpl._p)
    for b in list(el.iter(qn("w:bookmarkStart"))): b.getparent().remove(b)
    for b in list(el.iter(qn("w:bookmarkEnd"))): b.getparent().remove(b)
    after._p.addnext(el)
    p = Paragraph(el, body); p.runs[0].text = text
    for r in p.runs[1:]: r.text = ""
    _max = max(int(b.get(qn("w:id"))) for b in body.iter(qn("w:bookmarkStart")))
    s = OxmlElement("w:bookmarkStart"); s.set(qn("w:id"), str(_max+1)); s.set(qn("w:name"), bm)
    e = OxmlElement("w:bookmarkEnd"); e.set(qn("w:id"), str(_max+1))
    p._p.insert(0, s); p._p.append(e)
    return p

cur = last715
cur = clone_heading(cur, "7.16  Cost Analysis", "tocs7x16")
cur = new_par(cur, "The system was built without purchased software, proprietary data or new "
              "hardware. Every component is open source, every dataset is public, and the only "
              "hosting cost is optional. Table 7.10 sets out the cash and notional costs on the "
              "assumptions stated, in 2026 Indian rupees. It separates what was actually spent "
              "from what the effort would cost if it were priced.", indent=None)
caption = new_par(cur, "Table 7.10 Cost Analysis of the System", indent=None)
caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
caption.paragraph_format.first_line_indent = None
caption.paragraph_format.space_before = Pt(10); caption.paragraph_format.space_after = Pt(4)
caption.paragraph_format.keep_with_next = True
for r in caption.runs:
    r.bold = False; r.font.size = Pt(10)
_max = max(int(b.get(qn("w:id"))) for b in body.iter(qn("w:bookmarkStart")))
s = OxmlElement("w:bookmarkStart"); s.set(qn("w:id"), str(_max+1)); s.set(qn("w:name"), "tab7x10")
e = OxmlElement("w:bookmarkEnd"); e.set(qn("w:id"), str(_max+1))
caption._p.insert(0, s); caption._p.append(e)
cur = caption

rows = [
 ("Software licences", "Python, SWI-Prolog, FastAPI, XGBoost, reportlab, SQLite", "\u20b90"),
 ("Data", "NSS 77th round, Agriculture Census, German Credit, all public", "\u20b90"),
 ("Hardware", "Existing workstation; no new purchase", "\u20b90"),
 ("Development effort (notional)", "14 weeks at \u20b96,250 per week", "\u20b987,500"),
 ("Hosting, optional", "2 vCPU, 4 GB virtual machine at \u20b91,200 per month", "\u20b914,400 per year"),
 ("Compute per audit", "5.4 ms at 45 W and \u20b98 per kWh", "under \u20b90.000001"),
 ("Human review per escalation", "10 minutes of caseworker time at \u20b9300 per hour", "\u20b950"),
 ("Certificate verification", "Offline, with no service or network", "\u20b90"),
 ("Storage", "About 2 KB per certificate, 1,000 audits per day", "about 0.7 GB per year"),
]
tbl = d.add_table(rows=len(rows)+1, cols=3)
tbl.alignment = 1
tbl.autofit = False
tbl._tbl.tblPr.append(copy.deepcopy(d.tables[0]._tbl.tblPr.find(qn("w:tblBorders"))))
widths = [Inches(2.05), Inches(2.55), Inches(1.15)]
for j, w in enumerate(widths):
    tbl.columns[j].width = w
for i, row in enumerate(tbl.rows):
    for j, cell in enumerate(row.cells):
        cell.width = widths[j]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        val = ("Cost item", "Basis", "Indicative cost")[j] if i == 0 else rows[i-1][j]
        r = p.add_run(val); r.font.name = "Times New Roman"; r.font.size = Pt(10); r.bold = (i == 0)
ch8._p.addprevious(tbl._tbl)
tbl_el = tbl._tbl
# caption must precede the table: move caption before the table
tbl_el.addprevious(caption._p)

cur = Paragraph(tbl_el, body)
cur = new_par(cur, "The cash cost of development is therefore zero. Priced at a notional "
              "\u20b96,250 per week, the fourteen weeks of work come to \u20b987,500, which is the "
              "dominant cost in the table. That is the honest figure for a project of this kind: "
              "the expensive input is skilled time, not software.", indent=None)
cur = new_par(cur, "Per audit, the measured 5.4 ms of compute costs well under one paisa. The "
              "cost that matters is the human review of an escalated case, at about \u20b950 for ten "
              "minutes. The economics are therefore decided by how many refusals are escalated, "
              "not by how many audits are run. A single wrongful refusal of \u20b91.2 lakh, priced "
              "at the 4 per cent Kisan Credit Card rate against a 12 per cent moneylender rate, "
              "costs the farmer \u20b99,600 a year in interest. One avoided refusal therefore pays "
              "for about 192 reviews.", indent=457200)
cur = new_par(cur, "At 1,000 audits a day the compute load is about 5.4 seconds, and the "
              "certificate store grows by about 2 MB a day, or 0.7 GB a year. Hosting at "
              "\u20b914,400 a year works out at about four paise per audit at that volume. The cost "
              "analysis excludes integration with a core banking system, translation and support "
              "staff, and any cloud model; the system uses none of these. The figures are "
              "indicative for 2026 and are stated so that a reviewer can replace them with local "
              "rates.", indent=457200)

# ---------------------------------------------------------------- rebuild TOC
contents = next(p for p in d.paragraphs if p.text.strip() == "CONTENTS")
lof = next(p for p in d.paragraphs if p.text.strip() == "List of Figures")
toc_start = next(p for p in d.paragraphs
                 if p.text.startswith("1\tINTRODUCTION"))
toc_children = list(body.iterchildren())
i0 = toc_children.index(toc_start._p); i1 = toc_children.index(lof._p)
old_toc = toc_children[i0:i1]
chapter_tpl = next(p for p in d.paragraphs if p.text.startswith("1\tINTRODUCTION"))
section_tpl = next(p for p in d.paragraphs if p.text.startswith("1.1\tBackground"))
refs_tpl = next(p for p in d.paragraphs if p.text.startswith("REFERENCES\t"))
appx_tpl = next(p for p in d.paragraphs if p.text.startswith("APPENDIX A\t"))
for e in old_toc:
    body.remove(e)

# collect headings
heads = []
ps = d.paragraphs
for i, p in enumerate(ps):
    t = p.text.strip()
    if re.fullmatch(r"CHAPTER \d+", t):
        n = int(t.split()[1])
        title = ps[i+1].text.strip()
        bms = [b.get(qn("w:name")) for b in p._p.iter(qn("w:bookmarkStart"))]
        heads.append(("ch", str(n), title, bms[0] if bms else f"tocch{n}"))
    elif re.match(r"^\d+\.\d+\s\s", t):
        bms = [b.get(qn("w:name")) for b in p._p.iter(qn("w:bookmarkStart"))
               if (b.get(qn("w:name")) or "").startswith("toc")]
        if bms:
            num, title = re.split(r"\s{2,}", t, maxsplit=1)
            heads.append(("sec", num, title, bms[0]))
# only body headings
started = False
heads = [h for h in heads if h[0] == "ch" or True]
print("headings", len(heads))


def set_field(p, bm):
    runs = p.runs
    for k, r in enumerate(runs):
        for it in r._element.findall(qn("w:instrText")):
            it.text = f" PAGEREF {bm} \\h "
        if k > 0:
            for t in r._element.findall(qn("w:t")):
                t.text = "0"


def add_line(template, text, bm, before):
    el = copy.deepcopy(template._p)
    before._p.addprevious(el)
    p = Paragraph(el, body)
    p.runs[0].text = text
    set_field(p, bm)
    return p

for kind, num, title, bm in heads:
    if kind == "ch":
        add_line(chapter_tpl, f"{num}\t{title.upper()}\t", bm, lof)
    else:
        add_line(section_tpl, f"{num}\t{title}\t", bm, lof)
add_line(refs_tpl, "REFERENCES\t", "tocrefs", lof)
add_line(appx_tpl, "APPENDIX A\t", "tocappx", lof)

# ---------------------------------------------------------------- rebuild lists
lot = next(p for p in d.paragraphs if p.text.strip() == "List of Tables")


def rebuild_list(heading, entry_prefix, next_heading, bookmark_prefix):
    entries = []
    for p in d.paragraphs:
        t = p.text.strip()
        if t.startswith(entry_prefix):
            bms = [b.get(qn("w:name")) for b in p._p.iter(qn("w:bookmarkStart"))
                   if (b.get(qn("w:name")) or "").startswith(bookmark_prefix)]
            if bms:
                m = re.match(r"^(Fig\.|Table)\s+(\d+\.\d+)\s+(.*)$", t)
                if m:
                    entries.append((m.group(2), m.group(3), bms[0]))
    kids = list(body.iterchildren())
    i0 = kids.index(heading._p)
    i1 = kids.index(next_heading._p)
    tpl = None
    for e in kids[i0+1:i1]:
        if e.tag == qn("w:p"):
            txt = "".join(e.itertext())
            if re.match(r"^\d+\.\d+\t", txt):
                tpl = Paragraph(e, body)
                break
    for e in kids[i0+1:i1]:
        if e.tag == qn("w:p"):
            txt = "".join(e.itertext())
            if re.match(r"^\d+\.\d+\t", txt) or txt.strip().startswith(("Figure No.", "Table No.")):
                body.remove(e)
    for num, title, bm in entries:
        add_line(tpl, f"{num}\t{title}\t", bm, next_heading)

rebuild_list(next(p for p in d.paragraphs if p.text.strip() == "List of Figures"),
             "Fig. ", lot, "fig")
rebuild_list(lot, "Table ", next(p for p in d.paragraphs if p.text.strip() == "List of Abbreviations"), "tab")

d.save(OUT)
print("wrote", OUT)
