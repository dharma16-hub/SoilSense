"""SoilSense Bio — Streamlit farmer interface (Module E) tying together
Module A (Soil Health Explorer), B (Microbiome Knowledge Explorer),
C (Organic Farming Knowledgebase) and D (Recommendation Engine).

Run:  streamlit run app.py
"""
from __future__ import annotations

import html
from pathlib import Path

import pandas as pd
import streamlit as st

from soilsense import __version__, charts, db, engine, prjeb88143, report, soil, ui
from soilsense import lang as lang_mod
from soilsense import i18n
from soilsense.i18n import t

ROOT = Path(__file__).resolve().parent
PROCESSED = ROOT / "data" / "processed"
REPO_URL = "https://github.com/dharma16-hub/SoilSense"
SITE_URL = "https://dharma16-hub.github.io/SoilSense/"

DISTRICTS = ["Bagalkote", "Ballari", "Belagavi", "Bengaluru Rural", "Bengaluru Urban", "Bengaluru South",
             "Bidar", "Chamarajanagara", "Chikkaballapura", "Chikkamagaluru", "Chitradurga",
             "Dakshina Kannada", "Davanagere", "Dharwad", "Gadag", "Hassan", "Haveri", "Kalaburagi",
             "Kodagu", "Kolar", "Koppal", "Mandya", "Mysuru", "Raichur", "Shivamogga", "Tumakuru",
             "Udupi", "Uttara Kannada", "Vijayanagara", "Vijayapura", "Yadgir"]
FARMING_SYSTEMS = ["fs_conventional", "fs_transition", "fs_organic"]


def system_code(profile: dict) -> str:
    """Map the interface key (fs_organic) to the engine's system code (organic)."""
    return (profile.get("farming_system") or "fs_conventional").replace("fs_", "", 1)
EXAMPLE = dict(ph=6.2, ec=0.3, oc=0.45, n=230.0, p=18.0, k=150.0, zn=0.5, b=0.4)  # from project brief mock-up
PAGES = ["nav_home", "nav_soil", "nav_plan", "nav_practices", "nav_microbes", "nav_data"]

st.set_page_config(page_title="SoilSense Bio", page_icon="🌱", layout="centered", initial_sidebar_state="collapsed")


# ---------------------------------------------------------------- data access

@st.cache_resource
def get_db():
    path = db.DEFAULT_DB
    con = db.build(path)  # rebuild knowledge tables from seed CSVs on start (fast, keeps git as truth)
    return con


@st.cache_resource
def get_kb():
    return engine.KnowledgeBase(get_db())


def state():
    ss = st.session_state
    ss.setdefault("lang", "en")
    ss.setdefault("page", "nav_home")
    ss.setdefault("soil_values", {})
    ss.setdefault("profile", {"district": "Chikkaballapura", "crop_id": "turmeric",
                              "farming_system": "fs_conventional", "illustrative": False})
    ss.setdefault("analysis", None)
    ss.setdefault("farmer_id", None)
    return ss


def crop_label(kb, crop_id, lang):
    if crop_id not in kb.crops.index:
        return "—"
    row = kb.crops.loc[crop_id]
    return lang_mod.field(row, "name", lang)


# ---------------------------------------------------------------- pages

def page_home(ss, kb):
    L = ss.lang
    # The header already carries the name and tagline; the page opens with what the app does.
    st.markdown(f'<p class="ss-lead">{html.escape(t("home_intro", L))}</p>', unsafe_allow_html=True)
    # Show, don't tell: one click to a finished plan (v4.1).
    if st.button(t("sample_report", L), type="primary", use_container_width=True):
        load_example(ss, kb)
        ss.page = "nav_plan"
        st.rerun()
    st.caption(t("sample_report_help", L))
    b1, b2 = st.columns(2)
    if b1.button(t("start", L), use_container_width=True):
        ss.page = "nav_soil"
        st.rerun()
    prj = prjeb88143.load()
    if prj is not None and b2.button(t("see_result", L), use_container_width=True):
        ss.page = "nav_microbes"
        st.rerun()
    st.markdown(ui.callout(t("honesty_box", L), L), unsafe_allow_html=True)
    con = get_db()
    n_ref = con.execute("SELECT COUNT(*) FROM soil_samples WHERE source='welllabs'").fetchone()[0]
    metrics = [(t("metric_studies", L), int((kb.studies.evidence_grade != "REF").sum())),
               (t("metric_practices", L), len(kb.practices)),
               (t("metric_microbes", L), len(kb.microbes))]
    if prj is not None:
        metrics.append((t("metric_soils_16s", L), prj.n_soils))
    if n_ref:  # shown only once the WELL Labs file is imported; a 0 read as a broken app
        metrics.append((t("metric_welllabs", L), n_ref))
    for col, (label, value) in zip(st.columns(len(metrics)), metrics):
        col.metric(label, value)
    if prj is not None:
        st.success(t("home_new", L), icon="🧬")


