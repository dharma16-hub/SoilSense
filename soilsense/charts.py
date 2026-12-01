"""Matplotlib figures for soil status (Module A) and community analysis (Module B).

Colors follow the project palette: status colours (good / warning / critical) for
soil classes, always paired with a text label; categorical slots for study groups.
Chart text is English/short codes because Matplotlib cannot shape Kannada script;
Kannada labels are shown alongside in the HTML table (DECISIONS.md D-15).
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
STATUS = {0: "#0ca30c", 1: "#fab219", 2: "#d03b3b"}
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]

DISPLAY_RANGE = {
    "ph": (4, 10), "ec": (0, 6), "oc": (0, 1.5), "n": (0, 800), "p": (0, 60), "k": (0, 500),
    "s": (0, 30), "zn": (0, 2), "fe": (0, 15), "mn": (0, 8), "cu": (0, 1), "b": (0, 1.5),
}
SHORT = {"ph": "pH", "ec": "EC", "oc": "Organic C", "n": "N", "p": "P", "k": "K", "s": "S",
         "zn": "Zn", "fe": "Fe", "mn": "Mn", "cu": "Cu", "b": "B"}


def _style(ax):
    ax.set_facecolor(SURFACE)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#c3c2b7")
    ax.tick_params(colors=MUTED, labelsize=8)


def soil_status_chart(classified: dict, ranges: pd.DataFrame, severity: dict):
    """One row per measured parameter: class bands with the farmer's value marked."""
    params = [p for p in DISPLAY_RANGE if p in classified]
    fig, axes = plt.subplots(len(params), 1, figsize=(7, 0.62 * len(params) + 0.4),
                             facecolor=SURFACE, squeeze=False)
    for ax, p in zip(axes[:, 0], params):
        lo, hi = DISPLAY_RANGE[p]
        rr = ranges[ranges.parameter == p].copy()
        res = classified[p]
        for _, r in rr.iterrows():
            a, b = max(float(r["min"]), lo), min(float(r["max"]), hi)
            if b <= a:
                continue
            ax.barh(0, b - a, left=a, height=0.5, color=STATUS[severity.get(r["class"], 0)],
                    alpha=0.28, edgecolor=SURFACE, linewidth=2)
            if (b - a) / (hi - lo) > 0.12 and r["class"] != res.cls:   # own band labelled at marker
                ax.text((a + b) / 2, 0, r["label_en"].split(" (")[0], ha="center", va="center",
                        fontsize=7, color=INK2)
        v = min(max(res.value, lo), hi)
        ax.plot([v], [0], marker="o", ms=9, color=STATUS[res.severity], mec=SURFACE, mew=2, zorder=3)
        ax.text(v, 0.42, f"{res.value:g} · {res.label_en.split(' (')[0]}", ha="center", va="bottom",
                fontsize=8, color=INK, fontweight="bold", clip_on=False)
        ax.set_xlim(lo, hi)
        ax.set_ylim(-0.4, 0.8)
        ax.set_yticks([])
        unit = f" ({res.unit})" if res.unit and res.unit != "pH units" else ""
        ax.set_ylabel(SHORT[p] + unit, rotation=0, ha="right", va="center", fontsize=8, color=INK2)
        _style(ax)
    fig.tight_layout(h_pad=0.4)
    return fig


def alpha_boxplot(alpha: pd.DataFrame, groups: pd.Series, metric: str = "shannon", title: str = ""):
    g = groups.loc[alpha.index]
    levels = sorted(g.unique())
    fig, ax = plt.subplots(figsize=(4.5, 3.4), facecolor=SURFACE)
    data = [alpha.loc[g == lvl, metric].dropna() for lvl in levels]
    bp = ax.boxplot(data, widths=0.5, patch_artist=True, medianprops=dict(color=INK, lw=2))
    for i, (patch, d) in enumerate(zip(bp["boxes"], data)):
        patch.set_facecolor(SERIES[i % len(SERIES)] + "55")
        patch.set_edgecolor(SERIES[i % len(SERIES)])
        jitter = np.random.default_rng(i).uniform(-0.08, 0.08, len(d))
        ax.scatter(np.full(len(d), i + 1) + jitter, d, s=22, color=SERIES[i % len(SERIES)],
                   edgecolor=SURFACE, lw=1, zorder=3)
    ax.set_xticks(range(1, len(levels) + 1), levels)
    ax.set_ylabel(metric.replace("_", " ").title(), color=INK2, fontsize=9)
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    if title:
        ax.set_title(title, fontsize=10, color=INK, loc="left")
    _style(ax)
    ax.spines["left"].set_visible(False)
    fig.tight_layout()
    return fig


def pcoa_scatter(coords: pd.DataFrame, explained, groups: pd.Series, title: str = ""):
    g = groups.loc[coords.index]
    fig, ax = plt.subplots(figsize=(4.8, 3.8), facecolor=SURFACE)
    for i, lvl in enumerate(sorted(g.unique())):
        pts = coords[g == lvl]
        ax.scatter(pts.iloc[:, 0], pts.iloc[:, 1], s=60, color=SERIES[i % len(SERIES)],
                   edgecolor=SURFACE, lw=2, label=lvl)
    ax.set_xlabel(f"PC1 ({explained[0] * 100:.1f}%)", color=INK2, fontsize=9)
    if coords.shape[1] > 1:
        ax.set_ylabel(f"PC2 ({explained[1] * 100:.1f}%)", color=INK2, fontsize=9)
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, labelcolor=INK2)
    if title:
        ax.set_title(title, fontsize=10, color=INK, loc="left")
    _style(ax)
    fig.tight_layout()
    return fig


def taxa_bar(rel: pd.DataFrame, groups: pd.Series, top: int = 8, title: str = ""):
    """Mean relative abundance per group, top taxa + Other (horizontal grouped bars)."""
    g = groups.loc[rel.index]
    means = rel.groupby(g).mean()
    order = means.mean().sort_values(ascending=False).index[:top]
    means = means[order]
    levels = list(means.index)
    fig, ax = plt.subplots(figsize=(6, 0.45 * len(order) + 1), facecolor=SURFACE)
    h = 0.8 / len(levels)
    y = np.arange(len(order))
    for i, lvl in enumerate(levels):
        ax.barh(y + i * h, means.loc[lvl] * 100, height=h - 0.04, color=SERIES[i % len(SERIES)], label=lvl)
    ax.set_yticks(y + h * (len(levels) - 1) / 2, order, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Mean relative abundance (%)", color=INK2, fontsize=9)
    ax.xaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, labelcolor=INK2)
    if title:
        ax.set_title(title, fontsize=10, color=INK, loc="left")
    _style(ax)
    fig.tight_layout()
    return fig


def to_png(fig, dpi: int = 160) -> bytes:
    import io
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()
