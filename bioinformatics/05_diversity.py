"""Step 5 — community statistics on an exported QIIME 2 feature table.

Reads   export/feature-table.tsv, export/taxonomy.tsv, a sample metadata TSV/CSV
Writes  data/processed/{alpha_diversity,pcoa,pcoa_explained,phylum_relative,
        differential_taxa,metadata}.csv + summary.txt  (consumed by the app, Module B)

Example:
  python bioinformatics/05_diversity.py \
      --table work/PRJEB88143_16S/export/feature-table.tsv \
      --taxonomy work/PRJEB88143_16S/export/taxonomy.tsv \
      --metadata work/PRJEB88143_16S/sample_metadata.tsv \
      --group farming_system --label "PRJEB88143 16S"

Paired relic-DNA design (each soil split into PMA-treated and untreated halves):
  python bioinformatics/05_diversity.py --table ... --taxonomy ... --metadata ... \
      --group treatment --pair soil_id --label "Carini 2020 PMA"
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from soilsense import diversity as dv  # noqa: E402


def read_feature_table(path: Path) -> pd.DataFrame:
    """biom-convert TSV: features as rows, samples as columns -> samples x features."""
    df = pd.read_csv(path, sep="\t", skiprows=1, index_col=0)
    df.index.name = "feature_id"
    return df.T.astype(int)


def read_taxonomy(path: Path) -> pd.Series:
    tx = pd.read_csv(path, sep="\t", index_col=0)
    return tx["Taxon"]


def read_metadata(path: Path) -> pd.DataFrame:
    sep = "\t" if path.suffix in (".tsv", ".txt") else ","
    md = pd.read_csv(path, sep=sep, index_col=0, comment=None)
    if md.index[0].startswith("#q2:"):       # QIIME 2 type row
        md = md.iloc[1:]
    return md


BENEFICIAL_GENERA = ["Bacillus", "Rhizobium", "Bradyrhizobium", "Pseudomonas", "Azotobacter",
                     "Azospirillum", "Paenibacillus", "Streptomyces"]


def run(table, taxonomy, metadata, group, depth=None, label="", out=ROOT / "data" / "processed",
        permutations=999, seed=42, pair=None, track=BENEFICIAL_GENERA) -> str:
    out.mkdir(parents=True, exist_ok=True)
    shared = table.index.intersection(metadata.index)
    dropped_md = sorted(set(table.index) - set(shared))
    table, metadata = table.loc[shared], metadata.loc[shared]
    groups = metadata[group].astype(str)

    depth = int(depth or table.sum(axis=1).min())
    rare = dv.rarefy(table, depth, seed=seed)
    lost = sorted(set(table.index) - set(rare.index))
    groups = groups.loc[rare.index]

    alpha = dv.alpha_diversity(rare)
    tests = {m: dv.compare_alpha(alpha, groups, m) for m in ("shannon", "observed_features", "chao1")}
    bc = dv.bray_curtis(rare)
    coords, expl = dv.pcoa(bc)
    pairs = metadata.loc[rare.index, pair].astype(str) if pair else None
    perm = dv.permanova(bc, groups, permutations=permutations, seed=seed, strata=pairs)
    phyla = dv.relative_abundance(dv.collapse(rare, taxonomy, "phylum"))
    genera = dv.collapse(rare, taxonomy, "genus")
    try:
        diff = dv.differential_taxa(genera, groups)
    except ValueError as e:
        diff = pd.DataFrame({"note": [str(e)]})

    alpha.to_csv(out / "alpha_diversity.csv")
    coords.to_csv(out / "pcoa.csv")
    pd.DataFrame({"axis": coords.columns, "explained": expl}).to_csv(out / "pcoa_explained.csv", index=False)
    phyla.to_csv(out / "phylum_relative.csv")
    diff.to_csv(out / "differential_taxa.csv", index=False)
    pd.DataFrame({"group": groups}).to_csv(out / "metadata.csv")

    lines = [f"Dataset: {label}", f"Samples analysed: {len(rare)} (rarefied to {depth} reads, seed {seed})",
             f"Groups: {groups.value_counts().to_dict()}"]
    if lost:
        lines.append(f"Dropped below depth: {lost}")
    if dropped_md:
        lines.append(f"Dropped (no metadata): {dropped_md}")
    for m, r in tests.items():
        lines.append(f"Alpha {m}: {r['test']} stat={r['statistic']:.3g} p={r['p_value']:.3g}")
    lines.append(f"PERMANOVA (Bray–Curtis): pseudo-F={perm['pseudo_F']:.3g} p={perm['p_value']:.3g} "
                 f"({perm['permutations']} permutations)")
    if pair:
        lines.append(f"Paired design: pairs defined by '{pair}'; PERMANOVA permutations restricted within pairs.")
        pa = {m: dv.paired_alpha(alpha, groups, pairs, m) for m in ("shannon", "observed_features")}
        pd.DataFrame(pa).T.to_csv(out / "paired_alpha.csv")
        for m, r in pa.items():
            if r.get("test"):
                lines.append(f"Paired {m}: n={r['n_pairs']} median diff ({r['direction']})={r['median_diff']:.3g} "
                             f"mean change={r['mean_pct_change']:.1f}% Wilcoxon p={r['p_value']:.3g}")
        wpd = dv.within_pair_distance(bc, groups, pairs)
        wpd.to_csv(out / "within_pair_distance.csv", index=False)
        lines.append(f"Within-pair Bray–Curtis distance: median {wpd.distance.median():.3f} "
                     f"(range {wpd.distance.min():.3f}–{wpd.distance.max():.3f})")
        pdt = dv.paired_differential_taxa(genera, groups, pairs)
        pdt.to_csv(out / "paired_differential_taxa.csv", index=False)
        lines.append(f"Genera with q<0.05 (paired CLR test): {int((pdt.q_value < 0.05).sum()) if len(pdt) else 0}")
        tt = dv.track_taxa(genera, groups, pairs, list(track))
        tt.to_csv(out / "tracked_taxa.csv", index=False)
    lines.append("Interpretation limits: one study only; amplicon data — functions are inferred, not measured.")
    summary = "\n".join(lines)
    (out / "summary.txt").write_text(summary + "\n")
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--table", required=True, type=Path)
    ap.add_argument("--taxonomy", required=True, type=Path)
    ap.add_argument("--metadata", required=True, type=Path)
    ap.add_argument("--group", required=True)
    ap.add_argument("--depth", type=int)
    ap.add_argument("--label", default="")
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "processed")
    ap.add_argument("--permutations", type=int, default=999)
    ap.add_argument("--pair", help="metadata column linking paired samples, e.g. the soil sample ID "
                                   "shared by PMA-treated and untreated halves")
    ap.add_argument("--track", default=",".join(BENEFICIAL_GENERA),
                    help="comma-separated genera to report (default: common beneficial genera)")
    a = ap.parse_args(argv)
    print(run(read_feature_table(a.table), read_taxonomy(a.taxonomy), read_metadata(a.metadata),
              a.group, a.depth, a.label, a.out, a.permutations, pair=a.pair,
              track=[x.strip() for x in a.track.split(",") if x.strip()]))


if __name__ == "__main__":
    main()
