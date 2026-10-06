# -*- coding: utf-8 -*-
"""Turn the coloured diagrams into black-and-white line art for the IDF.

Pure 1-bit: no greys, no filled panels, so the form prints cleanly on any
office printer. Panels that were light-on-dark are flipped so their text comes
out black on white, and the panel outline is drawn back as a thin rule.
"""
from PIL import Image, ImageFilter, ImageOps, ImageChops
import numpy as np, os

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, DST = os.path.join(PROJ, "docs/diagrams"), os.path.join(PROJ, "docs/diagrams_bw")
FIGS = ["fig1_architecture", "fig6_temporal", "fig2_gate", "fig3_certificate"]

# A panel counts as light-on-dark when its own background sits below this.
# The L2 box in figure 1 has a background of 122 with white text, so the cut
# has to clear it; the lightest box that holds *dark* text measures 221, so
# there is a wide margin between the two cases.
DARK_PANEL = 140
INK_CUT = 200          # anything below this prints black

os.makedirs(DST, exist_ok=True)
for name in FIGS:
    im = Image.open(os.path.join(SRC, name + ".png"))
    if im.mode in ("RGBA", "LA", "P"):
        bg = Image.new("RGB", im.size, "white")
        im = im.convert("RGBA"); bg.paste(im, mask=im.split()[-1]); im = bg
    gi = ImageOps.grayscale(im)
    g = np.asarray(gi).astype(float)

    # a wide median reports the background a pixel sits on; a Gaussian blur
    # does not, and leaves the panel's own border un-flipped as a black band
    med = np.asarray(gi.filter(ImageFilter.MedianFilter(21))).astype(float)
    pm = Image.fromarray(((med < DARK_PANEL).astype("uint8")) * 255)
    pm = pm.filter(ImageFilter.MaxFilter(5))
    panel = np.asarray(pm) > 128

    # Threshold each panel against its OWN background, not against a global
    # cut. Simply inverting a mid-grey fill leaves it at 133, still below any
    # sensible ink cut, so the panel prints as a solid black rectangle.
    ink = np.where(panel,
                   (g - med) > 40,        # light text sitting on a dark fill
                   g < INK_CUT)           # ordinary dark ink on white
    out = np.where(ink, 0.0, 255.0)

    edge = np.asarray(ImageChops.difference(pm, pm.filter(ImageFilter.MinFilter(3))))
    out[edge > 40] = 0

    p = os.path.join(DST, name + "_bw.png")
    Image.fromarray(out.astype("uint8"), mode="L").convert("1").save(p, optimize=True)
    a = np.asarray(Image.open(p).convert("L"))
    print(f"  {name:20} ink {100-(a>128).mean()*100:5.1f}%  "
          f"greys {(((a>10)&(a<245)).mean()*100):.3f}%  {os.path.getsize(p)//1024} KB")
