"""Assemble the KisanCert layers-and-website guide."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from reportlab.lib.units import mm
from reportlab.platypus import (BaseDocTemplate, Frame, NextPageTemplate, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)
from reportlab.platypus.flowables import Flowable
from reportlab.platypus.tableofcontents import TableOfContents

from gl_common import *  # noqa: F401,F403
from gl_common import H, fx
from gl_content1 import part1
from gl_content2 import part2
from gl_content3 import part3, part4

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "docs", "KisanCert_Layers_and_Website_Guide.pdf")


class PartMark(Flowable):
    """Zero-size marker that puts a part title into the contents page."""
    def __init__(self, text):
        super().__init__()
        self.text = text
        self.width = self.height = 0

    def draw(self):
        pass


class Doc(BaseDocTemplate):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self._n = 0

    def handle_documentBegin(self):
        self._n = 0              # keys must be identical on every pass or the contents never settle
        super().handle_documentBegin()

    def afterFlowable(self, f):
        if isinstance(f, PartMark):
            self._n += 1
            key = f"p{self._n}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(f.text, key, 0, 0)
            self.notify("TOCEntry", (0, f.text, self.page, key))
        elif isinstance(f, H) and f.level in (1, 2):
            self._n += 1
            key = f"h{self._n}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(f.plain, key, f.level, 0)
            self.notify("TOCEntry", (f.level, f.plain, self.page, key))


def on_page(canv, doc):
    canv.saveState()
    canv.setStrokeColor(LINE)
    canv.setLineWidth(0.6)
    canv.line(MARGIN, PAGE_H - 13 * mm, PAGE_W - MARGIN, PAGE_H - 13 * mm)
    canv.setFont("Sans", 8)
    canv.setFillColor(INK3)
    canv.drawString(MARGIN, PAGE_H - 10.6 * mm, "KisanCert · layers and website, explained")
    canv.drawRightString(PAGE_W - MARGIN, PAGE_H - 10.6 * mm, f"written from commit {COMMIT}")
    canv.line(MARGIN, 13 * mm, PAGE_W - MARGIN, 13 * mm)
    canv.drawCentredString(PAGE_W / 2, 8.4 * mm, str(doc.page))
    canv.restoreState()


def on_cover(canv, doc):
    canv.saveState()
    canv.setFillColor(GREEN)
    canv.rect(0, PAGE_H - 70 * mm, PAGE_W, 70 * mm, stroke=0, fill=1)
    # a small seed mark
    canv.setStrokeColor(colors.white)
    canv.setLineWidth(2.4)
    cx, cy = MARGIN + 8 * mm, PAGE_H - 36 * mm
    canv.line(cx, cy - 12 * mm, cx, cy + 6 * mm)
    canv.setFillColor(GREEN_MID)
    canv.setStrokeColor(GREEN_MID)
    p = canv.beginPath(); p.moveTo(cx, cy + 2 * mm); p.curveTo(cx - 2 * mm, cy + 10 * mm, cx - 12 * mm, cy + 10 * mm, cx - 13 * mm, cy + 4 * mm)
    p.curveTo(cx - 8 * mm, cy + 0 * mm, cx - 3 * mm, cy + 0 * mm, cx, cy + 2 * mm); canv.drawPath(p, fill=1, stroke=0)
    p = canv.beginPath(); p.moveTo(cx, cy - 3 * mm); p.curveTo(cx + 2 * mm, cy + 5 * mm, cx + 12 * mm, cy + 5 * mm, cx + 13 * mm, cy - 1 * mm)
    p.curveTo(cx + 8 * mm, cy - 5 * mm, cx + 3 * mm, cy - 5 * mm, cx, cy - 3 * mm); canv.drawPath(p, fill=1, stroke=0)
    canv.setFillColor(colors.white)
    canv.setFont("Sans-B", 30)
    canv.drawString(MARGIN + 26 * mm, PAGE_H - 33 * mm, "KisanCert")
    canv.setFont("Sans", 12)
    canv.drawString(MARGIN + 26 * mm, PAGE_H - 42 * mm, "Entitlement-compliance auditor for agricultural credit")
    canv.restoreState()


def cover():
    s = [Spacer(1, 78 * mm)]
    s.append(Paragraph(fx("Every layer, every tab,<br/>every term"), S["title"]))
    s.append(Paragraph(fx("A plain-language guide to how KisanCert works, layer by layer, and to every screen, "
                          "button and word on its website."), S["sub"]))
    s.append(Spacer(1, 6))
    rows = [["What it is", "A system that checks whether a bank's reason for refusing a farmer a loan is a reason the law allows, "
                           "using the law as it stood on the day of the decision, and issues a signed record of the result."],
            ["Written from", f"the repository at commit {COMMIT} on main, " + COMMIT_DATE + " (the pre-review fixes merged at fda21f1, plus the fix that lets records signed before 25d61e2 verify; the first edition was written at b44c612)"],
            ["How it was made", "Every source file, document and web page of the project was read, and the project was run: the tests, the evaluation harness, "
                                "the API and every tab of the website in a real browser. Screenshots are of that running system."],
            ["For", "Anyone who needs to explain, demonstrate or review the project and has no background in banking rules, Prolog or machine learning."]]
    t = Table([[Paragraph(fx(a), S["cellb"]), Paragraph(fx(b), S["cell"])] for a, b in rows], colWidths=[30 * mm, TEXT_W - 30 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    s.append(t)
    s.append(NextPageTemplate("body"))
    s.append(PageBreak())
    return s


def toc():
    t = TableOfContents()
    t.levelStyles = [S["toc1"], S["toc1"], S["toc2"]]
    t.dotsMinLevel = 1
    return [H("Contents", 1) if False else Paragraph(fx("Contents"), S["h1"]), Spacer(1, 4), t]


def main():
    doc = Doc(OUT, pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN, topMargin=20 * mm, bottomMargin=19 * mm,
              title="KisanCert: every layer, every tab, every term", author="", subject="Plain-language guide to the KisanCert project",
              creator="")
    frame = Frame(MARGIN, 19 * mm, TEXT_W, PAGE_H - 39 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="cover", frames=[Frame(MARGIN, 19 * mm, TEXT_W, PAGE_H - 39 * mm, id="c")], onPage=on_cover),
                          PageTemplate(id="body", frames=[frame], onPage=on_page)])
    story = []
    story += cover()
    story += toc()
    story.append(PageBreak())
    story.append(PartMark("Part 1 · The system, layer by layer"))
    story += part1()
    story += part2()
    story.append(PageBreak())
    story.append(PartMark("Part 2 · The website"))
    story += part3()
    story.append(PageBreak())
    story.append(PartMark("Part 3 · Reference"))
    story += part4()
    doc.multiBuild(story)
    import gl_common
    print("wrote", OUT, os.path.getsize(OUT) // 1024, "KB")
    print("characters no font can draw:", sorted(gl_common.MISSING) or "none")


if __name__ == "__main__":
    main()
