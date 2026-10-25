# -*- coding: utf-8 -*-
"""Remove the page border, set margins to match the template, re-paginate."""
import re, subprocess, sys, os
import docx
from docx.oxml.ns import qn

DOCX = "docs/SWE3004_Final_Report_KisanCert_22MIS0340_Final.docx"
PDF = DOCX[:-5] + ".pdf"

# ---- 1. page setup: drop pgBorders, adopt template margins -----------------
d = docx.Document(DOCX)
for s in d.sections:
    sp = s._sectPr
    b = sp.find(qn("w:pgBorders"))
    if b is not None:
        sp.remove(b)
    pm = sp.find(qn("w:pgMar"))
    if pm is None:
        pm = sp.makeelement(qn("w:pgMar"), {}); sp.append(pm)
    pm.set(qn("w:top"), "2160"); pm.set(qn("w:left"), "1440")
    pm.set(qn("w:right"), "1440"); pm.set(qn("w:bottom"), "1440")
    pm.set(qn("w:header"), "720"); pm.set(qn("w:footer"), "720")
    pm.set(qn("w:gutter"), "0")
d.save(DOCX)
print("margins set, page borders removed")

# ---- 2. render and re-paginate --------------------------------------------
subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", "docs", DOCX],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
raw = subprocess.run(["/opt/homebrew/bin/pdftotext", "-layout", PDF, "-"],
                     capture_output=True, text=True).stdout
chunks = raw.split("\f")
pages = [re.sub(r"\s+", " ", c).strip() for c in chunks]
first_body = next(i for i, p in enumerate(pages, 1) if "CHAPTER 1" in p)


def roman(n):
    out = ""
    for v, s in [(1000,"M"),(900,"CM"),(500,"D"),(400,"CD"),(100,"C"),(90,"XC"),
                 (50,"L"),(40,"XL"),(10,"X"),(9,"IX"),(5,"V"),(4,"IV"),(1,"I")]:
        while n >= v:
            out += s; n -= v
    return out


def find_page(snippet):
    sn = re.sub(r"\s+", " ", snippet).strip()
    for i in range(first_body - 1, len(pages)):
        if sn and sn in pages[i]:
            return i + 1
    return None


d = docx.Document(DOCX)
btext = {}
for p in d.paragraphs:
    for b in p._p.iter(qn("w:bookmarkStart")):
        nm = b.get(qn("w:name"))
        if nm and nm not in btext:
            btext[nm] = p.text.strip()

updated, missing = 0, []
for p in d.paragraphs:
    bm = None
    for it in p._p.iter(qn("w:instrText")):
        m = re.search(r"PAGEREF\s+(\S+)", it.text or "")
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
        m = re.match(r"((?:Table|Fig\.)\s+\d+\.\d+|\d+\.\d+|REFERENCES|APPENDIX A)", p.text)
        if m:
            pg = find_page(m.group(1))
    if pg is None:
        missing.append((bm, p.text[:40])); continue
    val = str(pg - first_body + 1)
    for k, r in enumerate(p.runs):
        if k == 0:
            continue
        for t in r._element.findall(qn("w:t")):
            t.text = val
    updated += 1

# front-matter static roman numerals
front = {}
for i, c in enumerate(chunks, 1):
    if i >= first_body:
        break
    for line in c.splitlines():
        s = line.strip()
        if s in ("ACKNOWLEDGEMENT", "Executive Summary", "CONTENTS", "List of Figures",
                 "List of Tables", "List of Abbreviations", "Symbols and Notations"):
            front.setdefault(s, i)
lab = {"Acknowledgement": "ACKNOWLEDGEMENT", "Executive Summary": "Executive Summary",
       "Table of Contents": "CONTENTS", "List of Figures": "List of Figures",
       "List of Tables": "List of Tables", "List of Abbreviations": "List of Abbreviations",
       "Symbols and Notations": "Symbols and Notations"}
for p in d.paragraphs:
    if p.text.strip() == "CONTENTS":
        break
    for name, key in lab.items():
        if p.text.strip().startswith(name) and front.get(key) and len(p.runs):
            p.runs[0].text = re.sub(r"\t.*$", "\t" + roman(front[key]), p.runs[0].text)
            break

d.save(DOCX)
print("repaginated:", updated, "entries; body starts pdf page", first_body, "; total pages", len(pages))
if missing:
    print("MISSING", missing)

subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", "docs", DOCX],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("re-rendered", PDF)
