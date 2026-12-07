import math

import numpy as np
import pandas as pd
import pytest

from soilsense import db, diversity as dv, engine, report, soil, welllabs


@pytest.fixture(scope="module")
def con(tmp_path_factory):
    return db.build(tmp_path_factory.mktemp("db") / "t.db")


@pytest.fixture(scope="module")
def kb(con):
    return engine.KnowledgeBase(con)


# ------------------------------------------------------------------ knowledgebase integrity

def test_every_rule_practice_exists(kb):
    assert set(kb.rules.practice_id) <= set(kb.practices.index)


def test_every_result_has_a_study(kb):
    assert set(kb.results.study_id) <= set(kb.studies.index)


def test_every_reference_range_has_a_source(kb):
    assert set(kb.ranges.source_id) <= set(kb.studies.index)


def test_ranges_are_contiguous(kb):
    for p, g in kb.ranges.groupby("parameter"):
        g = g.astype({"min": float, "max": float}).sort_values("min")
        assert g["min"].iloc[0] == 0, p
        assert (g["max"].iloc[:-1].to_numpy() == g["min"].iloc[1:].to_numpy()).all(), p


def test_no_dose_numbers_in_guidance(kb):
    """Guidance must never contain invented doses (e.g. '5 t/ha', '2 kg')."""
    import re
    pat = re.compile(r"\d+(\.\d+)?\s*(t|kg|g|l|ml|tonnes?|quintals?)\s*(/|per)?\s*(ha|acre)?\b", re.I)
    for pid, p in kb.practices.iterrows():
        assert not pat.search(p.guidance_en or ""), pid


# ------------------------------------------------------------------ soil classification

def test_classify_boundaries(kb):
    c = soil.classify({"oc": 0.5, "n": 279.9, "ph": 6.5, "zn": 0.6}, kb.ranges)
    assert c["oc"].cls == "medium"          # [min, max): 0.5 is medium
    assert c["n"].cls == "low"
    assert c["ph"].cls == "neutral"
    assert c["zn"].cls == "sufficient"


def test_conditions_from_example(kb):
    c = soil.classify(dict(ph=6.2, oc=0.45, n=230, p=18, k=150, zn=0.5, b=0.4), kb.ranges)
    assert soil.conditions(c) == ["PH_ACIDIC", "OC_LOW", "N_LOW", "ZN_DEF", "B_DEF"]


def test_strongly_alkaline_maps_to_two_conditions(kb):
    c = soil.classify({"ph": 8.9}, kb.ranges)
    assert set(soil.conditions(c)) == {"PH_STRONG_ALKALINE", "PH_ALKALINE"}


def test_implausible_values_rejected(kb):
    with pytest.raises(soil.ValidationError):
        soil.classify({"oc": 45}, kb.ranges)       # % typed as g/kg x10, etc.


def test_blank_values_ignored(kb):
    assert soil.classify({"ph": None, "oc": ""}, kb.ranges) == {}


# ------------------------------------------------------------------ engine

def test_legume_gets_rhizobium_not_azotobacter(kb):
    r = engine.recommend(kb, ["N_LOW"], "groundnut")
    ids = [x.practice_id for x in r.recommendations]
    assert "RHIZOBIUM" in ids and "BIOFERT_N" not in ids


def test_non_legume_gets_azotobacter_not_rhizobium(kb):
    ids = [x.practice_id for x in engine.recommend(kb, ["N_LOW"], "ragi").recommendations]
    assert "BIOFERT_N" in ids and "RHIZOBIUM" not in ids


def test_every_recommendation_is_traceable(kb):
    all_conds = list(soil.CONDITION_LABELS)
    r = engine.recommend(kb, all_conds, "turmeric")
    for rec in r.recommendations:
        assert rec.conditions and rec.rationales_en and rec.applicability
        assert rec.limitations, rec.practice_id
        for e in rec.evidence:
            assert e["study_id"] in kb.studies.index


def test_indirect_evidence_is_never_graded_strong(kb):
    r = engine.recommend(kb, ["ZN_DEF"], "ragi")
    zsb = next(x for x in r.recommendations if x.practice_id == "ZSB")
    assert zsb.best_grade == "I"


def test_ranking_primary_before_supporting(kb):
    r = engine.recommend(kb, ["OC_LOW"], "turmeric")
    pri = [x.priority for x in r.recommendations]
    assert pri == sorted(pri)


