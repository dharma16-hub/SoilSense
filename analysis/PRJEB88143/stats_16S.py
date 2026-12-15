"""Community statistics for the PRJEB88143 16S re-analysis (step 6).

Input: the DADA2 sequence table exported from Galaxy (chimeras removed), as TSV.
Either orientation is accepted: ASVs as rows and samples as columns (Galaxy's
dada2 makeSequenceTable output), or the reverse. Sample names may be run
accessions (ERR...) or the sample_id values in sample_metadata.tsv.

What it tests, and why each comparison is the right one for this design:

1. Within natural farming (36 soils, T1-T9): mulch x Ghanjeevamrit dose, a
   balanced 3 x 3 factorial with 4 replicates. Multi-factor PERMANOVA with
   interaction, plus betadisper per factor. This is the cleanest comparison.
2. Natural farming vs conventional (36 vs 6 soils). Reported, but confounded:
   the systems differ in fertiliser, every brew and mulch at once.
3. Input-borne share (question 2): how much of each soil's community is also
   found in the sequenced Beejamrit, Jeevamrit and Ghanjeevamrit, with the
   conventional soils as baseline.

NFS1 soils are listed but left out of the tests until their meaning is known.

Usage:
  python analysis/PRJEB88143/stats_16S.py --table seqtab_nochim.tsv \
      [--depth 20000] [--seed 42] [--permutations 999] [--out analysis/PRJEB88143/results/16S]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
sys.path.insert(0, str(HERE))
from soilsense import diversity as dv  # noqa: E402

METADATA = HERE / "sample_metadata.tsv"


def load_metadata(path: Path = METADATA) -> pd.DataFrame:
    md = pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False).set_index("sample_id")
    md["group"] = "other"
    md.loc[md.sample_type == "field_soil", "group"] = "natural"
    md.loc[md.system == "conventional", "group"] = "conventional"
    md.loc[md.sample_type == "nf_input", "group"] = "input"
    md.loc[md.source_group == "NFS1", "group"] = "nfs1_unclear"
    return md


def load_table(path: Path, md: pd.DataFrame) -> pd.DataFrame:
    """Return samples x ASVs counts indexed by sample_id."""
    raw = pd.read_csv(path, sep="\t", index_col=0)
    run_to_id = dict(zip(md.run_16S, md.index))
    known = set(run_to_id) | set(md.index)

    def clean(name: str) -> str:
        name = str(name).strip()
        for suffix in (".fastq.gz", ".fastq", "_1", "_R1"):
            if name.endswith(suffix):
                name = name[: -len(suffix)]
        return run_to_id.get(name, name)

    cols_known = sum(clean(c) in md.index for c in raw.columns)
    rows_known = sum(clean(r) in md.index for r in raw.index)
    table = raw.T if cols_known >= rows_known else raw
    table.index = [clean(i) for i in table.index]
    unknown = [i for i in table.index if i not in md.index]
    if unknown:
        raise ValueError(f"sample names not in sample_metadata.tsv: {unknown[:5]} "
                         f"(expected run accessions or sample_ids, e.g. {sorted(known)[:2]})")
    return table.astype(int)


def run(table: pd.DataFrame, md: pd.DataFrame, depth: int | None, seed: int,
        permutations: int, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    groups = md.loc[table.index, "group"]
    soils = table[groups.isin(["natural", "conventional"])]
    depths = soils.sum(axis=1)
    depth = int(depth or depths.min())
    rare = dv.rarefy(soils, depth, seed)
    dropped = sorted(set(soils.index) - set(rare.index))

    alpha = dv.alpha_diversity(rare).join(md[["group", "treatment", "mulch_t_ha", "ghanjeevamrit_t_ha"]])
    alpha.to_csv(out / "alpha_diversity.tsv", sep="\t")

    tests = []
    for metric in ("observed_features", "shannon", "pielou"):
        r = dv.compare_alpha(alpha, alpha.group, metric)
        tests.append(dict(comparison="natural vs conventional", metric=metric, test=r.get("test"),
                          statistic=r.get("statistic"), p_value=r.get("p_value")))
        nat = alpha[alpha.group == "natural"]
        for factor in ("mulch_t_ha", "ghanjeevamrit_t_ha"):
            r = dv.compare_alpha(nat, nat[factor], metric)
            tests.append(dict(comparison=f"within natural: {factor}", metric=metric, test=r.get("test"),
                              statistic=r.get("statistic"), p_value=r.get("p_value")))
    pd.DataFrame(tests).to_csv(out / "alpha_tests.tsv", sep="\t", index=False)

    bc = dv.bray_curtis(rare)
    nat_ids = [i for i in rare.index if md.loc[i, "group"] == "natural"]
    factorial = dv.permanova_terms(bc.loc[nat_ids, nat_ids], md.loc[nat_ids],
                                   ["mulch_t_ha", "ghanjeevamrit_t_ha"], permutations=permutations, seed=seed)
    factorial.to_csv(out / "permanova_within_natural.tsv", sep="\t", index=False)
    system = dv.permanova(bc, md.loc[rare.index, "group"], permutations, seed)
    disp = {f: dv.betadisper(bc.loc[nat_ids, nat_ids], md.loc[nat_ids, f], permutations, seed)
            for f in ("mulch_t_ha", "ghanjeevamrit_t_ha")}
    disp["system"] = dv.betadisper(bc, md.loc[rare.index, "group"], permutations, seed)
    pd.DataFrame([dict(factor=k, F=v["F"], p_value=v["p_value"]) for k, v in disp.items()]).to_csv(
        out / "betadisper.tsv", sep="\t", index=False)

    overlap = None
    if (groups == "input").any():
        keep = groups.isin(["input", "natural", "conventional"])
        overlap = dv.input_overlap(table[keep], groups[keep])
        overlap.to_csv(out / "input_overlap.tsv", sep="\t")

    fr = factorial.set_index("term")
    lines = [
        "# PRJEB88143 16S: community statistics",
        "",
        f"Rarefied to {depth} reads per sample (seed {seed}); {len(rare)} soils kept, "
        f"{len(dropped)} dropped for low depth{': ' + ', '.join(dropped) if dropped else ''}. "
        f"Bray-Curtis distances; {permutations} permutations.",
        "",
        "## Within natural farming (mulch x Ghanjeevamrit, sequential terms)",
        "",
        "| Term | df | R2 | F | p |",
        "|---|---|---|---|---|",
        *[f"| {t} | {int(fr.loc[t, 'df'])} | {fr.loc[t, 'R2']:.3f} | {fr.loc[t, 'F']:.2f} | {fr.loc[t, 'p_value']:.3f} |"
          for t in fr.index if t not in ("Residual", "Total")],
        "",
        f"Dispersion (betadisper): mulch p = {disp['mulch_t_ha']['p_value']:.3f}, "
        f"Ghanjeevamrit p = {disp['ghanjeevamrit_t_ha']['p_value']:.3f}.",
        "",
        "## Natural vs conventional (confounded: fertiliser, brews and mulch differ together)",
        "",
        f"PERMANOVA pseudo-F = {system['pseudo_F']:.2f}, p = {system['p_value']:.3f}; "
        f"betadisper p = {disp['system']['p_value']:.3f}.",
    ]
    if overlap is not None:
        share = overlap.groupby("group").share_of_reads.agg(["mean", "min", "max"])
        lines += ["", "## Share of soil reads in input-borne ASVs (question 2)", "",
                  "| Group | mean | min | max |", "|---|---|---|---|",
                  *[f"| {g} | {r['mean']:.3f} | {r['min']:.3f} | {r['max']:.3f} |" for g, r in share.iterrows()],
                  "", "Sharing is not origin, and amplicons count relic DNA: read against the conventional baseline."]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    import figure1  # same folder; imported here so the statistics run without matplotlib issues
    a = alpha.drop(columns=["group", "treatment", "mulch_t_ha", "ghanjeevamrit_t_ha"])
    figure1.save(figure1.make_figure(rare, md, factorial, a), out)
    figure1.save_mobile(figure1.make_figure(rare, md, factorial, a, stacked=True), out)
    return dict(depth=depth, kept=len(rare), dropped=dropped, factorial=factorial, system=system,
                dispersion=disp, overlap=overlap)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--table", required=True, type=Path)
    ap.add_argument("--metadata", type=Path, default=METADATA)
    ap.add_argument("--depth", type=int, default=None, help="rarefaction depth (default: shallowest soil)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--permutations", type=int, default=999)
    ap.add_argument("--out", type=Path, default=HERE / "results" / "16S")
    a = ap.parse_args(argv)
    md = load_metadata(a.metadata)
    res = run(load_table(a.table, md), md, a.depth, a.seed, a.permutations, a.out)
    print(f"rarefied to {res['depth']}; kept {res['kept']} soils; results in {a.out}")


if __name__ == "__main__":
    main()
