# -*- coding: utf-8 -*-
"""Stage 3: manual text fixes before pagination."""
import re, sys
import docx
from docx.oxml.ns import qn

SRC = "docs/_stage2.docx"
OUT = sys.argv[1] if len(sys.argv) > 1 else "docs/_stage3.docx"
d = docx.Document(SRC)
ps = d.paragraphs

# 1. remove the redundant review lead-in (repeats the next paragraph)
dup = next(p for p in ps if p.text.strip().startswith("The review that follows is organised"))
dup._p.getparent().remove(dup._p)

# 2. rewrite the chapter roadmap bullets
new = [
 "Chapter 2 reviews the literature across four strands and identifies the gap this work occupies.",
 "Chapter 3 sets out the technical specification: the system architecture, the software requirements, the process flow of an audit, the technology selected, the testing strategy and the threat model.",
 "Chapter 4 sets out the design approach, the materials and methods, the codes and standards followed, the constraints and tradeoffs, and the implementation of each of the six layers.",
 "Chapter 5 presents the schedule, the work breakdown, the milestones and the risk register.",
 "Chapter 6 demonstrates the working system end to end.",
 "Chapter 7 reports the cost analysis and the results of all six evaluation tracks, the twenty-five defects found, and the limitations.",
 "Chapter 8 summarises the findings and the work that remains.",
]
bullets = [p for p in d.paragraphs
           if p.text.strip().startswith("\u25aa") and "Chapter " in p.text]
assert len(bullets) == len(new), (len(bullets), len(new))
for p, text in zip(bullets, new):
    p.runs[0].text = "\u25aa\u2003" + text
    for r in p.runs[1:]:
        r.text = ""

# 3. fix the guide's designation
for p in d.paragraphs:
    if "Assistant Professor Senior Grade" in p.text:
        for r in p.runs:
            if "Assistant Professor Senior Grade" in r.text:
                r.text = r.text.replace("Assistant Professor Senior Grade", "Professor Grade 1")

# 4. move the appendix table entry to the end of the list of tables
lot = next(p for p in d.paragraphs if p.text.strip() == "List of Tables")
loa = next(p for p in d.paragraphs if p.text.strip() == "List of Abbreviations")
kids = list(d.element.body.iterchildren())
i0, i1 = kids.index(lot._p), kids.index(loa._p)
a1 = None
for e in kids[i0:i1]:
    if e.tag == qn("w:p") and re.match(r"^A\.1\t", "".join(e.itertext())):
        a1 = e
        break
if a1 is not None:
    a1.getparent().remove(a1)
    loa._p.addprevious(a1)

d.save(OUT)
print("wrote", OUT, "| bullets", len(bullets))
