"""Render .excalidraw JSON to PNG with PIL.

The skill's bundled renderer loads Excalidraw from a CDN inside a headless browser,
which hangs on this machine. The diagrams here use a small, known element vocabulary
(rectangle, ellipse, diamond, line, arrow, text), so drawing them directly is faster
and has no network dependency. The .excalidraw files stay canonical and can still be
opened and edited at excalidraw.com.

Usage:  python3 render.py fig1_architecture.excalidraw [...]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SS = 2                 # supersampling factor
PAD = 40               # padding around content
MONO = "/System/Library/Fonts/Menlo.ttc"
FALLBACK = "/System/Library/Fonts/Supplemental/Arial.ttf"

_font_cache: dict[int, ImageFont.FreeTypeFont] = {}


def font(size: int) -> ImageFont.FreeTypeFont:
    px = max(1, int(size * SS))
    if px not in _font_cache:
        try:
            _font_cache[px] = ImageFont.truetype(MONO, px)
        except OSError:
            _font_cache[px] = ImageFont.truetype(FALLBACK, px)
    return _font_cache[px]


def bounds(elements: list[dict]) -> tuple[float, float, float, float]:
    xs0, ys0, xs1, ys1 = [], [], [], []
    for e in elements:
        if e.get("isDeleted"):
            continue
        x, y = e.get("x", 0), e.get("y", 0)
        w, h = e.get("width", 0), e.get("height", 0)
        if e["type"] in ("arrow", "line"):
            pts = e.get("points", [[0, 0]])
            for px, py in pts:
                xs0.append(x + px); ys0.append(y + py)
                xs1.append(x + px); ys1.append(y + py)
        else:
            xs0.append(x); ys0.append(y)
            xs1.append(x + w); ys1.append(y + h)
    return min(xs0), min(ys0), max(xs1), max(ys1)


def rgb(c: str | None, default=(0, 0, 0)):
    if not c or c == "transparent":
        return None
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    try:
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return default


def draw_arrowhead(d: ImageDraw.ImageDraw, x0, y0, x1, y1, color, width):
    """Filled triangular head at (x1,y1) pointing away from (x0,y0)."""
    ang = math.atan2(y1 - y0, x1 - x0)
    size = max(9 * SS, width * 4)
    spread = math.radians(26)
    p1 = (x1, y1)
    p2 = (x1 - size * math.cos(ang - spread), y1 - size * math.sin(ang - spread))
    p3 = (x1 - size * math.cos(ang + spread), y1 - size * math.sin(ang + spread))
    d.polygon([p1, p2, p3], fill=color)


def wrap_lines(text: str) -> list[str]:
    return text.split("\n")


def render(path: Path) -> Path:
    data = json.loads(path.read_text())
    els = [e for e in data.get("elements", []) if not e.get("isDeleted")]
    if not els:
        raise SystemExit(f"no elements in {path}")

    x0, y0, x1, y1 = bounds(els)
    W = int((x1 - x0 + 2 * PAD) * SS)
    H = int((y1 - y0 + 2 * PAD) * SS)
    bg = rgb(data.get("appState", {}).get("viewBackgroundColor", "#ffffff")) or (255, 255, 255)

    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)

    def T(x, y):
        return ((x - x0 + PAD) * SS, (y - y0 + PAD) * SS)

    # containers first, then arrows/lines, then text on top
    order = {"rectangle": 0, "ellipse": 0, "diamond": 0, "line": 1, "arrow": 1, "text": 2}
    for e in sorted(els, key=lambda e: order.get(e["type"], 1)):
        t = e["type"]
        sw = max(1, int(e.get("strokeWidth", 1) * SS))
        stroke = rgb(e.get("strokeColor"))
        fill = rgb(e.get("backgroundColor"))

        if t == "rectangle":
            a = T(e["x"], e["y"]); b = T(e["x"] + e["width"], e["y"] + e["height"])
            r = 10 * SS if e.get("roundness") else 0
            d.rounded_rectangle([a, b], radius=r, fill=fill, outline=stroke, width=sw)

        elif t == "ellipse":
            a = T(e["x"], e["y"]); b = T(e["x"] + e["width"], e["y"] + e["height"])
            d.ellipse([a, b], fill=fill, outline=stroke, width=sw)

        elif t == "diamond":
            cx, cy = e["x"] + e["width"] / 2, e["y"] + e["height"] / 2
            pts = [T(cx, e["y"]), T(e["x"] + e["width"], cy),
                   T(cx, e["y"] + e["height"]), T(e["x"], cy)]
            d.polygon(pts, fill=fill, outline=stroke)
            for i in range(4):  # thicken the outline
                d.line([pts[i], pts[(i + 1) % 4]], fill=stroke, width=sw)

        elif t in ("line", "arrow"):
            pts = [T(e["x"] + px, e["y"] + py) for px, py in e.get("points", [])]
            if len(pts) >= 2:
                d.line(pts, fill=stroke, width=sw, joint="curve")
                if t == "arrow" and e.get("endArrowhead"):
                    draw_arrowhead(d, *pts[-2], *pts[-1], stroke, sw)
                if t == "arrow" and e.get("startArrowhead"):
                    draw_arrowhead(d, *pts[1], *pts[0], stroke, sw)

        elif t == "text":
            f = font(e.get("fontSize", 16))
            col = stroke or (0, 0, 0)
            lines = wrap_lines(e.get("text", ""))
            lh = e.get("fontSize", 16) * e.get("lineHeight", 1.25) * SS
            align = e.get("textAlign", "left")

            if e.get("containerId"):
                # centre the block inside its container
                cont = next((c for c in els if c.get("id") == e["containerId"]), None)
                if cont:
                    cx = cont["x"] + cont["width"] / 2
                    cy = cont["y"] + cont["height"] / 2
                    total = len(lines) * lh
                    sy = T(cx, cy)[1] - total / 2
                    for i, ln in enumerate(lines):
                        tw = d.textlength(ln, font=f)
                        d.text((T(cx, cy)[0] - tw / 2, sy + i * lh), ln, font=f, fill=col)
                    continue

            ax, ay = T(e["x"], e["y"])
            for i, ln in enumerate(lines):
                tw = d.textlength(ln, font=f)
                px = ax
                if align == "center":
                    px = ax + (e.get("width", 0) * SS - tw) / 2
                elif align == "right":
                    px = ax + e.get("width", 0) * SS - tw
                d.text((px, ay + i * lh), ln, font=f, fill=col)

    out = path.with_suffix(".png")
    img.resize((W // SS, H // SS), Image.LANCZOS).save(out, "PNG")
    return out


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        p = render(Path(arg))
        print(f"rendered {p.name}  ({p.stat().st_size // 1024} KB)")