def test_high_p_gives_note_not_practice(kb):
    r = engine.recommend(kb, ["P_HIGH"], "paddy")
    assert not r.recommendations and r.notes and not r.unaddressed


def test_no_conditions_no_recommendations(kb):
    r = engine.recommend(kb, [], "paddy")
    assert r.recommendations == [] and r.unaddressed == []


# ------------------------------------------------------------------ persistence + reports

def test_save_sample_and_recs(con, kb):
    fid = db.create_farmer(con, "kn", "Raichur")
    sid = db.save_sample(con, {"ph": 8.1, "oc": 0.3}, farmer_id=fid, district="Raichur", crop_id="paddy")
    c = soil.classify({"ph": 8.1, "oc": 0.3}, kb.ranges)
    r = engine.recommend(kb, soil.conditions(c), "paddy")
    db.save_recommendations(con, sid, r.recommendations, r.engine_version)
    n = con.execute("SELECT COUNT(*) FROM recommendations WHERE sample_id=?", (sid,)).fetchone()[0]
    assert n == len(r.recommendations) > 0
    cols = [d[1] for d in con.execute("PRAGMA table_info(farmers)")]
    assert not {"name", "phone"} & set(cols)          # privacy by design


def test_reports_build(kb):
    from soilsense import charts
    vals = dict(ph=6.2, oc=0.45, n=230, p=18, k=150, zn=0.5, b=0.4)
    c = soil.classify(vals, kb.ranges)
    r = engine.recommend(kb, soil.conditions(c), "turmeric")
    png = charts.to_png(charts.soil_status_chart(c, kb.ranges, soil.SEVERITY))
    prof = dict(district="Chikkaballapura", crop_name="Turmeric", crop_name_kn="ಅರಿಶಿನ",
                farming_system="Conventional", illustrative=True)
    pdf = report.build_pdf(prof, c, r, png)
    assert pdf[:4] == b"%PDF" and len(pdf) > 5000
    h = report.build_html(prof, c, r, png)
    assert "ಅರಿಶಿನ" in h and "Illustrative" in h and "data:image/png;base64" in h


# ------------------------------------------------------------------ WELL Labs import

def test_welllabs_harmonise_units_and_flags():
    raw = pd.DataFrame({"Sample ID": ["a", "b", "c"], "District": ["raichur", "Chikkaballapur", "Raichur"],
                        "pH": [8.1, 6.0, 99], "OC (%)": [0.3, 0.6, 0.4], "Available P": [5, 10, 2],
                        "Mystery col": [1, 2, 3]})
    raw = raw.rename(columns={"OC (%)": "oc_pct"})
    df, rep = welllabs.harmonise(raw, p_unit="ppm")
    assert rep["mapping"]["ph"] == "pH" and "Mystery col" in rep["unmapped"]
    assert df.loc[0, "p"] == pytest.approx(11.2)                 # 5 ppm * 2.24
    assert df.loc[1, "district"] == "Chikkaballapura"
    assert pd.isna(df.loc[2, "ph"]) and len(rep["implausible_values"]) == 1


# ------------------------------------------------------------------ diversity maths

def test_shannon_simpson_uniform():
    t = pd.DataFrame([[10, 10, 10, 10]], index=["s"])
    a = dv.alpha_diversity(t).iloc[0]
    assert a.shannon == pytest.approx(math.log(4))
    assert a.simpson == pytest.approx(0.75)
    assert a.pielou == pytest.approx(1.0)
    assert a.observed_features == 4


def test_chao1_bias_corrected():
    t = pd.DataFrame([[1, 1, 2, 5]], index=["s"])          # F1=2, F2=1
    assert dv.alpha_diversity(t).iloc[0].chao1 == pytest.approx(4 + 2 * 1 / (2 * 2))


def test_bray_curtis_hand_value():
    t = pd.DataFrame([[1, 2, 3], [3, 2, 1]], index=["a", "b"])
    assert dv.bray_curtis(t).loc["a", "b"] == pytest.approx(4 / 12)


def test_jaccard():
    t = pd.DataFrame([[1, 1, 0], [1, 0, 1]], index=["a", "b"])
    assert dv.jaccard(t).loc["a", "b"] == pytest.approx(1 - 1 / 3)


def test_rarefy_depth_and_drop():
    t = pd.DataFrame([[50, 50], [5, 3]], index=["deep", "shallow"])
    r = dv.rarefy(t, 20)
    assert list(r.index) == ["deep"] and r.sum(axis=1).iloc[0] == 20


