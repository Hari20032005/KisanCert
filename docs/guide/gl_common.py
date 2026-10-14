"""Shared styles, helpers and diagrams for the KisanCert layers-and-website guide."""
from __future__ import annotations

import os
from datetime import date

from PIL import Image as PILImage
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, Image, KeepTogether, PageBreak,
                                Paragraph, Spacer, Table, TableStyle)
from reportlab.platypus.flowables import Flowable

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")

#: The commit of main this edition of the guide was written from and checked against.
COMMIT = "2b546d2"
COMMIT_DATE = "14 October 2026"
def _fontdir(*candidates):
    """The first directory that exists. The guide was first built on Linux; LibreOffice
    ships the same Liberation and DejaVu files, so a Mac with LibreOffice builds it too."""
    for d in candidates:
        if os.path.isdir(d):
            return d
    return candidates[0]


_LO_FONTS = "/Applications/LibreOffice.app/Contents/Resources/fonts/truetype/"
LIB = _fontdir("/usr/share/fonts/truetype/liberation/", _LO_FONTS)
DJV = _fontdir("/usr/share/fonts/truetype/dejavu/", _LO_FONTS)

pdfmetrics.registerFont(TTFont("Sans", LIB + "LiberationSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Sans-B", LIB + "LiberationSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sans-I", LIB + "LiberationSans-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Sans-BI", LIB + "LiberationSans-BoldItalic.ttf"))
pdfmetrics.registerFont(TTFont("Mono", LIB + "LiberationMono-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Mono-B", LIB + "LiberationMono-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu", DJV + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-B", DJV + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DejaVuMono", DJV + "DejaVuSansMono.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("Sans", normal="Sans", bold="Sans-B", italic="Sans-I", boldItalic="Sans-BI")
registerFontFamily("Mono", normal="Mono", bold="Mono-B", italic="Mono", boldItalic="Mono-B")

_SANS_GLYPHS = set(pdfmetrics.getFont("Sans").face.charToGlyph)
_DJV_GLYPHS = set(pdfmetrics.getFont("DejaVu").face.charToGlyph)

# colours, matched to the website's green theme
INK = colors.HexColor("#0e1a14")
INK2 = colors.HexColor("#46584e")
INK3 = colors.HexColor("#7b8d83")
LINE = colors.HexColor("#d3e0d5")
GREEN = colors.HexColor("#2d6a4f")
GREEN_SOFT = colors.HexColor("#e6f0ea")
GREEN_MID = colors.HexColor("#95d5b2")
AMBER = colors.HexColor("#a8701c")
AMBER_SOFT = colors.HexColor("#f8efe0")
RED = colors.HexColor("#b3342a")
RED_SOFT = colors.HexColor("#f6e4e1")
BLUE = colors.HexColor("#2a5d8f")
BLUE_SOFT = colors.HexColor("#e5eef7")
GREY_SOFT = colors.HexColor("#f2f5f3")
ORANGE = colors.HexColor("#b0702c")

PAGE_W, PAGE_H = A4
MARGIN = 18 * mm
TEXT_W = PAGE_W - 2 * MARGIN


MISSING: set = set()   # characters neither font can draw: they would render as boxes


def fx(text: str) -> str:
    """Route any character Liberation Sans lacks (rupee, arrows, ticks) through
    DejaVu, so nothing renders as a black box."""
    out, i = [], 0
    in_tag = False
    for ch in text:
        if ch == "<":
            in_tag = True
        if not in_tag and ord(ch) >= 128 and ord(ch) not in _SANS_GLYPHS and ord(ch) not in _DJV_GLYPHS:
            MISSING.add(ch)
        if in_tag or ord(ch) in _SANS_GLYPHS or ord(ch) < 128 or ord(ch) not in _DJV_GLYPHS:
            out.append(ch)
        else:
            out.append(f'<font name="DejaVu">{ch}</font>')
        if ch == ">":
            in_tag = False
    return "".join(out)


def st(name, **kw):
    base = dict(fontName="Sans", fontSize=10, leading=14.6, textColor=INK,
                spaceAfter=6, alignment=TA_LEFT)
    base.update(kw)
    return ParagraphStyle(name, **base)


S = {
    "title": st("title", fontName="Sans-B", fontSize=30, leading=35, textColor=GREEN, spaceAfter=8),
    "sub": st("sub", fontSize=14, leading=19, textColor=INK2, spaceAfter=16),
    "h1": st("h1", fontName="Sans-B", fontSize=21, leading=26, textColor=GREEN, spaceBefore=12, spaceAfter=10, keepWithNext=1),
    "h2": st("h2", fontName="Sans-B", fontSize=13.5, leading=18, textColor=INK, spaceBefore=14, spaceAfter=5, keepWithNext=1),
    "h3": st("h3", fontName="Sans-B", fontSize=10.5, leading=14, textColor=GREEN, spaceBefore=9, spaceAfter=3, keepWithNext=1),
    "body": st("body"),
    "lead": st("lead", fontSize=11.5, leading=17, textColor=INK2, spaceAfter=10),
    "bullet": st("bullet", leftIndent=14, bulletIndent=3, spaceAfter=3.5),
    "num": st("num", leftIndent=16, bulletIndent=2, spaceAfter=4),
    "code": st("code", fontName="Mono", fontSize=7.5, leading=10.4, leftIndent=8, spaceBefore=2, spaceAfter=7,
               backColor=GREY_SOFT, borderPadding=(4, 5, 4, 5)),
    "cap": st("cap", fontSize=8.6, leading=11.8, textColor=INK3, spaceAfter=10, spaceBefore=2),
    "cell": st("cell", fontSize=8.8, leading=11.8, spaceAfter=0),
    "cellb": st("cellb", fontName="Sans-B", fontSize=8.8, leading=11.8, spaceAfter=0),
    "cellh": st("cellh", fontName="Sans-B", fontSize=8.2, leading=10.6, spaceAfter=0, textColor=colors.white),
    "cellm": st("cellm", fontName="Mono", fontSize=8.2, leading=11, spaceAfter=0),
    "small": st("small", fontSize=8.6, leading=11.8, textColor=INK2),
    "toc1": st("toc1", fontName="Sans-B", fontSize=9.8, leading=12.6, spaceBefore=3.5, spaceAfter=0),
    "toc2": st("toc2", fontSize=8.6, leading=11, leftIndent=14, textColor=INK2, spaceAfter=0),
    "center": st("center", alignment=TA_CENTER),
}


def P(text, style="body"):
    return Paragraph(fx(text), S[style])


def Bl(items, style="bullet"):
    return [Paragraph(fx(t), S[style], bulletText="•") for t in items]


def Nl(items):
    return [Paragraph(fx(t), S["num"], bulletText=f"{i}.") for i, t in enumerate(items, 1)]


def Code(text):
    esc = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>").replace(" ", "&nbsp;")
    return Paragraph(fx(esc), S["code"])


class H(Paragraph):
    """A heading that tells the document template where it is, for the contents page."""
    def __init__(self, text, level):
        self.level = level
        self.plain = text
        super().__init__(fx(text), S[f"h{level}"])


def H1(text, hard=False):
    """A major heading. Starts a new page when little room is left, so short sections do not leave
    half-empty pages; `hard` always starts a new page."""
    return [PageBreak() if hard else CondPageBreak(105 * mm), H(text, 1)]


def H2(text):
    return [CondPageBreak(70 * mm), H(text, 2)]


def H3(text):
    return [CondPageBreak(75 * mm), Paragraph(fx(text), S["h3"])]


def T(rows, widths, header=True, mono_cols=(), bold_first=False, zebra=True, fs=None):
    """rows: list of lists of strings. widths in mm."""
    data = []
    for r, row in enumerate(rows):
        cells = []
        for c, v in enumerate(row):
            if isinstance(v, Flowable) or isinstance(v, Paragraph):
                cells.append(v)
                continue
            if header and r == 0:
                cells.append(Paragraph(fx(str(v)), S["cellh"]))
            elif c in mono_cols:
                cells.append(Paragraph(fx(str(v)), S["cellm"]))
            elif bold_first and c == 0:
                cells.append(Paragraph(fx(str(v)), S["cellb"]))
            else:
                cells.append(Paragraph(fx(str(v)), S["cell"]))
        data.append(cells)
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1 if header else 0)
    style = [("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
             ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
             ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE)]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), GREEN)]
    if zebra:
        for r in range(1 if header else 0, len(data)):
            if (r % 2) == 0:
                style.append(("BACKGROUND", (0, r), (-1, r), GREY_SOFT))
    t.setStyle(TableStyle(style))
    # A short table is kept on one page; a tall one may split between rows (its header
    # repeats), because keeping a 100 mm table whole leaves a hole at the foot of the
    # previous page.
    _, height = t.wrap(sum(widths) * mm, 10000 * mm)
    if len(rows) <= 10 and height <= 70 * mm:
        return KeepTogether([t, Spacer(1, 7)])
    t.spaceAfter = 8
    return t