def load_example(ss, kb):
    """Fill the illustrative farm and compute its plan without saving anything."""
    ss.soil_values = dict(EXAMPLE)
    for p in soil.PARAM_META:                      # push values into the widgets' own state
        st.session_state[f"in_{p}"] = EXAMPLE.get(p)
    ss.profile.update(district="Chikkaballapura", crop_id="turmeric", illustrative=True)
    analyse(ss, kb)


def analyse(ss, kb) -> str | None:
    """Classify ss.soil_values and build the plan; returns an error message or None.
    Saves anonymously unless the values are the illustrative example."""
    L = ss.lang
    prof = ss.profile
    try:
        classified = soil.classify(ss.soil_values, kb.ranges)
    except soil.ValidationError as err:
        return str(err)
    if not classified:
        return t("soil_help", L)
    conds = soil.conditions(classified)
    result = engine.recommend(kb, conds, prof["crop_id"], system=system_code(prof))
    if not prof.get("illustrative"):
        con = get_db()
        if ss.farmer_id is None:
            ss.farmer_id = db.create_farmer(con, L, prof["district"])
        sid = db.save_sample(con, ss.soil_values, farmer_id=ss.farmer_id, district=prof["district"],
                             crop_id=prof["crop_id"], farming_system=prof["farming_system"])
        db.save_recommendations(con, sid, result.recommendations, result.engine_version)
        st.toast(t("saved", L))
    ss.analysis = dict(classified=classified, conditions=conds, result=result)
    return None


def page_soil(ss, kb):
    L = ss.lang
    st.header(t("nav_soil", L))
    prof = ss.profile

    st.subheader(t("profile", L))
    c1, c2 = st.columns(2)
    prof["district"] = c1.selectbox(t("district", L), DISTRICTS,
                                    index=DISTRICTS.index(prof.get("district") or "Chikkaballapura"))
    crop_ids = list(kb.crops.index)
    prof["crop_id"] = c2.selectbox(t("crop", L), crop_ids, index=crop_ids.index(prof.get("crop_id") or "turmeric"),
                                   format_func=lambda c: crop_label(kb, c, L))
    prof["farming_system"] = st.radio(t("farming_system", L), FARMING_SYSTEMS,
                                      index=FARMING_SYSTEMS.index(prof.get("farming_system") or "fs_conventional"),
                                      format_func=lambda k: t(k, L), horizontal=True)

    st.subheader(t("soil_values", L))
    st.caption(t("soil_help", L))
    if st.button(t("load_example", L)):
        load_example(ss, kb)
        st.rerun()
    if prof.get("illustrative"):
        st.markdown(ui.callout(t("example_warning", L), L), unsafe_allow_html=True)

    vals = dict(ss.soil_values)

    def num(col, p, step):
        unit = soil.param_unit(p)
        label = soil.param_name(p, L) + (f" ({unit})" if unit else "")
        key = f"in_{p}"
        kwargs = {} if key in st.session_state else {"value": vals.get(p)}
        vals[p] = col.number_input(label, min_value=0.0, step=step, format="%.2f", key=key, **kwargs)

    st.markdown(f"**{t('major', L)}**")
    a, b, c = st.columns(3)
    num(a, "ph", 0.1); num(b, "oc", 0.05); num(c, "ec", 0.1)
    a, b, c = st.columns(3)
    num(a, "n", 10.0); num(b, "p", 1.0); num(c, "k", 10.0)
    with st.expander(t("micro", L)):
        a, b, c = st.columns(3)
        num(a, "s", 1.0); num(b, "zn", 0.1); num(c, "fe", 0.5)
        a, b, c = st.columns(3)
        num(a, "mn", 0.1); num(b, "cu", 0.05); num(c, "b", 0.05)

    if st.button(t("analyse", L), type="primary"):
        entered = {k: v for k, v in vals.items() if v is not None}
        if entered != EXAMPLE:   # blank boxes are None, so compare only what was entered
            prof["illustrative"] = False
        ss.soil_values = entered
        error = analyse(ss, kb)
        if error:
            st.error(error)
            return

    if ss.analysis:
        show_soil_report(ss, kb)