def test_pcoa_recovers_euclidean_distances():
    pts = np.array([[0, 0], [3, 0], [0, 4], [3, 4]], float)
    d = np.sqrt(((pts[:, None] - pts[None]) ** 2).sum(-1))
    coords, expl = dv.pcoa(pd.DataFrame(d), n_axes=2)
    d2 = np.sqrt(((coords.to_numpy()[:, None] - coords.to_numpy()[None]) ** 2).sum(-1))
    assert np.allclose(d, d2) and expl.sum() == pytest.approx(1.0)


def _two_group_table(effect=True, n=8, seed=1):
    rng = np.random.default_rng(seed)
    base = rng.integers(5, 50, size=30)
    rows, labels = [], []
    for g in ("conventional", "natural"):
        for _ in range(n):
            lam = base.copy().astype(float)
            if effect and g == "natural":
                lam[:5] *= 6
            rows.append(rng.poisson(lam))
            labels.append(g)
    idx = [f"s{i}" for i in range(len(rows))]
    return pd.DataFrame(rows, index=idx, columns=[f"f{j}" for j in range(30)]), pd.Series(labels, index=idx)


def test_permanova_detects_and_rejects():
    t, g = _two_group_table(effect=True)
    assert dv.permanova(dv.bray_curtis(t), g, 199).get("p_value") < 0.05
    t0, g0 = _two_group_table(effect=False, seed=3)
    assert dv.permanova(dv.bray_curtis(t0), g0, 199).get("p_value") > 0.05


def test_differential_taxa_finds_planted_signal():
    t, g = _two_group_table(effect=True)
    res = dv.differential_taxa(t, g)
    top = set(res.head(5).taxon)
    assert len(top & {"f0", "f1", "f2", "f3", "f4"}) >= 4
    assert (res.q_value >= res.p_value - 1e-12).all()


def test_taxonomy_collapse():
    t = pd.DataFrame([[1, 2, 3]], index=["s"], columns=["a", "b", "c"])
    tx = pd.Series({"a": "d__Bacteria; p__Proteobacteria; c__Alpha", "b": "d__Bacteria; p__Proteobacteria",
                    "c": "d__Bacteria; p__"})
    c = dv.collapse(t, tx, "phylum")
    assert c.loc["s", "Proteobacteria"] == 3 and c.loc["s", "Unassigned"] == 3