KINDS = {
    "words": ("IN PLAIN WORDS", GREEN, GREEN_SOFT),
    "example": ("REAL EXAMPLE", BLUE, BLUE_SOFT),
    "limit": ("LIMIT", AMBER, AMBER_SOFT),
    "bug": ("PROBLEM FOUND", RED, RED_SOFT),
    "why": ("WHY IT MATTERS", GREEN, GREEN_SOFT),
    "note": ("NOTE", INK2, GREY_SOFT),
}


def Callout(kind, body, title=None):
    label, edge, fill = KINDS[kind]
    head = Paragraph(fx(f'<font name="Sans-B" size="7.8" color="{edge.hexval()}">{title or label}</font>'),
                     st("ch", fontSize=8, leading=10, spaceAfter=2))
    paras = [head] + [Paragraph(fx(b), st("cb", fontSize=9.6, leading=14, spaceAfter=3)) for b in
                      (body if isinstance(body, (list, tuple)) else [body])]
    t = Table([[paras]], colWidths=[TEXT_W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), fill),
                           ("LINEBEFORE", (0, 0), (0, -1), 3, edge),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return [Spacer(1, 3), t, Spacer(1, 7)]


def fig(path, width_mm, caption=None, max_h_mm=225, crop=None):
    full = path if os.path.isabs(path) else os.path.join(IMG, path)
    if crop:
        im = PILImage.open(full)
        w, h = im.size
        box = (0, int(h * crop[0]), w, int(h * crop[1]))
        import tempfile
        tmp = os.path.join(tempfile.gettempdir(), f"crop_{os.path.basename(full)}_{crop[0]}_{crop[1]}.png")
        im.crop(box).save(tmp)
        full = tmp
    w, h = PILImage.open(full).size
    wmm = width_mm
    hmm = wmm * h / w
    if hmm > max_h_mm:
        wmm, hmm = max_h_mm * w / h, max_h_mm
    img = Image(full, width=wmm * mm, height=hmm * mm)
    img.hAlign = "CENTER"
    box = Table([[img]], colWidths=[min(TEXT_W, (wmm + 2) * mm)])
    box.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 1),
                             ("RIGHTPADDING", (0, 0), (-1, -1), 1), ("TOPPADDING", (0, 0), (-1, -1), 1),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    box.hAlign = "CENTER"
    out = [box]
    if caption:
        out.append(Paragraph(fx(caption), S["cap"]))
    return [KeepTogether(out)]


