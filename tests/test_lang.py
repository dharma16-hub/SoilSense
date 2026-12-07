"""Language layer: adding a language must be a data change, not a code change.

These tests exist to stop a future edit from quietly reintroducing the
assumption that there are exactly two languages (D-29).
"""
import pytest

from soilsense import engine, i18n, lang


# ---------------------------------------------------------------- registry

def test_english_is_always_available_and_first():
    assert lang.DEFAULT == "en"
    assert lang.enabled()[0] == "en"


def test_every_registered_language_declares_its_metadata():
    for code, meta in lang.LANGUAGES.items():
        assert meta["english_name"] and meta["native_name"]
        assert isinstance(meta["enabled"], bool)
        assert isinstance(meta["reviewed"], bool)


def test_only_english_is_marked_reviewed():
    # Kannada and Tamil are first-draft translations (D-20). If this test
    # fails, either a native-speaking agronomist has reviewed one of them and
    # the flag is correct, or the flag was flipped without the review.
    assert lang.is_reviewed("en")
    assert not lang.is_reviewed("kn")
    assert not lang.is_reviewed("ta")


def test_unknown_language_falls_back_rather_than_raising():
    assert lang.normalise("zz") == "en"
    assert lang.normalise(None) == "en"


# ---------------------------------------------------------------- pick()

def test_pick_reads_the_legacy_two_tuple():
    assert lang.pick(("Strong", "ಬಲವಾದ"), "en") == "Strong"
    assert lang.pick(("Strong", "ಬಲವಾದ"), "kn") == "ಬಲವಾದ"


def test_pick_falls_back_to_english_for_a_language_the_tuple_lacks():
    assert lang.pick(("Strong", "ಬಲವಾದ"), "ta") == "Strong"


def test_pick_reads_a_dict_and_so_supports_any_number_of_languages():
    value = {"en": "Strong", "kn": "ಬಲವಾದ", "ta": "வலிமையான"}
    assert lang.pick(value, "ta") == "வலிமையான"
    assert lang.pick(value, "kn") == "ಬಲವಾದ"
    assert lang.pick(value, "zz") == "Strong"


def test_pick_treats_blank_as_missing():
    assert lang.pick({"en": "Strong", "ta": ""}, "ta") == "Strong"


def test_pick_handles_none_and_plain_strings():
    assert lang.pick(None, "en") == ""
    assert lang.pick("Strong", "kn") == "Strong"


# ---------------------------------------------------------------- field()

ROW = {"name_en": "Mulching", "name_kn": "ಮುಚ್ಚಿಗೆ", "name_ta": "மூடாக்கு",
       "summary_en": "Cover the soil", "summary_kn": "ಮಣ್ಣು ಮುಚ್ಚಿ"}


def test_field_reads_the_requested_language_column():
    assert lang.field(ROW, "name", "ta") == "மூடாக்கு"


def test_field_falls_back_when_the_column_is_absent():
    assert lang.field(ROW, "summary", "ta") == "Cover the soil"


def test_field_returns_empty_for_an_unknown_base():
    assert lang.field(ROW, "nonexistent", "en") == ""


def test_available_for_reports_only_languages_with_text():
    assert set(lang.available_for(ROW, "name")) == {"en", "kn", "ta"}
    assert set(lang.available_for(ROW, "summary")) == {"en", "kn"}


def test_texts_for_collects_every_field_and_language():
    texts = lang.texts_for(ROW, ("name", "summary"))
    assert texts["name"]["ta"] == "மூடாக்கு"
    assert "ta" not in texts["summary"]


# ---------------------------------------------------------------- i18n

def test_interface_strings_resolve_in_both_enabled_languages():
    for code in lang.enabled():
        assert i18n.t("nav_home", code)


def test_a_key_without_tamil_falls_back_to_english():
    # Every shipped key now has Tamil, so exercise the fallback with a key that
    # deliberately lacks it. A partially translated table must degrade, not break.
    i18n.STRINGS["_test_en_only"] = {"en": "Only English"}
    try:
        assert i18n.t("_test_en_only", "ta") == "Only English"
        assert i18n.t("_test_en_only", "kn") == "Only English"
    finally:
        del i18n.STRINGS["_test_en_only"]