def show_soil_report(ss, kb):
    L = ss.lang
    an = ss.analysis
    classified = an["classified"]
    st.subheader(t("report_title", L))
    icon = {0: "✅", 1: "⚠️", 2: "❗"}
    rows = [{t("parameter", L): soil.param_name(p, L),
             t("value", L): f"{r.value:g} {'' if r.unit == 'pH units' else r.unit}",
             t("status", L): f"{icon[r.severity]} {r.label(L)}"}
            for p, r in classified.items()]
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
    st.pyplot(charts.soil_status_chart(classified, kb.ranges, soil.SEVERITY))

    st.markdown(f"**{t('limitations_found', L)}**")
    if an["conditions"]:
        st.write(" · ".join(engine.condition_label(c, L) for c in an["conditions"]))
        if st.button(t("nav_plan", L) + " →", type="primary"):
            ss.page = "nav_plan"
            st.rerun()
    else:
        st.success(t("no_limitations", L))

    st.markdown(f"**{t('compare_district', L)}**")
    ref = db.query(get_db(), "SELECT * FROM soil_samples WHERE source='welllabs' AND district=?",
                   (ss.profile["district"],))
    if len(ref) < 10:
        st.caption(t("no_reference_data", L))
    else:
        out = []
        for p, r in classified.items():
            pct = soil.percentile_in(ref[p], r.value) if p in ref else None
            if pct is not None:
                out.append({t("parameter", L): soil.param_name(p, L), t("your_value", L): r.value,
                            t("district_median", L): round(pd.to_numeric(ref[p]).median(), 2),
                            t("higher_than_pct", L): round(pct)})
        st.caption(t("samples_caption", L).format(n=len(ref)))
        st.dataframe(pd.DataFrame(out), hide_index=True, use_container_width=True)


def page_plan(ss, kb):
    L = ss.lang
    st.header(t("nav_plan", L))
    if not ss.analysis:
        st.info(t("enter_first", L))
        return
    res = ss.analysis["result"]
    prof = ss.profile
    st.caption(t("plan_intro", L))
    if prof.get("illustrative"):
        st.markdown(ui.callout(t("example_warning", L), L), unsafe_allow_html=True)
    for _c, _en, _kn in res.notes:
        st.info(engine.condition_note(_c, L))
    if res.unaddressed:
        st.markdown(ui.callout(t("unaddressed", L) + " " + ", ".join(engine.condition_label(c, L)
                                                                    for c in res.unaddressed), L),
                    unsafe_allow_html=True)

    # D-26: a limitation the farmer's declared constraint cannot address is stated,
    # never silently dropped from the plan.
    if res.constrained:
        items = []
        for entry in res.constrained:
            label = engine.condition_label(entry["condition"], L)
            blocked = ", ".join(engine.practice_name(kb, p, L) for p in entry["excluded"])
            if entry["remaining"]:
                left = ", ".join(engine.practice_name(kb, p, L) for p in entry["remaining"])
                items.append(f"**{label}**: {t('constrained_partial', L)} {left}. "
                             f"{t('constrained_excluded', L)} {blocked}.")
            else:
                items.append(f"**{label}**: {t('constrained_none', L)} {t('constrained_excluded', L)} {blocked}.")
        st.markdown(f"**{t('constrained_heading', L)}**")
        st.markdown(ui.callout(items, L), unsafe_allow_html=True)

    for i, rec in enumerate(res.recommendations, 1):
        name = rec.text("name", L) or rec.name_en
        label = f"{i}. {name} · {rec.priority_label_for(L)}"
        with st.expander(label, expanded=rec.priority == 1 and i <= 3):
            st.write(rec.text("summary", L) or rec.summary_en)
            st.markdown(f"**{t('addresses', L)}:** " + ", ".join(engine.condition_label(c, L) for c in rec.conditions))
            st.markdown(f"**{t('why', L)}:** " + rec.why(L))
            st.markdown(f"**{t('how', L)}:** " + (rec.text("guidance", L) or rec.guidance_en))
            st.markdown(f"**{t('evidence_strength', L)}:** "
                        + ui.grade_badge(rec.best_grade, L, full=rec.evidence_label_for(L)),
                        unsafe_allow_html=True)
            st.caption(rec.evidence_label_for(L))
            st.markdown(f"**{t('applicability', L)}:** {rec.applicability_for(L)}")
            if rec.evidence:
                st.markdown(f"**{t('evidence', L)}**")
                if L != lang_mod.DEFAULT:
                    st.caption(t("details_english", L))
                _link = t("col_link", L)
                st.dataframe(pd.DataFrame([{
                    t("col_study", L): e["study_id"], t("col_grade", L): e["grade"],
                    t("col_scope", L): _scope(e["scope"], L), t("col_finding", L): e["finding"],
                    t("col_where", L): e["location"], t("col_microbial", L): e["microbial_evidence"] or "—",
                    _link: e["url"] or (f"https://doi.org/{e['doi']}" if e["doi"] else "")}
                    for e in rec.evidence]), hide_index=True, use_container_width=True,
                    column_config={_link: st.column_config.LinkColumn(_link)})
            st.markdown(f"**{t('limitations', L)}**")
            for lim in rec.limitations_for(L):
                st.markdown(f"- {lim}")

    st.subheader(t("standing_limits", L))
    st.markdown(ui.callout(list(res.standing_limits_for(L)), L), unsafe_allow_html=True)
    st.markdown(ui.callout(t("consult", L), L, kind="note"), unsafe_allow_html=True)

    profile = dict(district=prof["district"], crop_name=crop_label(kb, prof["crop_id"], "en"),
                   crop_name_kn=crop_label(kb, prof["crop_id"], "kn"),
                   farming_system=t(prof["farming_system"], "en"), illustrative=prof.get("illustrative"))
    png = charts.to_png(charts.soil_status_chart(ss.analysis["classified"], kb.ranges, soil.SEVERITY))
    c1, c2 = st.columns(2)
    c1.download_button(t("download_pdf", L), report.build_pdf(profile, ss.analysis["classified"], res, png),
                       file_name="soilsense_report.pdf", mime="application/pdf")
    c2.download_button(t("download_html", L), report.build_html(profile, ss.analysis["classified"], res, png),
                       file_name="soilsense_report.html", mime="text/html")