def side_by_side(items, widths_mm, caption=None, gap_mm=4):
    """items: list of (path, crop|None). Images scaled to widths."""
    cells = []
    for (path, crop), w in zip(items, widths_mm):
        full = os.path.join(IMG, path)
        if crop:
            im = PILImage.open(full)
            iw, ih = im.size
            import tempfile
            tmp = os.path.join(tempfile.gettempdir(), f"sbs_{os.path.basename(full)}_{crop[0]}_{crop[1]}.png")
            im.crop((0, int(ih * crop[0]), iw, int(ih * crop[1]))).save(tmp)
            full = tmp
        iw, ih = PILImage.open(full).size
        cells.append(Image(full, width=w * mm, height=w * mm * ih / iw))
    t = Table([cells], colWidths=[(w + gap_mm) * mm for w in widths_mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    t.hAlign = "CENTER"
    out = [t]
    if caption:
        out.append(Paragraph(fx(caption), S["cap"]))
    return [KeepTogether(out)]


# ---------------------------------------------------------------------------
# Diagrams
# ---------------------------------------------------------------------------
def _box(d, x, y, w, h, text_lines, fill=GREEN_SOFT, stroke=GREEN, fs=8.6, bold_first=True, text_color=INK):
    d.add(Rect(x, y, w, h, rx=4, ry=4, fillColor=fill, strokeColor=stroke, strokeWidth=0.9))
    n = len(text_lines)
    lh = fs + 2.4
    top = y + h / 2 + (n - 1) * lh / 2 - fs * 0.32
    for i, line in enumerate(text_lines):
        f = "Sans-B" if (i == 0 and bold_first) else "Sans"
        d.add(String(x + w / 2, top - i * lh, line, fontName=f, fontSize=fs, fillColor=text_color, textAnchor="middle"))


def _arrow(d, x1, y1, x2, y2, color=INK2, label=None, label_dx=4, label_dy=2):
    d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=1.1))
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    a = 4.2
    p1 = (x2 - a * math.cos(ang - 0.45), y2 - a * math.sin(ang - 0.45))
    p2 = (x2 - a * math.cos(ang + 0.45), y2 - a * math.sin(ang + 0.45))
    d.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=color, strokeColor=color))
    if label:
        d.add(String((x1 + x2) / 2 + label_dx, (y1 + y2) / 2 + label_dy, label, fontName="Sans-B", fontSize=7.6, fillColor=color))


