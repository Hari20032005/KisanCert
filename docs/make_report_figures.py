# -*- coding: utf-8 -*-
"""Charts for the final project report, drawn from the committed NSS tables.

Palette: slots 1 and 2 of the validated categorical theme (#2a78d6, #eb6834),
checked with the dataviz validator -- lightness band, chroma floor, CVD
separation, normal-vision floor and surface contrast all pass on the light
surface. Two series, so both a legend and direct labels: identity is never
carried by colour alone.
"""
import os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJ)
OUT = os.path.join(PROJ, "docs", "report_figures")
os.makedirs(OUT, exist_ok=True)

BLUE, ORANGE = "#2a78d6", "#eb6834"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#dcdcd8"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 9.5,
    "axes.edgecolor": MUTED,
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": MUTED, "ytick.color": MUTED,
    "figure.facecolor": "white", "axes.facecolor": "white",
})

def style(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.yaxis.grid(True, color=GRID, linewidth=0.7)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)

# ---------------------------------------------------------------- figure 1.1
from src.data.real_sources import institutional_share_by_size_class
import csv

# the published table carries a provenance comment as its first line
path = os.path.join(PROJ, "data/real/nss77_loan_source_by_size_class.csv")
with open(path) as f:
    # the comment line is quoted, so it begins '"#' not '#'
    body = [l for l in f if not l.lstrip().lstrip('"').startswith("#")]
rows = list(csv.DictReader(body))

order, a, b = [], [], []
for row in rows:
    k = (row["size_class_ha"] or "").strip()
    if not k or k.lower().replace(" ", "") in ("allsizes", "all"):
        continue
    order.append(k)
    a.append(float(row["institutional_pct"]))
    b.append(float(row["non_institutional_pct"]))
labels = [k.replace("-", "–") for k in order]

x = range(len(order))
w = 0.38
fig, ax = plt.subplots(figsize=(7.0, 3.5))
r1 = ax.bar([i - w/2 for i in x], a, w, label="Institutional sources (banks, cooperatives)",
            color=BLUE, edgecolor="white", linewidth=1.4)
r2 = ax.bar([i + w/2 for i in x], b, w, label="Moneylenders and other non-institutional",
            color=ORANGE, edgecolor="white", linewidth=1.4)
for rects in (r1, r2):
    for rect in rects:
        h = rect.get_height()
        ax.annotate(f"{h:.0f}", (rect.get_x() + rect.get_width()/2, h),
                    textcoords="offset points", xytext=(0, 3),
                    ha="center", fontsize=8, color=MUTED)
ax.set_xticks(list(x)); ax.set_xticklabels(labels, fontsize=8.5)
ax.set_xlabel("Landholding size class (hectares)", fontsize=9.5, labelpad=7)
ax.set_ylabel("Share of outstanding credit (%)", fontsize=9.5, labelpad=7)
ax.set_ylim(0, 100)
ax.legend(frameon=False, fontsize=8.5, loc="upper center",
          bbox_to_anchor=(0.5, 1.17), ncol=2)
style(ax)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig_credit_gap.png"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("  fig_credit_gap.png")

# ------------------------------------------------- figure: the safety trade-off
# Two measures on different scales would be a dual-axis chart, which is the one
# thing never to draw. Two panels sharing an x-axis instead.
import json
summ = json.load(open(os.path.join(PROJ, "eval/reason_classifier_summary.json")))
curve = summ["confidence_floor"]["curve"]
chosen = summ["confidence_floor"]["coverage_at_floor"]["floor"]
total = curve[0]["actionable_total"]

floors = [c["floor"] for c in curve]
cover = [100.0 * c["actionable_covered_leave_one_group_out"] / total for c in curve]
unsafe = [c["unsafe_leave_one_group_out"] for c in curve]

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.0, 4.4), sharex=True,
                               gridspec_kw={"height_ratios": [1, 1], "hspace": 0.28})
ax1.plot(floors, cover, color=BLUE, linewidth=2, marker="o", markersize=5,
         markeredgecolor="white", markeredgewidth=1.2)
ax1.set_ylabel("Phrases acted on (%)", fontsize=9.5, labelpad=7)
ax1.set_ylim(0, 100)

ax2.plot(floors, unsafe, color=ORANGE, linewidth=2, marker="o", markersize=5,
         markeredgecolor="white", markeredgewidth=1.2)
ax2.set_ylabel("Unsafe decisions", fontsize=9.5, labelpad=7)
ax2.set_xlabel("Confidence floor", fontsize=9.5, labelpad=7)
ax2.set_ylim(0, max(unsafe) * 1.15)

for ax, series, fmt in ((ax1, cover, "{:.0f}%"), (ax2, unsafe, "{:.0f}")):
    style(ax)
    ax.axvline(chosen, color=MUTED, linewidth=1, linestyle=(0, (4, 3)))
    i = floors.index(chosen)
    ax.annotate(fmt.format(series[i]), (chosen, series[i]),
                textcoords="offset points", xytext=(8, 6), fontsize=8.5, color=INK)
ax1.annotate(f"floor adopted: {chosen}", (chosen, 92), textcoords="offset points",
             xytext=(-96, 0), fontsize=8.5, color=MUTED)
fig.savefig(os.path.join(OUT, "fig_floor_tradeoff.png"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("  fig_floor_tradeoff.png")
