"""Figure 1 for the PRJEB88143 16S re-analysis.

Two panels, built for the design rather than for the nine treatment labels:

A  PCoA of Bray-Curtis distances among the field soils. Colour = wheat straw
   mulch (0, 5.0, 7.5 t/ha, light to dark, because it is an ordered dose);
   marker = Ghanjeevamrit dose; conventional soils as open grey circles. The
   PERMANOVA terms (R2, p) are printed in the panel so the picture and the
   test are read together.
B  Shannon diversity by mulch level, the three Ghanjeevamrit doses side by side
   within each, every soil shown as a dot with the cell mean as a bar; the
   conventional soils as a separate group on the left.

Inputs are the outputs of stats_16S.run (rarefied table, metadata, factorial
PERMANOVA table). Written before the real data exist and tested on synthetic
data, so the figure cannot be shaped to fit the result.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from soilsense import diversity as dv  # noqa: E402
from soilsense.charts import GRID, INK, INK2, MUTED, SURFACE  # noqa: E402

MULCH = {"0": "#86c596", "5.0": "#4fa86a", "7.5": "#1b5e31"}       # ordered dose, light -> dark
DOSE_MARKER = {"2.5": "o", "3.5": "s", "4.0": "^"}
CONVENTIONAL = "#8a8a85"


def _style(ax):
    ax.set_facecolor(SURFACE)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#c3c2b7")
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.grid(True, color=GRID, lw=0.7)
    ax.set_axisbelow(True)


def _term_text(factorial: pd.DataFrame | None) -> str:
    if factorial is None:
        return ""
    t = factorial.set_index("term")
    names = {"mulch_t_ha": "Mulch", "ghanjeevamrit_t_ha": "Ghanjeevamrit",
             "mulch_t_ha:ghanjeevamrit_t_ha": "Interaction"}
    rows = [f"{names.get(k, k)}: R² {t.loc[k, 'R2']:.2f}, p {t.loc[k, 'p_value']:.3f}"
            for k in names if k in t.index]
    return "PERMANOVA within natural farming\n" + "\n".join(rows)


def make_figure(rare: pd.DataFrame, md: pd.DataFrame, factorial: pd.DataFrame | None = None,
                alpha: pd.DataFrame | None = None):
    """rare: rarefied soils x ASVs (natural + conventional); md: metadata with
    group, mulch_t_ha, ghanjeevamrit_t_ha. Returns the matplotlib figure."""
    md = md.loc[rare.index]
    coords, explained = dv.pcoa(dv.bray_curtis(rare), n_axes=2)
    if alpha is None:
        alpha = dv.alpha_diversity(rare)
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(10, 4.2), facecolor=SURFACE,
                                     gridspec_kw=dict(width_ratios=[1.1, 1]))

    # ---- A: PCoA
    conv = md.group == "conventional"
    ax_a.scatter(coords.loc[conv].iloc[:, 0], coords.loc[conv].iloc[:, 1], s=46, facecolor="none",
                 edgecolor=CONVENTIONAL, lw=1.6, label="Conventional", zorder=3)
    for m, colour in MULCH.items():
        for d, marker in DOSE_MARKER.items():
            sel = (md.group == "natural") & (md.mulch_t_ha == m) & (md.ghanjeevamrit_t_ha == d)
            if sel.any():
                ax_a.scatter(coords.loc[sel].iloc[:, 0], coords.loc[sel].iloc[:, 1], s=46, color=colour,
                             marker=marker, edgecolor=SURFACE, lw=0.8, zorder=3)
    ax_a.set_xlabel(f"PCoA 1 ({explained[0] * 100:.1f}%)", color=INK2, fontsize=9)
    ax_a.set_ylabel(f"PCoA 2 ({explained[1] * 100:.1f}%)", color=INK2, fontsize=9)
    ax_a.set_title("A  Community composition (Bray–Curtis)", loc="left", fontsize=10, color=INK)
    handles = [plt.Line2D([], [], ls="", marker="o", color=c, label=f"Mulch {m} t/ha") for m, c in MULCH.items()]
    handles += [plt.Line2D([], [], ls="", marker=mk, color=INK2, label=f"Ghanjeevamrit {d} t/ha")
                for d, mk in DOSE_MARKER.items()]
    handles += [plt.Line2D([], [], ls="", marker="o", markerfacecolor="none", color=CONVENTIONAL,
                           label="Conventional")]
    ax_a.legend(handles=handles, frameon=False, fontsize=7, labelcolor=INK2, loc="center left",
                bbox_to_anchor=(1.0, 0.5))
    text = _term_text(factorial)
    if text:
        ax_a.text(0.02, 0.02, text, transform=ax_a.transAxes, fontsize=6.5, color=INK2, va="bottom",
                  bbox=dict(facecolor=SURFACE, edgecolor=GRID, boxstyle="round,pad=0.3"))
    _style(ax_a)

    # ---- B: Shannon by mulch, doses side by side
    a = alpha.join(md[["group", "mulch_t_ha", "ghanjeevamrit_t_ha"]])
    offsets = dict(zip(DOSE_MARKER, (-0.22, 0.0, 0.22)))
    rng = np.random.default_rng(0)
    xticks, xlabels = [0], ["Conventional"]
    cv = a[a.group == "conventional"].shannon
    ax_b.scatter(rng.uniform(-0.08, 0.08, len(cv)), cv, s=26, facecolor="none", edgecolor=CONVENTIONAL, lw=1.4)
    if len(cv):
        ax_b.hlines(cv.mean(), -0.18, 0.18, color=INK, lw=2)
    for i, (m, colour) in enumerate(MULCH.items(), start=1):
        xticks.append(i)
        xlabels.append(f"Mulch {m}")
        for d, marker in DOSE_MARKER.items():
            v = a[(a.group == "natural") & (a.mulch_t_ha == m) & (a.ghanjeevamrit_t_ha == d)].shannon
            x = i + offsets[d]
            ax_b.scatter(x + rng.uniform(-0.04, 0.04, len(v)), v, s=26, color=colour, marker=marker,
                         edgecolor=SURFACE, lw=0.6, zorder=3)
            if len(v):
                ax_b.hlines(v.mean(), x - 0.08, x + 0.08, color=INK, lw=2, zorder=4)
    ax_b.set_xticks(xticks, xlabels)
    ax_b.set_ylabel("Shannon diversity", color=INK2, fontsize=9)
    ax_b.set_title("B  Diversity by treatment (bars = means)", loc="left", fontsize=10, color=INK)
    ax_b.set_xlabel("Within each mulch level (t/ha): Ghanjeevamrit 2.5 / 3.5 / 4.0 t/ha, left to right",
                    fontsize=7, color=MUTED, labelpad=6)
    _style(ax_b)
    fig.tight_layout()
    return fig


def save(fig, out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    paths = [out / "figure1.png", out / "figure1.svg"]
    fig.savefig(paths[0], dpi=200, facecolor=SURFACE)
    fig.savefig(paths[1], facecolor=SURFACE)
    plt.close(fig)
    return paths