def ground_flow():
    W, Hh = TEXT_W, 108 * mm
    d = Drawing(W, Hh)
    # coordinates in points
    _box(d, 0, 92 * mm, 62 * mm, 13 * mm, ["The lender refused", "Did it record a reason?"], GREY_SOFT, INK3)
    _box(d, 118 * mm, 92 * mm, 56 * mm, 13 * mm, ["No reason recorded", "ask the risk model"], AMBER_SOFT, AMBER)
    _arrow(d, 62 * mm, 98.5 * mm, 118 * mm, 98.5 * mm, AMBER, "NO", -4, 3)
    _box(d, 118 * mm, 70 * mm, 56 * mm, 15 * mm, ["ground = model's top driver", "source: model_attribution", "marked INFERRED"], AMBER_SOFT, AMBER, fs=8)
    _arrow(d, 146 * mm, 92 * mm, 146 * mm, 85 * mm, AMBER)
    _box(d, 0, 66 * mm, 62 * mm, 16 * mm, ["Is the text an exact code", "in REASON_CODE_MAP", "(or a fact name)?"], GREY_SOFT, INK3)
    _arrow(d, 31 * mm, 92 * mm, 31 * mm, 82 * mm, INK2, "YES", 3, -1)
    _box(d, 118 * mm, 44 * mm, 56 * mm, 15 * mm, ["ground = the mapped ground", "source: recorded_reason_code", "NOT inferred"], GREEN_SOFT, GREEN, fs=8)
    _arrow(d, 62 * mm, 74 * mm, 146 * mm, 59 * mm, GREEN, "YES", -30, 6)
    _box(d, 0, 38 * mm, 62 * mm, 21 * mm, ["Text classifier reads it", "top class landholding or", "credit_score AND", "probability >= 0.99?"], GREY_SOFT, INK3)
    _arrow(d, 31 * mm, 66 * mm, 31 * mm, 59 * mm, INK2, "NO", 3, 0)
    _box(d, 118 * mm, 20 * mm, 56 * mm, 15 * mm, ["ground = landholding or", "credit_score, from the text", "source: classified_from_text"], BLUE_SOFT, BLUE, fs=8)
    _arrow(d, 62 * mm, 52 * mm, 146 * mm, 35 * mm, BLUE, "YES", -34, 8)
    _box(d, 0, 6 * mm, 90 * mm, 22 * mm, ["The classifier ABSTAINS", "the text passes through unchanged (still 'recorded_reason_code')", "no rule matches it, so the refusal stands: exactly as before"], AMBER_SOFT, AMBER, fs=7.8)
    _arrow(d, 31 * mm, 38 * mm, 31 * mm, 28 * mm, AMBER, "NO", 3, 0)
    d.add(String(0, 0, "Order of preference is fixed: a recorded code always beats the classifier, and the classifier always beats the model. (GROUND_SOURCE_RANK 3 > 2 > 1)",
                 fontName="Sans-I", fontSize=7.8, fillColor=INK3))
    return d


