# -*- coding: utf-8 -*-
"""Two things every generated .docx here needs before it is saved.

1. A page border, the one the VIT review template carries: a single 0.5 pt line 24 pt in from
   the page edge, on every page of every section.

2. Property elements in the order the Word schema requires. python-docx's `append` puts a
   table's borders after its look, and a section's page-number format after its grid.
   LibreOffice reads them anyway; Word is stricter and may ignore the out-of-order ones, which
   is how a table loses its lines or a front matter loses its roman numerals. `tidy` sorts the
   children of those property elements into schema order and is idempotent.
"""
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

_ORDER = {
    "tblPr": ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
              "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders",
              "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription"],
    "sectPr": ["headerReference", "footerReference", "footnotePr", "endnotePr", "type", "pgSz",
               "pgMar", "paperSrc", "pgBorders", "lnNumType", "pgNumType", "cols", "formProt",
               "vAlign", "noEndnote", "titlePg", "textDirection", "bidi", "rtlGutter", "docGrid",
               "printerSettings", "sectPrChange"],
    "trPr": ["cnfStyle", "divId", "gridBefore", "gridAfter", "wBefore", "wAfter", "cantSplit",
             "trHeight", "tblHeader", "tblCellSpacing", "jc", "hidden"],
    "tcPr": ["cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd", "noWrap",
             "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark"],
}
_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _local(el):
    return el.tag.rsplit("}", 1)[-1]


def page_border(sectPr):
    """Give one section the page border, replacing any it already has."""
    for old in sectPr.findall(qn("w:pgBorders")):
        sectPr.remove(old)
    b = OxmlElement("w:pgBorders")
    b.set(qn("w:offsetFrom"), "page")
    for side in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "24"); e.set(qn("w:color"), "auto")
        b.append(e)
    sectPr.append(b)           # sorted into place by tidy()


def tidy(document, *, border=True):
    """Border every section (unless border=False) and put property elements in schema order."""
    root = document.element
    if border:
        for sp in root.iter(qn("w:sectPr")):
            page_border(sp)
    for tag, order in _ORDER.items():
        rank = {name: i for i, name in enumerate(order)}
        for el in root.iter(qn(f"w:{tag}")):
            kids = list(el)
            kids_sorted = sorted(kids, key=lambda c: rank.get(_local(c), len(order)))
            if kids_sorted != kids:
                for c in kids:
                    el.remove(c)
                for c in kids_sorted:
                    el.append(c)