def test_every_interface_string_exists_in_every_enabled_language():
    missing = []
    for key in i18n.STRINGS:
        for lc in lang.enabled():
            if lc == "en":
                continue
            if i18n.t(key, lc) == i18n.t(key, "en"):
                missing.append(f"{key}/{lc}")
    # App title and brand-like strings may legitimately match; anything else is a gap.
    assert not missing, f"untranslated interface strings: {missing}"


def test_the_tamil_block_covers_the_navigation(): 
    for key in ("nav_home", "nav_soil", "nav_plan", "nav_practices",
                "nav_microbes", "nav_data", "language"):
        assert i18n.t(key, "ta") != i18n.t(key, "en"), f"{key} has no Tamil"


def test_tamil_is_enabled_but_not_marked_reviewed():
    # Drafted without a Tamil-reading reviewer. If `reviewed` is ever flipped,
    # it must be because a person reviewed it (D-20, D-32).
    assert "ta" in lang.enabled()
    assert not lang.is_reviewed("ta")


def test_a_dict_entry_in_strings_works_alongside_legacy_tuples():
    i18n.STRINGS["_test_key"] = {"en": "Home", "ta": "முகப்பு"}
    try:
        assert i18n.t("_test_key", "ta") == "முகப்பு"
        assert i18n.t("_test_key", "kn") == "Home"
    finally:
        del i18n.STRINGS["_test_key"]


# ---------------------------------------------------------------- engine

def test_grade_and_priority_labels_resolve_for_every_grade():
    for grade in list(engine.GRADE_RANK) + [None]:
        for code in lang.enabled():
            assert lang.pick(engine.GRADE_LABEL[grade], code)


def test_indirect_evidence_label_never_reads_as_strong():
    # D-05: indirect evidence must not be presented as strong, in any language.
    for code in lang.enabled():
        assert "strong" not in lang.pick(engine.GRADE_LABEL["I"], code).lower()


def test_condition_labels_exist_in_every_enabled_language():
    from soilsense.soil import CONDITION_LABELS
    for code in CONDITION_LABELS:
        for lc in lang.enabled():
            label = engine.condition_label(code, lc)
            assert label and label != code, f"{code} has no label in {lc}"


def test_condition_labels_are_actually_translated_not_just_falling_back():
    # A real translation, not English served through the fallback.
    for code in ("OC_LOW", "ZN_DEF", "B_DEF"):
        assert engine.condition_label(code, "ta") != engine.condition_label(code, "en")
        assert engine.condition_label(code, "kn") != engine.condition_label(code, "en")


def test_parameter_names_exist_in_every_enabled_language():
    from soilsense import soil
    for key in soil.PARAM_META:
        for lc in lang.enabled():
            assert soil.param_name(key, lc), f"{key} has no name in {lc}"


def test_condition_notes_survive_being_promoted_to_dicts():
    # Regression: engine built notes with (c, *CONDITION_NOTES[c]). Splatting a
    # dict yields its KEYS, so the farmer would have seen "en" and "kn".
    note = engine.condition_note("P_HIGH", "en")
    assert note not in ("en", "kn", "ta")
    assert len(note) > 20


def test_condition_label_returns_the_code_when_unknown():
    assert engine.condition_label("NOT_A_CONDITION", "en") == "NOT_A_CONDITION"


# ------------------------------------------------- pass 2: seed data in Tamil

import csv as _csv
from pathlib import Path as _Path

_SEED = _Path(__file__).resolve().parent.parent / "data" / "seed"


def _rows(name):
    with open(_SEED / f"{name}.csv", encoding="utf-8") as f:
        return list(_csv.DictReader(f))


@pytest.mark.parametrize("table,cols", [
    ("farming_practices", ("name", "summary")),
    ("reference_ranges", ("label",)),
    ("crops", ("name",)),
])
def test_seed_tables_carry_tamil(table, cols):
    gaps = [f"{r.get('practice_id') or r.get('crop_id') or r.get('parameter')}.{c}_ta"
            for r in _rows(table) for c in cols if not r.get(f"{c}_ta", "").strip()]
    assert not gaps, f"{table}: missing Tamil for {gaps}"


def test_status_words_come_out_in_tamil(tmp_path):
    # tmp_path, not TemporaryDirectory: Windows cannot delete a folder holding a
    # still-open SQLite file, so the connection is closed and pytest owns cleanup.
    from soilsense import db, soil
    con = db.build(tmp_path / "t.db")
    try:
        ranges = db.table(con, "reference_ranges")
    finally:
        con.close()
    res = soil.classify({"zn": 0.3, "oc": 0.3}, ranges)
    assert res["zn"].label("ta") == "பற்றாக்குறை"
    assert res["zn"].label("kn") and res["zn"].label("kn") != res["zn"].label("en")
    assert res["oc"].label("ta") == "குறைவு"