# registry windows: (tag, from, until or None, kind)
INSTR = [
    ("COLL-10", "2010-06-18", "2019-02-07", "rbi"), ("PSL-16", "2016-07-07", "2020-09-04", "rbi"),
    ("KCC-MC", "2018-07-04", "2027-01-01", "rbi"), ("COLL-19", "2019-02-07", "2025-01-01", "rbi"),
    ("KA-ADV", "2020-01-01", None, "state"), ("PSL-20", "2020-09-04", "2025-04-01", "rbi"),
    ("MISS-2425", "2024-04-01", "2025-04-01", "rbi"), ("MH-ADV", "2024-06-25", None, "state"),
    ("COLL-24", "2025-01-01", None, "rbi"), ("PSL-25", "2025-04-01", None, "rbi"),
    ("MISS-2526", "2025-04-01", None, "rbi"), ("KCC-D26", "2027-01-01", None, "rbi"),
]


def timeline():
    W, Hh = TEXT_W, 92 * mm
    d = Drawing(W, Hh)
    x0, x1 = 24 * mm, W - 3 * mm
    y_top = Hh - 6 * mm
    rowh = 5.6 * mm
    y0 = date(2010, 1, 1).toordinal(); y1 = date(2028, 6, 1).toordinal()

    def X(iso):
        yy, mm_, dd = map(int, iso.split("-"))
        return x0 + (date(yy, mm_, dd).toordinal() - y0) / (y1 - y0) * (x1 - x0)

    for yr in range(2010, 2029, 2):
        xx = X(f"{yr}-01-01")
        d.add(Line(xx, 8 * mm, xx, y_top + 2 * mm, strokeColor=LINE, strokeWidth=0.5))
        d.add(String(xx, 3 * mm, str(yr), fontName="Sans", fontSize=7.4, fillColor=INK3, textAnchor="middle"))
    for i, (tag, a, b, kind) in enumerate(INSTR):
        y = y_top - (i + 1) * rowh
        d.add(String(x0 - 2 * mm, y + 1.2 * mm, tag, fontName="Mono-B", fontSize=7.6, fillColor=INK, textAnchor="end"))
        xa = X(a); xb = X(b) if b else x1
        col = ORANGE if kind == "state" else GREEN
        d.add(Rect(xa, y, xb - xa, rowh * 0.62, rx=1.5, ry=1.5, fillColor=col, strokeColor=col))
        if b is None:
            d.add(String(xb - 1.5 * mm, y + 1.1 * mm, "open", fontName="Sans-B", fontSize=6.6, fillColor=colors.white, textAnchor="end"))
    for iso, label, col in (("2018-01-01", "18 Jan 2018", BLUE), ("2024-06-01", "1 Jun 2024", INK2), ("2026-09-01", "1 Sep 2026", RED)):
        xx = X(iso)
        d.add(Line(xx, 8 * mm, xx, y_top + 2 * mm, strokeColor=col, strokeWidth=1.1, strokeDashArray=[3, 2]))
        d.add(String(xx + 1.2 * mm, y_top + 3 * mm, label, fontName="Sans-B", fontSize=7.4, fillColor=col))
    return d


