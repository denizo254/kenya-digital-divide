"""Charts for the article. Reads data/clean/, writes charts/*.png at 200 dpi.

Palette: validated categorical slots 1-2 (blue #2a78d6 / orange #eb6834) and the
blue sequential ramp. Light surface throughout, with an opaque background so the
PNGs stay legible wherever they are embedded.
"""

import pathlib

import matplotlib as mpl
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "charts"
OUT.mkdir(exist_ok=True)

# ---- design tokens -------------------------------------------------------
SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"
S1 = "#2a78d6"   # categorical slot 1 - women
S2 = "#eb6834"   # categorical slot 2 - men
SEQ_HI = "#184f95"
SEQ_LO = "#9ec5f4"

mpl.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans", "sans-serif"],
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
    "text.color": INK,
    "axes.labelcolor": INK2,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.edgecolor": AXIS,
    "axes.linewidth": 0.8,
    "font.size": 10,
})

nat = pd.read_csv(CLEAN / "national.csv", index_col=0)
c = pd.read_csv(CLEAN / "counties_digital.csv")


def strip(ax, keep=("left",)):
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(side in keep)


def title(ax, head, sub, gap=0.055):
    """Title and subtitle as stacked axes-relative text.

    set_title() + a text() call fight over the same band and collide once the
    figure is tall; placing both explicitly keeps the spacing fixed.
    """
    ax.text(0, 1 + gap * 2, head, transform=ax.transAxes, fontsize=13.5,
            fontweight="bold", color=INK, va="bottom", ha="left")
    ax.text(0, 1 + gap * 0.55, sub, transform=ax.transAxes, fontsize=10,
            color=INK2, va="bottom", ha="left")


def nice(name):
    """'MURANG'A' -> \"Murang'a\" ; 'TAITA/TAVETA' -> 'Taita/Taveta'."""
    out = []
    cap = True
    for ch in name.lower():
        if cap and ch.isalpha():
            out.append(ch.upper())
            cap = False
        else:
            out.append(ch)
        if ch in " /-":
            cap = True
    return "".join(out)


SRC = ("Source: 2019 Kenya Population and Housing Census, Volume IV (KNBS). "
       "Population aged 3 and above.")

# =========================================================================
# 1. The headline: same device, different use
# =========================================================================
fig, ax = plt.subplots(figsize=(8.4, 3.5))
K = nat.loc["Kenya"]
rows = [("Owns a mobile phone", K.phone_f, K.phone_m),
        ("Used the internet", K.net_f, K.net_m)]

for i, (lab, f, m) in enumerate(rows):
    y = len(rows) - 1 - i
    ax.plot([f, m], [y, y], color=AXIS, lw=2, zorder=1, solid_capstyle="round")
    ax.scatter([f], [y], s=150, color=S1, zorder=3,
               edgecolors=SURFACE, linewidths=2)
    ax.scatter([m], [y], s=150, color=S2, zorder=4,
               edgecolors=SURFACE, linewidths=2)
    ax.text(f - 1.6, y, f"{f:.1f}%", ha="right", va="center",
            fontsize=11, color=INK, fontweight="bold")
    ax.text(m + 1.6, y, f"{m:.1f}%", ha="left", va="center",
            fontsize=11, color=INK, fontweight="bold")
    gap = m - f
    ax.annotate(f"{gap:+.1f} point gap", xy=((f + m) / 2, y - 0.20),
                ha="center", va="top", fontsize=9.5, color=INK2, style="italic")

ax.set_xlim(0, 62)
ax.set_ylim(-0.55, 1.5)
ax.set_yticks([0, 1])
ax.set_yticklabels([rows[1][0], rows[0][0]], fontsize=11, color=INK)
ax.tick_params(axis="y", length=0, pad=8)
ax.set_xticks(range(0, 61, 10))
ax.set_xticklabels([f"{v}%" for v in range(0, 61, 10)], fontsize=9)
ax.xaxis.grid(True, color=GRID, lw=0.8)
ax.set_axisbelow(True)
strip(ax, keep=())
title(ax, "Kenyan women own phones. They use the internet far less.",
      "Share of the population aged 3+, by sex, 2019 census")
ax.legend(handles=[Line2D([], [], marker="o", ls="", ms=9, color=S1, label="Women"),
                   Line2D([], [], marker="o", ls="", ms=9, color=S2, label="Men")],
          loc="lower right", frameon=False, fontsize=10, ncol=2,
          bbox_to_anchor=(1.0, 0.0))
fig.text(0.005, -0.04, SRC, fontsize=8, color=MUTED, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.90))
fig.savefig(OUT / "1_gender_gap.png", dpi=200, bbox_inches="tight")
plt.close(fig)
print("wrote 1_gender_gap.png")

