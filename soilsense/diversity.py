"""Microbial community statistics for Module B (16S / ITS feature tables).

Input convention: a feature table as a pandas DataFrame with
    rows = samples, columns = features (ASVs), values = read counts,
plus a metadata DataFrame indexed by sample ID.

Implemented in NumPy/SciPy (no scikit-bio dependency) so it runs on free hosting.
Results are cross-checkable against QIIME 2 `diversity core-metrics`.

IMPORTANT: analyse one study at a time. Do not concatenate feature tables from
different BioProjects — primers, platforms and designs differ (batch effects).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


# ---------------------------------------------------------------- rarefaction

def rarefy(table: pd.DataFrame, depth: int, seed: int = 42) -> pd.DataFrame:
    """Subsample each sample to `depth` reads without replacement.
    Samples with fewer reads than `depth` are dropped (and reported by the caller)."""
    rng = np.random.default_rng(seed)
    keep = table.sum(axis=1) >= depth
    out = np.zeros((int(keep.sum()), table.shape[1]), dtype=np.int64)
    for i, (_, row) in enumerate(table[keep].iterrows()):
        out[i] = rng.multivariate_hypergeometric(row.to_numpy(dtype=np.int64), depth)
    return pd.DataFrame(out, index=table.index[keep], columns=table.columns)


# ---------------------------------------------------------------- alpha diversity

def _alpha_row(c: np.ndarray) -> dict:
    c = c[c > 0].astype(float)
    n = c.sum()
    s_obs = len(c)
    if n == 0:
        return dict(observed_features=0, shannon=np.nan, simpson=np.nan, pielou=np.nan,
                    chao1=np.nan, goods_coverage=np.nan)
    p = c / n
    shannon = float(-(p * np.log(p)).sum())                   # natural log
    simpson = float(1 - (p ** 2).sum())                      # Gini–Simpson
    pielou = float(shannon / np.log(s_obs)) if s_obs > 1 else np.nan
    f1, f2 = int((c == 1).sum()), int((c == 2).sum())
    chao1 = float(s_obs + f1 * (f1 - 1) / (2 * (f2 + 1)))      # bias-corrected
    goods = float(1 - f1 / n)
    return dict(observed_features=s_obs, shannon=shannon, simpson=simpson, pielou=pielou,
                chao1=chao1, goods_coverage=goods)


def alpha_diversity(table: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame([_alpha_row(r) for r in table.to_numpy()], index=table.index)


def compare_alpha(alpha: pd.DataFrame, groups: pd.Series, metric: str = "shannon") -> dict:
    """Non-parametric group test: Mann–Whitney (2 groups) or Kruskal–Wallis (>2)."""
    g = groups.loc[alpha.index]
    samples = [alpha.loc[g == lvl, metric].dropna().to_numpy() for lvl in sorted(g.unique())]
    if len(samples) < 2 or any(len(s) < 2 for s in samples):
        return dict(test=None, statistic=np.nan, p_value=np.nan, note="too few samples per group")
    if len(samples) == 2:
        r = stats.mannwhitneyu(*samples, alternative="two-sided")
        test = "Mann-Whitney U"
    else:
        r = stats.kruskal(*samples)
        test = "Kruskal-Wallis"
    return dict(test=test, statistic=float(r.statistic), p_value=float(r.pvalue),
                groups={lvl: len(s) for lvl, s in zip(sorted(g.unique()), samples)})


# ---------------------------------------------------------------- beta diversity

def bray_curtis(table: pd.DataFrame) -> pd.DataFrame:
    x = table.to_numpy(dtype=float)
    n = x.shape[0]
    d = np.zeros((n, n))
    totals = x.sum(axis=1)
    for i in range(n):
        num = np.abs(x[i] - x[i + 1:]).sum(axis=1)
        den = totals[i] + totals[i + 1:]
        with np.errstate(invalid="ignore", divide="ignore"):
            d[i, i + 1:] = np.where(den > 0, num / den, 0.0)
    d = d + d.T
    return pd.DataFrame(d, index=table.index, columns=table.index)


def jaccard(table: pd.DataFrame) -> pd.DataFrame:
    x = table.to_numpy() > 0
    inter = x.astype(int) @ x.T.astype(int)
    sizes = x.sum(axis=1)
    union = sizes[:, None] + sizes[None, :] - inter
    with np.errstate(invalid="ignore", divide="ignore"):
        d = np.where(union > 0, 1 - inter / union, 0.0)
    np.fill_diagonal(d, 0.0)
    return pd.DataFrame(d, index=table.index, columns=table.index)


def pcoa(dm: pd.DataFrame, n_axes: int = 3) -> tuple[pd.DataFrame, np.ndarray]:
    """Classical (metric) PCoA. Returns coordinates and proportion explained."""
    d2 = dm.to_numpy() ** 2
    n = d2.shape[0]
    j = np.eye(n) - np.ones((n, n)) / n
    b = -0.5 * j @ d2 @ j
    vals, vecs = np.linalg.eigh(b)
    order = np.argsort(vals)[::-1]
    vals, vecs = vals[order], vecs[:, order]
    pos = vals > 1e-10
    k = min(n_axes, int(pos.sum()))
    coords = vecs[:, :k] * np.sqrt(vals[:k])
    explained = vals[:k] / vals[pos].sum()
    cols = [f"PC{i + 1}" for i in range(k)]
    return pd.DataFrame(coords, index=dm.index, columns=cols), explained


def permanova(dm: pd.DataFrame, groups: pd.Series, permutations: int = 999,
              seed: int = 42, strata: pd.Series | None = None) -> dict:
    """One-way PERMANOVA (Anderson 2001) on a distance matrix.

    `strata` (e.g. the soil sample each PMA/untreated half came from) restricts
    permutations to within each stratum — equivalent to vegan::adonis2(strata=).
    """
    labels = groups.loc[dm.index].to_numpy()
    blocks = None
    if strata is not None:
        st = strata.loc[dm.index].to_numpy()
        blocks = [np.where(st == b)[0] for b in np.unique(st)]
    d2 = dm.to_numpy() ** 2
    n = len(labels)
    levels = np.unique(labels)
    a = len(levels)
    if a < 2 or n <= a:
        return dict(pseudo_F=np.nan, p_value=np.nan, permutations=0, note="need >=2 groups and n > groups")
    iu = np.triu_indices(n, 1)
    ss_total = d2[iu].sum() / n

    def f_stat(lab):
        ss_w = 0.0
        for lvl in levels:
            idx = np.where(lab == lvl)[0]
            if len(idx) > 1:
                sub = d2[np.ix_(idx, idx)]
                ss_w += sub[np.triu_indices(len(idx), 1)].sum() / len(idx)
        ss_a = ss_total - ss_w
        return (ss_a / (a - 1)) / (ss_w / (n - a)) if ss_w > 0 else np.inf

    f_obs = f_stat(labels)
    rng = np.random.default_rng(seed)

    def shuffle():
        if blocks is None:
            return rng.permutation(labels)
        out = labels.copy()
        for idx in blocks:
            out[idx] = labels[rng.permutation(idx)]
        return out

    perm = np.array([f_stat(shuffle()) for _ in range(permutations)])
    p = (np.sum(perm >= f_obs) + 1) / (permutations + 1)
    return dict(pseudo_F=float(f_obs), p_value=float(p), permutations=permutations,
                n=n, groups=int(a), stratified=blocks is not None)



def _dummies(values: np.ndarray) -> np.ndarray:
    levels = np.unique(values)
    return (values[:, None] == levels[None, 1:]).astype(float)   # treatment coding, first level dropped


def permanova_terms(dm: pd.DataFrame, metadata: pd.DataFrame, factors: list[str],
                    interaction: bool = True, permutations: int = 999, seed: int = 42) -> pd.DataFrame:
    """Multi-factor PERMANOVA with sequential (type I) sums of squares, like
    vegan::adonis2(by = "terms"), for factorial designs such as
    mulch x Ghanjeevamrit dose. Rows are permuted freely.

    Sums of squares come from the Gower-centred matrix G and hat matrices:
    SS(term) = tr(G (H_with - H_without)). For a balanced design the order of
    factors does not change the result; for an unbalanced one it does, so the
    order used is reported.
    """
    ids = dm.index
    md = metadata.loc[ids]
    d2 = dm.to_numpy(dtype=float) ** 2
    n = len(ids)
    j = np.eye(n) - np.ones((n, n)) / n
    g = -0.5 * j @ d2 @ j

    blocks: list[tuple[str, np.ndarray]] = []
    for f in factors:
        blocks.append((f, _dummies(md[f].astype(str).to_numpy())))
    if interaction and len(factors) == 2:
        a, b = blocks[0][1], blocks[1][1]
        blocks.append((f"{factors[0]}:{factors[1]}",
                       np.column_stack([a[:, i] * b[:, k] for i in range(a.shape[1]) for k in range(b.shape[1])])))

    hats, dfs = [], []
    x = np.ones((n, 1))
    prev_rank = 1
    for _, cols in blocks:
        x = np.column_stack([x, cols])
        rank = np.linalg.matrix_rank(x)
        hats.append(x @ np.linalg.pinv(x))
        dfs.append(rank - prev_rank)
        prev_rank = rank
    h0 = np.ones((n, n)) / n
    df_res = n - prev_rank
    if df_res <= 0:
        raise ValueError("no residual degrees of freedom: too few samples for this model")

    def table(gm):
        ss, last = [], h0
        for h in hats:
            ss.append(np.trace(gm @ (h - last)))
            last = h
        return np.array(ss), np.trace(gm @ (np.eye(n) - hats[-1]))

    ss, ss_res = table(g)
    f_obs = (ss / np.array(dfs)) / (ss_res / df_res)
    rng = np.random.default_rng(seed)
    exceed = np.zeros(len(blocks))
    for _ in range(permutations):
        p = rng.permutation(n)
        ssp, ssr = table(g[np.ix_(p, p)])
        exceed += ((ssp / np.array(dfs)) / (ssr / df_res)) >= f_obs - 1e-12
    total = np.trace(g)
    out = pd.DataFrame({
        "term": [name for name, _ in blocks] + ["Residual", "Total"],
        "df": dfs + [df_res, n - 1],
        "sum_sq": list(ss) + [ss_res, total],
        "R2": list(ss / total) + [ss_res / total, 1.0],
        "F": list(f_obs) + [np.nan, np.nan],
        "p_value": list((exceed + 1) / (permutations + 1)) + [np.nan, np.nan],
    })
    out.attrs.update(permutations=permutations, order=list(factors), n=n)
    return out


def _pcoa_coords(dm: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """All principal coordinates of a distance matrix, split into the axes with
    positive and with negative eigenvalues (non-Euclidean distances such as
    Bray-Curtis produce some negative ones)."""
    d2 = dm.to_numpy(dtype=float) ** 2
    n = d2.shape[0]
    j = np.eye(n) - np.ones((n, n)) / n
    g = -0.5 * j @ d2 @ j
    vals, vecs = np.linalg.eigh(g)
    tol = 1e-10 * max(1.0, np.abs(vals).max())
    pos, neg = vals > tol, vals < -tol
    return vecs[:, pos] * np.sqrt(vals[pos]), vecs[:, neg] * np.sqrt(-vals[neg])


def betadisper(dm: pd.DataFrame, groups: pd.Series, permutations: int = 999,
               seed: int = 42) -> dict:
    """Homogeneity of multivariate dispersions (Anderson 2006; vegan::betadisper
    with type = "centroid", then a permutation test of the ANOVA F).

    PERMANOVA can report a "difference" that is only a difference in spread.
    Run this alongside it: a significant result here means group spreads differ,
    and a PERMANOVA difference must be read with that in mind.
    """
    labels = groups.loc[dm.index].to_numpy()
    levels = np.unique(labels)
    if len(levels) < 2 or len(labels) <= len(levels):
        return dict(F=np.nan, p_value=np.nan, permutations=0, note="need >=2 groups and n > groups")
    xp, xn = _pcoa_coords(dm)
    z = np.empty(len(labels))
    for lvl in levels:
        idx = labels == lvl
        dp = ((xp[idx] - xp[idx].mean(axis=0)) ** 2).sum(axis=1)
        dn = ((xn[idx] - xn[idx].mean(axis=0)) ** 2).sum(axis=1) if xn.shape[1] else 0.0
        z[idx] = np.sqrt(np.clip(dp - dn, 0, None))

    def f_stat(lab):
        return stats.f_oneway(*[z[lab == lvl] for lvl in levels]).statistic

    f_obs = f_stat(labels)
    rng = np.random.default_rng(seed)
    perm = np.array([f_stat(rng.permutation(labels)) for _ in range(permutations)])
    p = (np.sum(perm >= f_obs) + 1) / (permutations + 1)
    return dict(F=float(f_obs), p_value=float(p), permutations=permutations,
                distances=pd.Series(z, index=dm.index, name="distance_to_centroid"),
                group_mean_distance={str(l): float(z[labels == l].mean()) for l in levels})


# ---------------------------------------------------------------- inputs vs soil

def input_overlap(table: pd.DataFrame, groups: pd.Series, input_group: str = "input",
                  min_count: int = 2, min_input_samples: int = 1) -> pd.DataFrame:
    """For every non-input sample, how much of its community is also found in
    the applied inputs (e.g. Jeevamrit, Ghanjeevamrit).

    An ASV counts as "input-borne" if it has at least `min_count` reads in at
    least `min_input_samples` input samples. Returned per sample: ASVs observed,
    input-borne ASVs observed, and the share of ASVs and of reads they make up.

    Read this with care. Sharing is not origin: common soil and gut taxa will be
    shared by any soil, so the conventional (no-input) soils are the baseline to
    compare against. Amplicon data also cannot tell living cells from relic DNA,
    so a high share in treated soil may partly be DNA carried in with the input.
    """
    g = groups.loc[table.index]
    inputs = table[g == input_group]
    if inputs.empty:
        raise ValueError(f"no samples labelled {input_group!r}")
    borne = ((inputs >= min_count).sum(axis=0) >= min_input_samples)
    soil = table[g != input_group]
    present = soil > 0
    out = pd.DataFrame({
        "group": g[soil.index],
        "asvs": present.sum(axis=1),
        "input_borne_asvs": present.loc[:, borne].sum(axis=1),
        "reads": soil.sum(axis=1),
        "input_borne_reads": soil.loc[:, borne].sum(axis=1),
    })
    out["share_of_asvs"] = out.input_borne_asvs / out.asvs.where(out.asvs > 0)
    out["share_of_reads"] = out.input_borne_reads / out.reads.where(out.reads > 0)
    out.attrs.update(input_borne_asvs=int(borne.sum()), min_count=min_count,
                     min_input_samples=min_input_samples)
    return out

# ---------------------------------------------------------------- taxonomy

RANKS = ["domain", "phylum", "class", "order", "family", "genus", "species"]


def parse_taxonomy(taxon: str) -> dict:
    """Parse SILVA/UNITE strings like 'd__Bacteria; p__Proteobacteria; ...'."""
    parts = [t.strip() for t in str(taxon).split(";") if t.strip()]
    out = {}
    for i, part in enumerate(parts[: len(RANKS)]):
        name = part.split("__", 1)[1] if "__" in part else part
        out[RANKS[i]] = name if name else None
    return out


def collapse(table: pd.DataFrame, taxonomy: pd.Series, rank: str = "phylum") -> pd.DataFrame:
    """Sum feature counts to a taxonomic rank. `taxonomy` maps feature ID -> taxon string."""
    labels = {}
    for fid in table.columns:
        t = parse_taxonomy(taxonomy.get(fid, "")) if fid in taxonomy.index else {}
        labels[fid] = t.get(rank) or "Unassigned"
    return table.T.groupby(pd.Series(labels)).sum().T


def relative_abundance(table: pd.DataFrame) -> pd.DataFrame:
    return table.div(table.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)


# ---------------------------------------------------------------- differential abundance (exploratory)

def clr(table: pd.DataFrame, pseudocount: float = 0.5) -> pd.DataFrame:
    x = np.log(table.to_numpy(dtype=float) + pseudocount)
    return pd.DataFrame(x - x.mean(axis=1, keepdims=True), index=table.index, columns=table.columns)


def bh_fdr(p: np.ndarray) -> np.ndarray:
    p = np.asarray(p, dtype=float)
    n = len(p)
    order = np.argsort(p)
    ranked = p[order] * n / np.arange(1, n + 1)
    q = np.minimum.accumulate(ranked[::-1])[::-1]
    out = np.empty(n)
    out[order] = np.minimum(q, 1.0)
    return out


def differential_taxa(table: pd.DataFrame, groups: pd.Series, min_prevalence: float = 0.2) -> pd.DataFrame:
    """CLR + Mann–Whitney per taxon with BH-FDR. Exploratory screen only —
    confirm with a compositional method (ANCOM-BC / ALDEx2) before reporting."""
    g = groups.loc[table.index]
    levels = sorted(g.unique())
    if len(levels) != 2:
        raise ValueError("differential_taxa supports exactly two groups")
    prev = (table > 0).mean(axis=0)
    t = table.loc[:, prev >= min_prevalence]
    z = clr(t)
    rows = []
    for col in z.columns:
        a, b = z.loc[g == levels[0], col], z.loc[g == levels[1], col]
        if a.nunique() + b.nunique() <= 2:
            p = 1.0
        else:
            p = stats.mannwhitneyu(a, b, alternative="two-sided").pvalue
        rows.append(dict(taxon=col, mean_clr_diff=float(b.mean() - a.mean()), p_value=float(p),
                         higher_in=levels[1] if b.mean() > a.mean() else levels[0]))
    res = pd.DataFrame(rows)
    if res.empty:
        return res
    res["q_value"] = bh_fdr(res.p_value.to_numpy())
    return res.sort_values("q_value").reset_index(drop=True)


# ---------------------------------------------------------------- paired designs (e.g. PMA vs untreated)
#
# In a relic-DNA study each soil sample is split in two: one half treated with
# propidium monoazide (PMA, removes DNA from dead cells), one left untreated.
# The halves are NOT independent, so every comparison below is within-pair.

def _pairs(groups: pd.Series, pairs: pd.Series, index) -> tuple[pd.DataFrame, list]:
    """Return a frame (pair x level) of sample IDs, keeping only complete pairs."""
    df = pd.DataFrame({"g": groups.loc[index], "p": pairs.loc[index]})
    levels = sorted(df.g.unique())
    if len(levels) != 2:
        raise ValueError(f"paired analysis needs exactly two groups, got {levels}")
    wide = df.reset_index().pivot_table(index="p", columns="g", values=df.index.name or "index",
                                        aggfunc="first")
    wide = wide.dropna()
    return wide, levels


def paired_alpha(alpha: pd.DataFrame, groups: pd.Series, pairs: pd.Series,
                 metric: str = "shannon") -> dict:
    """Wilcoxon signed-rank test on within-pair differences (level[1] - level[0])."""
    alpha = alpha.copy()
    alpha.index.name = "sample"
    wide, levels = _pairs(groups, pairs, alpha.index)
    a = alpha.loc[wide[levels[0]], metric].to_numpy()
    b = alpha.loc[wide[levels[1]], metric].to_numpy()
    diff = b - a
    if len(diff) < 3:
        return dict(test=None, n_pairs=len(diff), note="too few complete pairs")
    if np.allclose(diff, 0):
        stat, p = 0.0, 1.0
    else:
        r = stats.wilcoxon(b, a)
        stat, p = float(r.statistic), float(r.pvalue)
    return dict(test="Wilcoxon signed-rank", metric=metric, n_pairs=len(diff),
                median_diff=float(np.median(diff)), mean_pct_change=float(np.mean(diff / np.where(a == 0, np.nan, a)) * 100),
                statistic=stat, p_value=p, direction=f"{levels[1]} - {levels[0]}")


def within_pair_distance(dm: pd.DataFrame, groups: pd.Series, pairs: pd.Series) -> pd.DataFrame:
    """Distance between the two halves of each sample (size of the treatment effect per soil)."""
    idx = pd.Index(dm.index, name="sample")
    wide, levels = _pairs(groups, pairs, idx)
    rows = [{"pair": p, levels[0]: r[levels[0]], levels[1]: r[levels[1]],
             "distance": float(dm.loc[r[levels[0]], r[levels[1]]])} for p, r in wide.iterrows()]
    return pd.DataFrame(rows)


def paired_differential_taxa(table: pd.DataFrame, groups: pd.Series, pairs: pd.Series,
                             min_prevalence: float = 0.2) -> pd.DataFrame:
    """Per-taxon within-pair CLR difference, Wilcoxon signed-rank + BH-FDR.

    Positive mean_clr_diff = taxon relatively MORE abundant in level[1].
    For PMA studies with levels ['PMA', 'untreated'], positive = inflated by relic DNA.
    Exploratory; confirm with a compositional paired model before reporting.
    """
    t = table.copy()
    t.index.name = "sample"
    wide, levels = _pairs(groups, pairs, t.index)
    prev = (t > 0).mean(axis=0)
    t = t.loc[:, prev >= min_prevalence]
    z = clr(t)
    a = z.loc[wide[levels[0]]].to_numpy()
    b = z.loc[wide[levels[1]]].to_numpy()
    d = b - a
    rows = []
    for j, col in enumerate(z.columns):
        dj = d[:, j]
        if len(dj) < 3 or np.allclose(dj, 0):
            p = 1.0
        else:
            p = float(stats.wilcoxon(b[:, j], a[:, j]).pvalue)
        rows.append(dict(taxon=col, mean_clr_diff=float(dj.mean()), p_value=p,
                         higher_in=levels[1] if dj.mean() > 0 else levels[0]))
    res = pd.DataFrame(rows)
    if res.empty:
        return res
    res["q_value"] = bh_fdr(res.p_value.to_numpy())
    return res.sort_values(["q_value", "mean_clr_diff"], ascending=[True, False]).reset_index(drop=True)


def track_taxa(table: pd.DataFrame, groups: pd.Series, pairs: pd.Series,
               taxa: list[str]) -> pd.DataFrame:
    """Mean relative abundance of named taxa (e.g. beneficial genera) in each group,
    and the within-pair fold change. Taxa absent from the table are reported as missing."""
    rel = relative_abundance(table)
    rel.index.name = "sample"
    wide, levels = _pairs(groups, pairs, rel.index)
    out = []
    for tx in taxa:
        if tx not in rel.columns:
            out.append(dict(taxon=tx, present=False))
            continue
        a = rel.loc[wide[levels[0]], tx].to_numpy()
        b = rel.loc[wide[levels[1]], tx].to_numpy()
        out.append(dict(taxon=tx, present=True,
                        **{f"mean_rel_{levels[0]}": float(a.mean()), f"mean_rel_{levels[1]}": float(b.mean())},
                        log2_fold_change=float(np.log2((b.mean() + 1e-9) / (a.mean() + 1e-9)))))
    return pd.DataFrame(out)