def nss_chart():
    from src.data import real_sources as rs
    inst = rs.institutional_share_by_size_class()
    ml = rs.moneylender_share_by_size_class()
    names = rs.SIZE_CLASS_NAMES
    W = TEXT_W; rowh = 8.4 * mm
    Hh = (len(names) + 1) * rowh + 12 * mm
    d = Drawing(W, Hh)
    x0, x1 = 24 * mm, W - 40 * mm
    d.add(String(x0, Hh - 5 * mm, "bank, co-operative or SHG", fontName="Sans-B", fontSize=7.8, fillColor=GREEN))
    d.add(String(x0 + 56 * mm, Hh - 5 * mm, "everyone else", fontName="Sans-B", fontSize=7.8, fillColor=ORANGE))
    for i, c in enumerate(names):
        y = Hh - 9 * mm - (i + 1) * rowh
        a = inst[c]
        d.add(String(x0 - 2 * mm, y + 1.8 * mm, c + " ha", fontName="Mono-B" if c in ("<0.01", "4.01-10.00") else "Mono",
                     fontSize=7.8, fillColor=INK, textAnchor="end"))
        wa = (x1 - x0) * a
        d.add(Rect(x0, y, wa, rowh * 0.66, fillColor=GREEN, strokeColor=GREEN))
        d.add(Rect(x0 + wa, y, (x1 - x0) - wa, rowh * 0.66, fillColor=ORANGE, strokeColor=ORANGE))
        d.add(String(x0 + 2 * mm, y + 1.9 * mm, f"{a * 100:.1f}%", fontName="Sans-B", fontSize=7.6, fillColor=colors.white))
        d.add(String(x1 + 2 * mm, y + 1.9 * mm, f"{ml[c] * 100:.1f}% moneylender", fontName="Sans", fontSize=7.4, fillColor=INK2))
    return d


def chain_diagram():
    W, Hh = TEXT_W, 56 * mm
    d = Drawing(W, Hh)
    bw, bh = 50 * mm, 34 * mm
    xs = [0, 62 * mm, 124 * mm]
    labels = [("Certificate #1", "hash  A1b2…", "prev_hash  0000…", "(genesis)"),
              ("Certificate #2", "hash  C3d4…", "prev_hash  A1b2…", "signed"),
              ("Certificate #3", "hash  E5f6…", "prev_hash  C3d4…", "signed")]
    for x, (a, b, c, e) in zip(xs, labels):
        d.add(Rect(x, 14 * mm, bw, bh, rx=4, ry=4, fillColor=GREEN_SOFT, strokeColor=GREEN, strokeWidth=0.9))
        d.add(String(x + 3 * mm, 14 * mm + bh - 6 * mm, a, fontName="Sans-B", fontSize=9, fillColor=INK))
        d.add(String(x + 3 * mm, 14 * mm + bh - 13 * mm, b, fontName="Mono", fontSize=8, fillColor=GREEN))
        d.add(String(x + 3 * mm, 14 * mm + bh - 19.5 * mm, c, fontName="Mono", fontSize=8, fillColor=INK2))
        d.add(String(x + 3 * mm, 14 * mm + bh - 27 * mm, e, fontName="Sans-I", fontSize=7.8, fillColor=INK3))
    for i in range(2):
        _arrow(d, xs[i] + bw, 14 * mm + 14 * mm, xs[i + 1], 14 * mm + 14 * mm, GREEN)
    d.add(String(xs[0] + bw + 1 * mm, 14 * mm + 17 * mm, "linked", fontName="Sans-B", fontSize=7, fillColor=GREEN))
    d.add(String(xs[1] + bw + 1 * mm, 14 * mm + 17 * mm, "linked", fontName="Sans-B", fontSize=7, fillColor=GREEN))
    d.add(String(0, 6 * mm, "Each record's hash covers its own contents AND the previous record's hash. Change any word in #1 and #1's hash changes;",
                 fontName="Sans", fontSize=7.8, fillColor=INK2))
    d.add(String(0, 1.6 * mm, "then #2's stored prev_hash no longer matches, and so on down the chain. Every hash is also signed with the issuer's private key.",
                 fontName="Sans", fontSize=7.8, fillColor=INK2))
    return d


