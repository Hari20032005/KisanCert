# -*- coding: utf-8 -*-
"""Greyscale figures for a black-and-white print.

A plain luminance conversion is not enough: the diagrams distinguish regions by
hue, and several of those hues land on nearly the same grey. Measured before
writing this, fig5_class had six pairs of fills that collided and fig2_gate had
five -- and in fig2_gate the colliding pair was the one that matters, the box
for a lawful ground against the box for an unlawful one.

So the *dominant* fills are clustered first, then spread across a band of
well-separated greys; every minor colour (anti-aliasing, shadows) is snapped to
whichever dominant fill it is nearest. Clustering first matters: ranking every
quantised colour instead produced ~118 groups, which spread so finely that the
important pair collided again.

Text stays black, the page stays white, and reversed code blocks become dark
grey rather than solid black so they print without flooding the page.
"""
import os, glob
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(HERE, "figures_bw")
SRC  = [*sorted(glob.glob(os.path.join(HERE, "diagrams", "*.png"))),
        *sorted(glob.glob(os.path.join(HERE, "review2_figures", "*.png")))]

PAPER_MIN  = 0.93    # at or above this is the page
INK_MAX    = 0.38    # at or below this is a glyph or a rule
PANEL_DARK = 0.34    # a *neighbourhood* this dark is a reversed panel
LO, HI     = 0.56, 0.92   # fills live here, light enough for black text on them
MAX_FILLS  = 6
MIN_SHARE  = 0.004


def luminance(a):
    a = np.asarray(a, dtype=np.float64) / 255.0
    return 0.2126*a[..., 0] + 0.7152*a[..., 1] + 0.0722*a[..., 2]


def convert(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im)
    lum = luminance(a)
    out = np.empty_like(lum)

    # A dark pixel is a glyph if its surroundings are light, and part of a
    # reversed panel if its surroundings are dark too. Without this the
    # anti-aliased edges of text sitting on a coloured fill were being snapped
    # to a fill grey, which turned black text grey-on-grey.
    blur = np.asarray(im.convert("L").filter(ImageFilter.BoxBlur(7)),
                      dtype=np.float64) / 255.0
    panel = blur <= PANEL_DARK

    paper = (lum >= PAPER_MIN) & ~panel
    ink   = (lum <= INK_MAX) & ~panel
    mid   = ~paper & ~ink & ~panel

    out[paper] = 1.0
    out[ink]   = 0.0
    # inside a reversed panel keep the contrast but lift the background off
    # solid black, so it prints without flooding the page
    if panel.any():
        pl = lum[panel]
        out[panel] = np.where(pl > 0.45, 1.0, 0.17)

    if mid.any():
        px = a[mid].astype(np.float64)
        q  = (px // 28).astype(np.int16)
        keys, inv, counts = np.unique(q, axis=0, return_inverse=True,
                                      return_counts=True)
        share = counts / counts.sum()
        dom = np.argsort(-share)[:MAX_FILLS]
        dom = dom[share[dom] >= MIN_SHARE]
        if len(dom) == 0:
            dom = np.argsort(-share)[:1]
        centres = keys[dom].astype(np.float64) * 28 + 14
        order = np.argsort(luminance(centres))
        n = max(len(dom) - 1, 1)
        grey = np.empty(len(dom))
        for pos, gi in enumerate(order):
            grey[gi] = LO + (HI - LO) * (pos / n)
        allc = keys.astype(np.float64) * 28 + 14
        d = ((allc[:, None, :] - centres[None, :, :]) ** 2).sum(axis=2)
        out[mid] = grey[np.argmin(d, axis=1)][inv]
        used, greys = len(dom), sorted(set(np.round(grey, 3)))
    else:
        used, greys = 0, []

    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), mode="L") \
         .save(os.path.join(OUT, os.path.basename(path)))
    return used, greys


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for p in SRC:
        n, greys = convert(p)
        gaps = [round(greys[i+1]-greys[i], 3) for i in range(len(greys)-1)]
        ok = "OK" if (not gaps or min(gaps) >= 0.08) else "TIGHT"
        print(f"  {os.path.basename(p):36} {n} fills -> greys {greys}  {ok}")