def page_practices(ss, kb):
    L = ss.lang
    st.header(t("nav_practices", L))
    st.caption(t("practices_intro", L))
    cats = sorted(kb.practices.category.unique())
    cat = st.selectbox(t("category", L), ["all"] + cats,
                       format_func=lambda c: t("all", L) if c == "all" else c.replace("_", " ").title())
    for pid, p in kb.practices.iterrows():
        if cat != "all" and p.category != cat:
            continue
        with st.expander(lang_mod.field(p, "name", L)):
            st.write(lang_mod.field(p, "summary", L))
            st.markdown(f"**{t('mechanism', L)}:** {lang_mod.field(p, 'mechanism', L)}")
            st.markdown(f"**{t('how', L)}:** {lang_mod.field(p, 'guidance', L)}")
            st.markdown(f"**{t('cautions', L)}:** {lang_mod.field(p, 'cautions', L)}")
            orgs = kb.functions[kb.functions.practice_id == pid].merge(kb.microbes, on="microbe_id")
            if len(orgs):
                st.markdown(f"**{t('organisms', L)}:** " + ", ".join(f"*{n}*" for n in orgs.name))
            ev = engine.evidence_for(kb, pid)
            if ev:
                st.dataframe(pd.DataFrame([{t("col_study", L): e["study_id"], t("col_grade", L): e["grade"],
                                            t("col_scope", L): _scope(e["scope"], L),
                                            t("col_finding", L): e["finding"], t("col_context", L): e["context"]}
                                           for e in ev]),
                             hide_index=True, use_container_width=True)
            else:
                st.caption(lang_mod.pick(engine.GRADE_LABEL[None], L))


def _scope(value, lang):
    """'direct' / 'indirect' in the interface language; anything else as stored."""
    return t(f"scope_{value}", lang) if value in ("direct", "indirect") else value


def _p(value: float) -> str:
    """A permutation p-value for farmers: two decimals, or the floor of 999 permutations."""
    return "0.001" if value <= 0.001 else f"{value:.2f}"