def floor_chart():
    rows = [("no_land_title  (exact code)", 1.000, "landholding", "exact code, never reaches the classifier"),
            ("Adangal does not show applicant as cultivator", 0.997, "landholding", "acts"),
            ("Applicant could not furnish land ownership documents", 0.994, "landholding", "acts"),
            ("CIBIL below cut-off", 0.994, "credit_score", "acts"),
            ("patta not available", 0.987, "landholding", "ABSTAINS: right ground, not sure enough"),
            ("NOC not provided from cooperative society", 0.979, "other", "ABSTAINS: not a ground the rules test"),
            ("Funds not available", 0.969, "other", "ABSTAINS: not a ground the rules test")]
    W = TEXT_W; rowh = 8 * mm
    Hh = len(rows) * rowh + 14 * mm
    d = Drawing(W, Hh)
    x0, x1 = 78 * mm, W - 36 * mm
    lo, hi = 0.90, 1.0
    X = lambda p: x0 + (p - lo) / (hi - lo) * (x1 - x0)
    for tick in (0.90, 0.92, 0.94, 0.96, 0.98, 1.00):
        d.add(Line(X(tick), 6 * mm, X(tick), Hh - 7 * mm, strokeColor=LINE, strokeWidth=0.5))
        d.add(String(X(tick), 2 * mm, f"{tick:.2f}", fontName="Sans", fontSize=7, fillColor=INK3, textAnchor="middle"))
    for i, (t, p, cls, verdict) in enumerate(rows):
        y = Hh - 8 * mm - (i + 1) * rowh + 1.5 * mm
        d.add(String(x0 - 2 * mm, y + 1.5 * mm, t if len(t) < 40 else t[:38] + "…", fontName="Sans", fontSize=7.6, fillColor=INK, textAnchor="end"))
        acts = p >= 0.99 and cls != "other"
        col = GREEN if acts else AMBER
        d.add(Rect(x0, y, X(p) - x0, rowh * 0.55, fillColor=col, strokeColor=col))
        d.add(String(X(p) + 1.5 * mm, y + 1.2 * mm, f"{p:.3f}  {cls}", fontName="Sans-B", fontSize=7, fillColor=col))
    d.add(Line(X(0.99), 5 * mm, X(0.99), Hh - 5 * mm, strokeColor=RED, strokeWidth=1.4, strokeDashArray=[3, 2]))
    d.add(String(X(0.99), Hh - 4.2 * mm, "floor 0.99", fontName="Sans-B", fontSize=7.8, fillColor=RED, textAnchor="middle"))
    return d


def gate_table():
    rows = [["The lender decided", "Does the refusal rest on a ground the rules forbid?", "Final outcome", "Gated?"],
            ["deny", "YES (e.g. no land title for a tenant farmer)", "mandatory_review", "yes: blocked"],
            ["deny", "no (e.g. a genuine prior default)", "deny (stands)", "no"],
            ["approve", "not applicable", "approve", "no: never touched"]]
    return T(rows, [34, 78, 36, 26])