def test_pipeline_end_to_end(tmp_path):
    """05_diversity.run on a SYNTHETIC table (test fixture only — never displayed as research)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("div5", db.ROOT / "bioinformatics" / "05_diversity.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    t, g = _two_group_table()
    tx = pd.Series({c: f"d__Bacteria; p__P{int(c[1:]) % 4}; c__C; o__O; f__F; g__G{c}" for c in t.columns})
    summary = m.run(t, tx, pd.DataFrame({"farming_system": g}), "farming_system", label="synthetic", out=tmp_path,
                    permutations=99)
    assert "PERMANOVA" in summary
    for f in ("alpha_diversity.csv", "pcoa.csv", "phylum_relative.csv", "differential_taxa.csv", "metadata.csv"):
        assert (tmp_path / f).exists()


def test_rebuild_with_saved_recommendations(tmp_path):
    """Restarting the app must not fail once farmers have saved recommendations."""
    path = tmp_path / "r.db"
    con = db.build(path)
    kb = engine.KnowledgeBase(con)
    sid = db.save_sample(con, {"oc": 0.3})
    r = engine.recommend(kb, ["OC_LOW"], "ragi")
    db.save_recommendations(con, sid, r.recommendations, r.engine_version)
    con.close()
    db.build(path)          # second start-up


# ------------------------------------------------------------------ paired relic-DNA design

def _pma_pairs(n=10, seed=7, relic=True):
    """SYNTHETIC: each soil split into PMA (live DNA only) and untreated (live + relic DNA).
    Relic DNA adds 8 'dead' taxa (r0-r7) and boosts f0-f2. Test fixture only."""
    rng = np.random.default_rng(seed)
    cols = [f"f{j}" for j in range(30)] + [f"r{j}" for j in range(8)]
    rows, idx, grp, pair = [], [], [], []
    for i in range(n):
        live = np.r_[rng.integers(10, 60, 30).astype(float), np.zeros(8)]
        dead = np.zeros(38)
        if relic:
            dead[:3] = live[:3] * 3
            dead[30:] = rng.integers(20, 60, 8)
        for g, lam in (("PMA", live), ("untreated", live + dead)):
            rows.append(rng.poisson(lam)); idx.append(f"s{i}_{g}"); grp.append(g); pair.append(f"soil{i}")
    t = pd.DataFrame(rows, index=idx, columns=cols)
    return t, pd.Series(grp, index=idx), pd.Series(pair, index=idx)


def test_paired_alpha_detects_relic_inflation():
    t, g, p = _pma_pairs()
    r = dv.paired_alpha(dv.alpha_diversity(t), g, p, "observed_features")
    assert r["n_pairs"] == 10 and r["median_diff"] > 0 and r["p_value"] < 0.01


def test_paired_alpha_null():
    t, g, p = _pma_pairs(relic=False)
    r = dv.paired_alpha(dv.alpha_diversity(t), g, p, "shannon")
    assert r["p_value"] > 0.05


def test_stratified_permanova():
    t, g, p = _pma_pairs()
    bc = dv.bray_curtis(t)
    r = dv.permanova(bc, g, 199, strata=p)
    assert r["stratified"] and r["p_value"] < 0.05
    t0, g0, p0 = _pma_pairs(relic=False, seed=11)
    assert dv.permanova(dv.bray_curtis(t0), g0, 199, strata=p0)["p_value"] > 0.05


def test_paired_differential_finds_relic_taxa():
    t, g, p = _pma_pairs()
    res = dv.paired_differential_taxa(t, g, p)
    top = res[(res.q_value < 0.05) & (res.higher_in == "untreated")].taxon
    assert {"f0", "f1", "f2"} <= set(top) and {f"r{j}" for j in range(8)} <= set(top)


def test_incomplete_pairs_dropped_and_tracking():
    t, g, p = _pma_pairs()
    t, g, p = t.drop("s0_PMA"), g.drop("s0_PMA"), p.drop("s0_PMA")
    assert len(dv.within_pair_distance(dv.bray_curtis(t), g, p)) == 9
    tt = dv.track_taxa(t, g, p, ["f0", "Azotobacter"])
    assert tt.set_index("taxon").loc["f0", "log2_fold_change"] > 0
    assert not tt.set_index("taxon").loc["Azotobacter", "present"]


def test_pipeline_paired_end_to_end(tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("div5", db.ROOT / "bioinformatics" / "05_diversity.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    t, g, p = _pma_pairs()
    tx = pd.Series({c: f"d__Bacteria; p__P; c__C; o__O; f__F; g__{'Bacillus' if c == 'f0' else 'G' + c}"
                    for c in t.columns})
    md = pd.DataFrame({"treatment": g, "soil_id": p})
    s = m.run(t, tx, md, "treatment", label="synthetic PMA", out=tmp_path, permutations=99, pair="soil_id")
    assert "Paired observed_features" in s and "Within-pair" in s
    for f in ("paired_alpha.csv", "within_pair_distance.csv", "paired_differential_taxa.csv", "tracked_taxa.csv"):
        assert (tmp_path / f).exists()
    tt = pd.read_csv(tmp_path / "tracked_taxa.csv").set_index("taxon")
    assert tt.loc["Bacillus", "log2_fold_change"] > 0


# ---------------------------------------------------------------- dispersion

def _euclid(x: pd.DataFrame) -> pd.DataFrame:
    from scipy.spatial.distance import pdist, squareform
    return pd.DataFrame(squareform(pdist(x.to_numpy())), index=x.index, columns=x.index)


def test_betadisper_matches_hand_calculation_for_euclidean_distances():
    # With Euclidean distances, distance to centroid is plain distance to the group mean.
    x = pd.DataFrame([[0, 0], [2, 0], [0, 2], [10, 10], [11, 10], [10, 12]],
                     index=list("abcdef"), columns=["u", "v"], dtype=float)
    g = pd.Series(["A"] * 3 + ["B"] * 3, index=x.index)
    res = dv.betadisper(_euclid(x), g, 99)
    for lvl in ("A", "B"):
        sub = x[g == lvl]
        hand = np.sqrt(((sub - sub.mean()) ** 2).sum(axis=1))
        assert np.allclose(res["distances"][sub.index], hand)


def test_betadisper_detects_unequal_spread_but_not_equal_spread():
    rng = np.random.default_rng(7)
    tight = rng.normal(0, 0.2, (12, 5))
    wide = rng.normal(0, 2.0, (12, 5))
    idx = [f"s{i}" for i in range(24)]
    g = pd.Series(["tight"] * 12 + ["wide"] * 12, index=idx)
    spread = dv.betadisper(_euclid(pd.DataFrame(np.vstack([tight, wide]), index=idx)), g, 199)
    assert spread["p_value"] < 0.05
    same = rng.normal(0, 1.0, (24, 5))
    assert dv.betadisper(_euclid(pd.DataFrame(same, index=idx)), g, 199)["p_value"] > 0.05


def test_betadisper_runs_on_bray_curtis():
    t, g = _two_group_table(effect=False, seed=3)
    res = dv.betadisper(dv.bray_curtis(t), g, 99)
    assert 0 < res["p_value"] <= 1 and (res["distances"] >= 0).all()


# ---------------------------------------------------------------- factorial PERMANOVA

def _factorial_table(effect_a: bool, effect_b: bool, seed: int = 11):
    """3 x 3 design, 4 replicates per cell, like mulch x Ghanjeevamrit in PRJEB88143."""
    rng = np.random.default_rng(seed)
    rows, meta = [], []
    for a in range(3):
        for b in range(3):
            for r in range(4):
                lam = np.full(30, 20.0)
                if effect_a:
                    lam[a * 5:(a + 1) * 5] *= 4
                if effect_b:
                    lam[15 + b * 5:15 + (b + 1) * 5] *= 4
                rows.append(rng.poisson(lam))
                meta.append(dict(mulch=f"m{a}", dose=f"d{b}"))
    idx = [f"s{i}" for i in range(36)]
    return (pd.DataFrame(rows, index=idx, columns=[f"f{i}" for i in range(30)]),
            pd.DataFrame(meta, index=idx))


def test_permanova_terms_separates_the_two_factors():
    t, md = _factorial_table(effect_a=True, effect_b=False)
    res = dv.permanova_terms(dv.bray_curtis(t), md, ["mulch", "dose"], permutations=199).set_index("term")
    assert res.loc["mulch", "p_value"] < 0.05
    assert res.loc["dose", "p_value"] > 0.05
    assert list(res.df) == [2, 2, 4, 27, 35]
    assert np.isclose(res.loc[["mulch", "dose", "mulch:dose", "Residual"], "sum_sq"].sum(), res.loc["Total", "sum_sq"])


def test_permanova_terms_agrees_with_one_way_permanova():
    t, g = _two_group_table(effect=True)
    dm = dv.bray_curtis(t)
    one = dv.permanova(dm, g, 99)
    multi = dv.permanova_terms(dm, g.to_frame("group"), ["group"], permutations=99)
    assert np.isclose(multi.loc[0, "F"], one["pseudo_F"])


# ---------------------------------------------------------------- inputs vs soil

def test_input_overlap_measures_input_borne_share_against_a_baseline():
    rng = np.random.default_rng(5)
    cols = [f"a{i}" for i in range(40)]            # a0-a9 live in the inputs only
    def sample(input_dose):
        lam = np.r_[np.full(10, 0.01), np.full(30, 30.0)]
        lam[:10] += input_dose
        return rng.poisson(lam)
    rows = [rng.poisson(np.r_[np.full(10, 80.0), np.full(30, 0.01)]) for _ in range(3)]   # inputs
    rows += [sample(40.0) for _ in range(6)]                                            # treated soil
    rows += [sample(0.0) for _ in range(6)]                                             # conventional soil
    idx = [f"s{i}" for i in range(15)]
    t = pd.DataFrame(rows, index=idx, columns=cols)
    g = pd.Series(["input"] * 3 + ["natural"] * 6 + ["conventional"] * 6, index=idx)
    res = dv.input_overlap(t, g)
    assert "input" not in set(res.group) and len(res) == 12
    share = res.groupby("group").share_of_reads.mean()
    assert share["natural"] > 0.2 > 0.02 > share["conventional"]
    assert res.attrs["input_borne_asvs"] >= 10
    assert ((res.share_of_asvs >= 0) & (res.share_of_asvs <= 1)).all()


def test_input_overlap_needs_input_samples():
    t, g = _two_group_table(effect=False)
    with pytest.raises(ValueError):
        dv.input_overlap(t, g, input_group="input")
