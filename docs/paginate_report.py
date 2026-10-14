# -*- coding: utf-8 -*-
"""Fill the final report's page numbers: Contents, List of Figures, List of Tables.

A page number cannot be known until the report has been laid out, and laying it out can change
the numbers (the Contents itself is several pages). So this builds, renders to PDF with
LibreOffice, reads the page each bookmark landed on, and builds again with those numbers,
until the numbers stop changing. The result is docs/report_pages.json, which build_report.py
reads, and the .docx and .pdf in docs/.

    python3 docs/paginate_report.py

Needs LibreOffice (`soffice`) and pypdf. The numbers are LibreOffice's layout; Word can break
a page differently, in which case select all in Word and press F9 to refresh the fields.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = "SWE3004_Final_Report_KisanCert_22MIS0340"
FINAL_DOCX = os.path.join(HERE, NAME + ".docx")
FINAL_PDF = os.path.join(HERE, NAME + ".pdf")
PAGES_JSON = os.path.join(HERE, "report_pages.json")
SOFFICE = shutil.which("soffice") or "/Applications/LibreOffice.app/Contents/MacOS/soffice"
PROFILE = "file://" + os.path.join(tempfile.gettempdir(), "lo_profile_kc")
PDF_FILTER = ('pdf:writer_pdf_Export:{"ExportBookmarksToPDFDestination":'
              '{"type":"boolean","value":"true"}}')


def roman(n: int) -> str:
    out = ""
    for v, s in [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]:
        while n >= v:
            out, n = out + s, n - v
    return out


def build(docx: str, pages_file: str) -> None:
    env = dict(os.environ, KC_REPORT_OUT=docx, KC_REPORT_PAGES=pages_file)
    subprocess.run([sys.executable, os.path.join(HERE, "build_report.py")], check=True,
                   env=env, stdout=subprocess.DEVNULL)


def render(docx: str, outdir: str) -> str:
    subprocess.run([SOFFICE, f"-env:UserInstallation={PROFILE}", "--headless",
                    "--convert-to", PDF_FILTER, "--outdir", outdir, docx],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return os.path.join(outdir, os.path.splitext(os.path.basename(docx))[0] + ".pdf")


def bookmarks(docx: str) -> list:
    with zipfile.ZipFile(docx) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    return re.findall(r'<w:bookmarkStart [^>]*w:name="([^"]+)"', xml)


def measure(pdf: str, names: list) -> dict:
    """bookmark -> the page number the reader sees (roman in the front matter, arabic after)."""
    reader = PdfReader(pdf)
    where = {}
    for name, dest in reader.named_destinations.items():
        where[name.lstrip("/")] = reader.get_destination_page_number(dest)
    missing = [n for n in names if n not in where]
    if missing:
        raise SystemExit(f"{len(missing)} bookmarks not found in the PDF, e.g. {missing[:5]}")
    first = where["tocch1"]                      # physical index of Chapter 1's first page
    shown = {}
    for n in names:
        i = where[n]
        shown[n] = roman(i + 1) if i < first else str(i - first + 1)
    shown["_pages"] = {"front_matter": first, "total": len(reader.pages),
                       "appendix_first": where["tocappx"] - first + 1}
    return shown


def main() -> None:
    work = tempfile.mkdtemp(prefix="kc_paginate_")
    docx = os.path.join(work, NAME + ".docx")
    pages_file = os.path.join(work, "pages.json")
    pages = {}
    for attempt in range(1, 8):
        with open(pages_file, "w", encoding="utf-8") as fh:
            json.dump(pages, fh)
        build(docx, pages_file)
        pdf = render(docx, work)
        names = bookmarks(docx)
        measured = measure(pdf, names)
        print(f"pass {attempt}: {len(names)} bookmarks, {measured['_pages']['total']} pages")
        if measured == pages:
            break
        pages = measured
    else:
        raise SystemExit("the page numbers did not settle after 7 passes")
    shutil.copy(docx, FINAL_DOCX)
    shutil.copy(pdf, FINAL_PDF)
    with open(PAGES_JSON, "w", encoding="utf-8") as fh:
        json.dump(pages, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote", FINAL_DOCX)
    print("wrote", FINAL_PDF)
    print("wrote", PAGES_JSON)


if __name__ == "__main__":
    main()