def show_prjeb88143(r, L):
    """Headline 16S results of the natural-farming trial, every number read from results/16S/."""
    st.markdown(f"#### {t('prj_title', L)}")
    st.write(t("prj_intro", L).format(n=r.n_soils, depth=f"{r.depth:,}"))
    st.markdown(f"1. {t('prj_dose', L).format(mp=_p(r.mulch_p), gp=_p(r.ghan_p))}\n"
                f"2. {t('prj_system', L).format(sp=_p(r.system_p))}\n"
                f"3. {t('prj_inputs', L).format(nat=f'{100 * r.natural_input_share:.1f}', conv=f'{100 * r.conventional_input_share:.1f}')}")
    st.info(t("prj_meaning", L), icon="🌾")
    if r.figure is not None:
        # A tall, narrow figure: capped width keeps it a readable column on a computer and fills a phone.
        st.image(str(r.figure), caption=t("prj_figure_caption", L), width=460)
    st.markdown(f"[{t('prj_details', L)}]({prjeb88143.FINDINGS_URL})")


def page_microbes(ss, kb):
    L = ss.lang
    st.header(t("nav_microbes", L))
    st.info(t("microbes_intro", L), icon="🔬")

    # Our own result first: it is what is new, and what a reviewer comes to see.
    prj = prjeb88143.load()
    if prj is not None:
        st.subheader(t("our_analysis", L))
        show_prjeb88143(prj, L)
        st.divider()

    st.subheader(t("functional_groups", L))
    fg = kb.functions.merge(kb.microbes, on="microbe_id", how="left")
    fg["Practice"] = fg.practice_id.map(lambda x: engine.practice_name(kb, x, L) if isinstance(x, str) and x in kb.practices.index else "—")
    st.dataframe(fg[["name", "kingdom", "functional_group", "function", "Practice", "evidence_type", "crops_note"]]
                 .rename(columns={"name": t("col_organism", L), "kingdom": t("col_kingdom", L),
                                  "functional_group": t("col_group", L), "function": t("col_function", L),
                                  "Practice": t("col_practice", L), "evidence_type": t("col_evidence_type", L),
                                  "crops_note": t("col_crops", L)}),
                 hide_index=True, use_container_width=True)
    st.caption(t("amplicon_caption", L))

    st.subheader(t("studies", L))
    micro_ids = set(kb.results[kb.results.microbial_evidence.fillna("") != ""].study_id)
    s = kb.studies.loc[sorted(micro_ids)].reset_index()
    st.dataframe(s[["study_id", "title", "year", "location", "design", "evidence_grade", "accession"]],
                 hide_index=True, use_container_width=True)
    st.markdown(f"**{t('public_datasets', L)}**")
    st.dataframe(kb.datasets, hide_index=True, use_container_width=True)

    alpha_f, pcoa_f, meta_f = PROCESSED / "alpha_diversity.csv", PROCESSED / "pcoa.csv", PROCESSED / "metadata.csv"
    if not (alpha_f.exists() and meta_f.exists()):
        if prj is None:
            st.subheader(t("our_analysis", L))
            st.caption(t("no_analysis", L))
        return
    meta = pd.read_csv(meta_f, index_col=0)          # written by bioinformatics/05_diversity.py
    groups = meta["group"].astype(str)
    alpha = pd.read_csv(alpha_f, index_col=0)
    summ = (PROCESSED / "summary.txt")
    if summ.exists():
        st.code(summ.read_text(), language=None)
    st.pyplot(charts.alpha_boxplot(alpha, groups, "shannon", "Shannon diversity by group"))
    if pcoa_f.exists():
        pc = pd.read_csv(pcoa_f, index_col=0)
        expl = pd.read_csv(PROCESSED / "pcoa_explained.csv")["explained"].to_numpy()
        st.pyplot(charts.pcoa_scatter(pc, expl, groups, "Bray–Curtis PCoA"))
    rel_f = PROCESSED / "phylum_relative.csv"
    if rel_f.exists():
        st.pyplot(charts.taxa_bar(pd.read_csv(rel_f, index_col=0), groups, title="Top phyla"))
    da_f = PROCESSED / "differential_taxa.csv"
    if da_f.exists():
        st.markdown(t("differential_taxa", L))
        st.dataframe(pd.read_csv(da_f).head(20), hide_index=True, use_container_width=True)


