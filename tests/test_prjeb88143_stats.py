"""End-to-end check of analysis/PRJEB88143/stats_16S.py on a synthetic table
shaped like the real one: 54 samples named by run accession, ASVs as rows."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("stats_16S", ROOT / "analysis/PRJEB88143/stats_16S.py")
stats_16S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(stats_16S)


def _synthetic_seqtab(md: pd.DataFrame, seed: int = 3) -> pd.DataFrame:
    """Mulch shifts ASVs 0-9; inputs carry ASVs 40-49 into natural-farming soils."""
    rng = np.random.default_rng(seed)
    cols = {}
    for sid, row in md.iterrows():
        lam = np.r_[np.full(40, 25.0), np.full(10, 0.02)]
        if row.group == "natural":
            lam[:10] *= {"0": 1, "5.0": 3, "7.5": 6}[row.mulch_t_ha]
            lam[40:] += 15
        if row.group == "input":
            lam = np.r_[np.full(40, 0.5), np.full(10, 120.0)]
        cols[row.run_16S] = rng.poisson(lam)
    return pd.DataFrame(cols, index=[f"ASV{i}" for i in range(50)])


def test_stats_16S_runs_end_to_end(tmp_path):
    md = stats_16S.load_metadata()
    assert md.group.value_counts().to_dict() == {"natural": 36, "input": 9, "conventional": 6, "nfs1_unclear": 3}
    path = tmp_path / "seqtab.tsv"
    _synthetic_seqtab(md).to_csv(path, sep="\t")
    table = stats_16S.load_table(path, md)
    assert table.shape == (54, 50) and set(table.index) == set(md.index)

    res = stats_16S.run(table, md, depth=None, seed=1, permutations=99, out=tmp_path / "out")
    fr = res["factorial"].set_index("term")
    assert fr.loc["mulch_t_ha", "p_value"] < 0.05
    assert fr.loc["ghanjeevamrit_t_ha", "p_value"] > 0.05
    share = res["overlap"].groupby("group").share_of_reads.mean()
    assert share["natural"] > share["conventional"]
    for f in ("alpha_diversity.tsv", "alpha_tests.tsv", "permanova_within_natural.tsv",
              "betadisper.tsv", "input_overlap.tsv", "summary.md", "figure1.png", "figure1.svg",
              "figure1_mobile.png"):
        assert (tmp_path / "out" / f).exists(), f
    assert "confounded" in (tmp_path / "out" / "summary.md").read_text()


def test_unknown_sample_names_are_refused(tmp_path):
    md = stats_16S.load_metadata()
    pd.DataFrame({"NOT_A_SAMPLE": [1, 2]}, index=["ASV1", "ASV2"]).to_csv(tmp_path / "t.tsv", sep="\t")
    try:
        stats_16S.load_table(tmp_path / "t.tsv", md)
    except ValueError as e:
        assert "not in sample_metadata" in str(e)
    else:
        raise AssertionError("unknown sample names were accepted")


def test_figure1_draws_every_soil(tmp_path):
    import figure1
    md = stats_16S.load_metadata()
    path = tmp_path / "seqtab.tsv"
    _synthetic_seqtab(md).to_csv(path, sep="\t")
    table = stats_16S.load_table(path, md)
    soils = table[md.loc[table.index, "group"].isin(["natural", "conventional"])]
    fig = figure1.make_figure(soils, md)
    ax_a, ax_b = fig.axes
    pts_a = sum(len(c.get_offsets()) for c in ax_a.collections)
    pts_b = sum(len(c.get_offsets()) for c in ax_b.collections if hasattr(c, "get_offsets") and c.get_offsets().ndim == 2)
    assert pts_a == 42                           # 36 natural farming + 6 conventional
    assert pts_b >= 42
    assert "Bray" in ax_a.get_title(loc="left") and ax_b.get_ylabel() == "Shannon diversity"
    paths = figure1.save(fig, tmp_path / "fig")
    assert all(p.exists() and p.stat().st_size > 1000 for p in paths)
