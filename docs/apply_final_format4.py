# -*- coding: utf-8 -*-
"""Stage 4: fill cached page numbers in TOC and lists from the rendered PDF."""
import re, subprocess, sys
import docx
from docx.oxml.ns import qn

SRC = "docs/_stage3.docx"
OUT = sys.argv[1] if len(sys.argv) > 1 else "docs/_stage4.docx"
PDF = sys.argv[2] if len(sys.argv) > 2 else "/tmp/_stage3.pdf"

d = docx.Document(SRC)

# --- rendered page text -----------------------------------------------------
raw = subprocess.run(["/opt/homebrew/bin/pdftotext", "-layout", PDF, "-"],
                     capture_output=True, text=True).stdout
pages = raw.split("\f")
pages = [re.sub(r"\s+", " ", p).strip() for p in pages]
first_body = next(i for i, p in enumerate(pages, 1) if "CHAPTER 1" in p)
rom = lambda n: "".join(
    [("M", 1000), ("CM", 900), ("D", 500), ("CD", 400), ("C", 100), ("XC", 90),
     ("L", 50), ("XL", 40), ("X", 10), ("IX", 9), ("V", 5), ("IV", 4), ("I", 1)]
) if False else None


def roman(n):
    vals = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"),
            (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"),
            (5, "V"), (4, "IV"), (1, "I")]
    out = ""
    for v, s in vals:
        while n >= v:
            out += s; n -= v
    return out


def find_page(snippet, body=True):
    sn = re.sub(r"\s+", " ", snippet).strip()
    rng = range(first_body - 1, len(pages)) if body else range(0, first_body - 1)
    for i in rng:
        if sn and sn in pages[i]:
            return i + 1
    return None

# --- bookmark -> target text ------------------------------------------------
btext = {}
for p in d.paragraphs:
    for b in p._p.iter(qn("w:bookmarkStart")):
        name = b.get(qn("w:name"))
        if name and name not in btext:
            btext[name] = p.text.strip()

# --- update cached page numbers --------------------------------------------
updated = 0
missing = []
for p in d.paragraphs:
    instr = [it.text for it in p._p.iter(qn("w:instrText"))]
    bm = None
    for s in instr:
        m = re.search(r"PAGEREF\s+(\S+)", s or "")
        if m:
            bm = m.group(1)
    if not bm:
        continue
    tgt = btext.get(bm, "")
    pg = find_page(tgt) if tgt else None
    if pg is None and tgt:
        m = re.match(r"((?:Table|Fig\.)\s+\d+\.\d+|\d+\.\d+|CHAPTER \d+|REFERENCES|APPENDIX A)", tgt)
        if m:
            pg = find_page(m.group(1))
    if pg is None:
        # try the visible first line of the TOC/list entry itself
        m = re.match(r"((?:Table|Fig\.)\s+\d+\.\d+|\d+\.\d+|REFERENCES|APPENDIX A)", p.text)
        if m:
            pg = find_page(m.group(1))
    if pg is None:
        missing.append((bm, p.text[:50]))
        continue
    val = str(pg - first_body + 1)
    runs = p.runs
    for k, r in enumerate(runs):
        if k == 0:
            continue
        for t in r._element.findall(qn("w:t")):
            t.text = val
    updated += 1

# --- front-matter static roman numbers --------------------------------------
front = {"ACKNOWLEDGEMENT": None, "Executive Summary": None, "CONTENTS": None,
         "List of Figures": None, "List of Tables": None,
         "List of Abbreviations": None, "Symbols and Notations": None}
for i, p in enumerate(pages, 1):
    if i >= first_body:
        break
    for line in raw.split("\f")[i-1].splitlines():
        s = line.strip()
        if s in front and front[s] is None:
            front[s] = i
known = {"Acknowledgement": "ACKNOWLEDGEMENT", "Executive Summary": "Executive Summary",
         "Table of Contents": "CONTENTS", "List of Figures": "List of Figures",
         "List of Tables": "List of Tables", "List of Abbreviations": "List of Abbreviations",
         "Symbols and Notations": "Symbols and Notations"}
for p in d.paragraphs[:first_body]:
    t = p.text.strip()
    for label, key in known.items():
        if t.startswith(label) and front.get(key):
            newr = roman(front[key])
            if p.runs:
                p.runs[0].text = re.sub(r"\t.*$", "\t" + newr, p.runs[0].text)
            break

d.save(OUT)
print("updated", updated, "entries; body starts pdf page", first_body)
if missing:
    print("MISSING", len(missing))
    for bm, tx in missing:
        print("  ", bm, tx)