def page_data(ss, kb):
    L = ss.lang
    st.header(t("nav_data", L))
    st.markdown(f"**{t('evidence_grades', L)}**")
    st.dataframe(pd.DataFrame([{t("col_grade", L): g or "—", t("col_meaning", L): lang_mod.pick(v, L)}
                               for g, v in engine.GRADE_LABEL.items()]),
                 hide_index=True, use_container_width=True)
    st.markdown(f"**{t('reference_ranges', L)}**")
    st.dataframe(kb.ranges, hide_index=True, use_container_width=True)
    st.markdown(f"**{t('all_studies', L)}**")
    st.dataframe(kb.studies.reset_index()[["study_id", "citation", "title", "year", "journal", "doi", "pmid",
                                           "location", "in_karnataka", "evidence_grade", "metadata_verified"]],
                 hide_index=True, use_container_width=True)
    con = get_db()
    n = con.execute("SELECT COUNT(*) FROM soil_samples WHERE source='welllabs'").fetchone()[0]
    st.markdown(f"**{t('welllabs_heading', L)}**")
    if n:
        df = db.query(con, "SELECT district, COUNT(*) n, ROUND(AVG(oc),2) mean_oc, ROUND(AVG(ph),2) mean_ph "
                           "FROM soil_samples WHERE source='welllabs' GROUP BY district")
        st.dataframe(df, hide_index=True)
    else:
        st.caption(t("welllabs_missing", L))
    st.markdown(f"**{t('reproduce', L)}**")
    tree = f"{REPO_URL}/blob/main"
    st.markdown("\n".join([
        f"- [Source code and tests]({REPO_URL})",
        f"- [16S findings and limits]({tree}/analysis/PRJEB88143/FINDINGS.md)",
        f"- [Every DADA2 parameter, with its reason]({tree}/analysis/PRJEB88143/parameters.md)",
        f"- [Statistics script]({tree}/analysis/PRJEB88143/stats_16S.py)",
        f"- [Decision log]({tree}/DECISIONS.md)",
    ]))
    st.caption(t("engine_caption", L).format(v=engine.ENGINE_VERSION))


RENDER = {"nav_home": page_home, "nav_soil": page_soil, "nav_plan": page_plan,
          "nav_practices": page_practices, "nav_microbes": page_microbes, "nav_data": page_data}


def nav(ss):
    """Journey across the top: Home, then the two farmer steps; research pages on a quieter row."""
    L = ss.lang
    steps = [("nav_home", t("nav_home", L)), ("nav_soil", "① " + t("nav_soil", L)),
             ("nav_plan", "② " + t("nav_plan", L))]
    for col, (key, label) in zip(st.columns(len(steps)), steps):
        if col.button(label, key=f"go_{key}", use_container_width=True,
                      type="primary" if ss.page == key else "secondary"):
            ss.page = key
            st.rerun()
    research = [("nav_practices", t("nav_practices", L)), ("nav_microbes", t("nav_microbes", L)),
                ("nav_data", t("nav_data", L))]
    st.caption(t("research", L))
    for col, (key, label) in zip(st.columns(len(research)), research):
        if col.button(label, key=f"go_{key}", use_container_width=True,
                      type="primary" if ss.page == key else "secondary"):
            ss.page = key
            st.rerun()


def main():
    ss = state()
    kb = get_kb()
    st.markdown(ui.CSS, unsafe_allow_html=True)
    codes = lang_mod.enabled()
    if ss.lang not in codes:
        ss.lang = lang_mod.DEFAULT
    left, right = st.columns([3, 2])
    left.markdown(ui.brand(t("tagline", ss.lang)), unsafe_allow_html=True)
    # The label names every language at once and the widget has a fixed key: a label taken from
    # ss.lang was one click behind the choice (it showed ಭಾಷೆ after switching to English).
    label = " · ".join(lang_mod.pick(i18n.STRINGS["language"], c) for c in codes)
    ss.lang = right.radio(label, codes, index=codes.index(ss.lang),
                          format_func=lambda c: lang_mod.LANGUAGES[c]["native_name"],
                          horizontal=True, key="language_choice")
    st.markdown(ui.strip(), unsafe_allow_html=True)
    nav(ss)
    if not lang_mod.is_reviewed(ss.lang):
        st.caption(t("draft_caption", ss.lang))
    RENDER[ss.page](ss, kb)
    st.markdown(ui.footer(__version__, REPO_URL, SITE_URL, t("footer", ss.lang).format(v=__version__)
                          .split(" · v")[0]), unsafe_allow_html=True)


if __name__ == "__main__":
    main()