# ------------------------------------------- pass 3: guidance, rules, generated text

@pytest.mark.parametrize("table,cols,key", [
    ("farming_practices", ("mechanism", "guidance", "cautions"), "practice_id"),
    ("practice_conditions", ("rationale",), "condition"),
])
@pytest.mark.parametrize("lc", ["kn", "ta"])
def test_every_farmer_facing_text_column_is_translated(table, cols, key, lc):
    gaps = [f"{r['practice_id']}/{r[key]}.{c}_{lc}" for r in _rows(table) for c in cols
            if not r.get(f"{c}_{lc}", "").strip() or r[f"{c}_{lc}"] == r[f"{c}_en"]]
    assert not gaps, f"{table}: untranslated {gaps}"


def test_translated_guidance_adds_no_dose_numbers():
    # The English dose test (test_core) must hold in every language: a number
    # with a unit in a translation is a dose the English never gave.
    import re
    pat = re.compile(r"\d+(\.\d+)?\s*(t|kg|g|l|ml)\s*(/|per)?\s*(ha|acre)?\b", re.I)
    for r in _rows("farming_practices"):
        for lc in ("kn", "ta"):
            assert not pat.search(r[f"guidance_{lc}"]), (r["practice_id"], lc)


@pytest.fixture(scope="module")
def _kb(tmp_path_factory):
    from soilsense import db
    con = db.build(tmp_path_factory.mktemp("p3") / "t.db")
    try:
        return engine.KnowledgeBase(con)
    finally:
        con.close()


@pytest.mark.parametrize("lc", ["kn", "ta"])
def test_a_plan_reads_in_the_chosen_language(_kb, lc):
    res = engine.recommend(_kb, ["OC_LOW", "N_LOW", "ZN_DEF"], system="organic")
    for rec in res.recommendations:
        assert rec.why(lc) and rec.why(lc) != rec.why("en"), rec.practice_id
        assert rec.applicability_for(lc) != rec.applicability_for("en"), rec.practice_id
        assert rec.text("mechanism", lc) and rec.text("mechanism", lc) != rec.text("mechanism", "en")
        lims = rec.limitations_for(lc)
        assert len(lims) == len(rec.limitations)
        if rec.cautions_en:
            assert lims[0] == rec.text("cautions", lc) != rec.cautions_en
    limits = res.standing_limits_for(lc)
    assert len(limits) == len(res.standing_limits)
    assert all(a != b for a, b in zip(limits, res.standing_limits))
    assert any("20%" in s for s in limits)        # the yield trade-off survives translation


def test_english_engine_output_is_unchanged_by_pass_3(_kb):
    res = engine.recommend(_kb, ["OC_LOW", "P_LOW"])
    for rec in res.recommendations:
        assert rec.applicability == rec.applicability_for("en")
        assert rec.limitations == rec.limitations_for("en")
        assert rec.why("en") == " ".join(dict.fromkeys(rec.rationales_en))
    assert res.standing_limits == res.standing_limits_for("en") == engine.STANDING_LIMITS


def test_unverified_flag_keeps_the_study_id_in_every_language():
    rec = engine.Recommendation("X", "x", "x", "c", 1, [], [], [], "", "", "", "", "")
    rec.limitation_parts = [("unverified", "S099")]
    for lc in ("en", "kn", "ta"):
        assert rec.limitations_for(lc)[0].startswith("S099:")


def test_footer_shows_the_package_version_in_every_language():
    from soilsense import __version__
    for lc in lang.enabled():
        assert f"v{__version__}" in i18n.t("footer", lc).format(v=__version__)


def test_tamil_uses_one_term_for_organic_carbon_and_copper():
    # Drafts must not mix synonyms a reader could take for different things.
    from soilsense import soil as _soil
    assert _soil.param_name("oc", "ta") == "அங்கக கரிமம்"
    rows = _rows("farming_practices") + _rows("practice_conditions")
    text = " ".join(v for r in rows for k, v in r.items() if k.endswith("_ta"))
    assert "கரிமக் கரிமம்" not in text and "தாமிரம்" not in text
