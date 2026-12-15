"""Read the PRJEB88143 16S results written by analysis/PRJEB88143/stats_16S.py.

The app shows these on the Microbes page. Every number comes from the files in
results/16S/; nothing is typed in by hand, so re-running the analysis updates the page.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

RESULTS = Path(__file__).resolve().parents[1] / "analysis" / "PRJEB88143" / "results" / "16S"
FINDINGS_URL = "https://github.com/dharma16-hub/SoilSense/blob/main/analysis/PRJEB88143/FINDINGS.md"


@dataclass
class Results:
    depth: int
    n_soils: int
    mulch_r2: float
    mulch_p: float
    ghan_r2: float
    ghan_p: float
    system_f: float
    system_p: float
    natural_input_share: float
    conventional_input_share: float
    figure: Path | None


def load(folder: Path = RESULTS) -> Results | None:
    """Return the headline results, or None if the analysis has not been run."""
    summary = folder / "summary.md"
    perm = folder / "permanova_within_natural.tsv"
    if not (summary.exists() and perm.exists()):
        return None
    text = summary.read_text(encoding="utf-8")
    depth = re.search(r"Rarefied to (\d+) reads", text)
    soils = re.search(r"; (\d+) soils kept", text)
    system = re.search(r"pseudo-F = ([\d.]+), p = ([\d.]+)", text)
    if not (depth and soils and system):
        return None
    terms = pd.read_csv(perm, sep="\t").set_index("term")
    share = {"natural": float("nan"), "conventional": float("nan")}
    overlap = folder / "input_overlap.tsv"
    if overlap.exists():
        ov = pd.read_csv(overlap, sep="\t", index_col=0)
        share.update(ov.groupby("group").share_of_reads.mean().to_dict())
    fig = folder / "figure1_mobile.png"   # panels stacked: readable on a phone
    if not fig.exists():
        fig = folder / "figure1.png"
    return Results(
        depth=int(depth.group(1)), n_soils=int(soils.group(1)),
        mulch_r2=float(terms.loc["mulch_t_ha", "R2"]), mulch_p=float(terms.loc["mulch_t_ha", "p_value"]),
        ghan_r2=float(terms.loc["ghanjeevamrit_t_ha", "R2"]),
        ghan_p=float(terms.loc["ghanjeevamrit_t_ha", "p_value"]),
        system_f=float(system.group(1)), system_p=float(system.group(2)),
        natural_input_share=float(share["natural"]), conventional_input_share=float(share["conventional"]),
        figure=fig if fig.exists() else None,
    )