# =========================================================================
# 2. The counties where women out-own men on phones - and still trail online
# =========================================================================
w = c[c["phone_gap"] < 0].sort_values("net_gap", ascending=True).reset_index(drop=True)
fig, ax = plt.subplots(figsize=(8.4, 0.30 * len(w) + 2.3))
y = range(len(w))

ax.axvline(0, color=INK, lw=1.1, zorder=2)
for i, r in w.iterrows():
    ax.plot([r.phone_gap, r.net_gap], [i, i], color=AXIS, lw=1.8,
            zorder=1, solid_capstyle="round")
    ax.scatter([r.phone_gap], [i], s=68, color=S1, zorder=3,
               edgecolors=SURFACE, linewidths=1.6)
    ax.scatter([r.net_gap], [i], s=68, color=S2, zorder=3,
               edgecolors=SURFACE, linewidths=1.6)

ax.set_yticks(list(y))
ax.set_yticklabels([nice(n) for n in w["area"]], fontsize=9.5, color=INK)
ax.set_ylim(-0.8, len(w) - 0.2)
lim = max(abs(w.phone_gap.min()), w.net_gap.max()) + 1.6
ax.set_xlim(-lim, lim)
ax.set_xlabel("Percentage-point gap  (negative = women ahead,  positive = men ahead)",
              fontsize=9.5, color=INK2, labelpad=8)
ax.xaxis.grid(True, color=GRID, lw=0.8)
ax.set_axisbelow(True)
strip(ax, keep=())
ax.tick_params(axis="y", length=0)
title(ax, "Where women own more phones than men — and still use the internet less",
      f"All {len(w)} counties in which female phone ownership exceeds male ownership")
ax.legend(handles=[Line2D([], [], marker="o", ls="", ms=8, color=S1,
                          label="Phone-ownership gap"),
                   Line2D([], [], marker="o", ls="", ms=8, color=S2,
                          label="Internet-use gap")],
          loc="lower right", frameon=False, fontsize=9.5)
fig.text(0.005, -0.015, SRC, fontsize=8, color=MUTED, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.955))
fig.savefig(OUT / "2_counties_reversed.png", dpi=200, bbox_inches="tight")
plt.close(fig)
print(f"wrote 2_counties_reversed.png  ({len(w)} counties)")

# =========================================================================
# 3. Geography: internet use by county
# =========================================================================
d = c.sort_values("net_pct", ascending=True).reset_index(drop=True)
fig, ax = plt.subplots(figsize=(8.4, 10.2))
lo, hi = d.net_pct.min(), d.net_pct.max()
cmap = mpl.colors.LinearSegmentedColormap.from_list("seq", [SEQ_LO, SEQ_HI])
colors = [cmap((v - lo) / (hi - lo)) for v in d.net_pct]

ax.barh(range(len(d)), d.net_pct, color=colors, height=0.72, zorder=2)
ax.set_yticks(range(len(d)))
ax.set_yticklabels([nice(n) for n in d["area"]], fontsize=9)
ax.set_ylim(-0.9, len(d) + 0.9)
ax.set_xlim(0, 58)

natrate = nat.loc["Kenya", "net_pct"]
ax.axvline(natrate, color=INK, lw=1.2, ls=(0, (4, 3)), zorder=3,
           ymax=(len(d) + 0.45 + 0.9) / (len(d) + 1.8))
ax.text(natrate, len(d) + 0.62, f"Kenya  {natrate:.1f}%", fontsize=9.5,
        color=INK, fontweight="bold", va="center", ha="center")

# Surface halo keeps value labels legible where the national line crosses them.
halo = [pe.withStroke(linewidth=2.6, foreground=SURFACE)]
for i, v in enumerate(d.net_pct):
    ax.text(v + 0.7, i, f"{v:.1f}", va="center", fontsize=8.2, color=INK2,
            zorder=5, path_effects=halo)

ax.set_xticks(range(0, 51, 10))
ax.set_xticklabels([f"{v}%" for v in range(0, 51, 10)], fontsize=9)
ax.xaxis.grid(True, color=GRID, lw=0.8)
ax.set_axisbelow(True)
strip(ax, keep=())
ax.tick_params(axis="y", length=0)
title(ax, "Internet use ranges more than sevenfold across Kenya's counties",
      "Share of the population aged 3+ who used the internet, 2019 census",
      gap=0.014)
fig.text(0.005, -0.008, SRC, fontsize=8, color=MUTED, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.972))
fig.savefig(OUT / "3_county_spread.png", dpi=200, bbox_inches="tight")
plt.close(fig)
print("wrote 3_county_spread.png")
