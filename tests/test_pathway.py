"""The natural farming pathway: D-24, D-25, D-26, D-28.

The case these tests exist for: five micronutrient deficiencies
(B, Fe, Mn, Cu, S) are covered by exactly one practice, MICRONUTRIENT_SHC.
Exclude it for a farmer using no synthetic inputs and the plan would come back
empty with no explanation. D-26 says the gap must be named instead.
"""
import re

import pytest

from soilsense import db, engine, lang


@pytest.fixture(scope="module")
def kb(tmp_path_factory):
    con = db.build(tmp_path_factory.mktemp("pathway") / "soilsense.db")
    return engine.KnowledgeBase(con)


def ids(result):
    return {r.practice_id for r in result.recommendations}


def constrained_for(result, condition):
    for entry in result.constrained:
        if entry["condition"] == condition:
            return entry
    return None


# ------------------------------------------------- D-24: the constraint applies

def test_conventional_offers_the_synthetic_option(kb):
    out = engine.recommend(kb, ["B_DEF"], system="conventional")
    assert "MICRONUTRIENT_SHC" in ids(out)


def test_organic_withholds_the_synthetic_option(kb):
    out = engine.recommend(kb, ["B_DEF"], system="organic")
    assert "MICRONUTRIENT_SHC" not in ids(out)


def test_transition_withholds_nothing(kb):
    # A farmer mid-conversion may still use synthetic inputs (D-24).
    out = engine.recommend(kb, ["B_DEF"], system="transition")
    assert "MICRONUTRIENT_SHC" in ids(out)


def test_an_unrecognised_system_falls_back_to_conventional(kb):
    out = engine.recommend(kb, ["B_DEF"], system="biodynamic-moon-phase")
    assert out.system == "conventional"
    assert "MICRONUTRIENT_SHC" in ids(out)


def test_default_system_is_conventional(kb):
    assert engine.recommend(kb, ["B_DEF"]).system == "conventional"


# ------------------------------------------------- D-26: name the gap

@pytest.mark.parametrize("condition", ["B_DEF", "FE_DEF", "MN_DEF", "CU_DEF", "S_DEF"])
def test_a_deficiency_with_no_organic_option_is_reported_not_dropped(kb, condition):
    """The failure this whole pathway exists to prevent."""
    out = engine.recommend(kb, [condition], system="organic")
    entry = constrained_for(out, condition)
    assert entry is not None, f"{condition} vanished from the plan under the constraint"
    assert entry["excluded"] == ["MICRONUTRIENT_SHC"]
    assert entry["remaining"] == [], "expected no organic option for this deficiency"


def test_zinc_keeps_a_partial_option_and_still_reports_the_exclusion(kb):
    out = engine.recommend(kb, ["ZN_DEF"], system="organic")
    entry = constrained_for(out, "ZN_DEF")
    assert entry["excluded"] == ["MICRONUTRIENT_SHC"]
    assert entry["remaining"] == ["ZSB"]
    assert "ZSB" in ids(out)


def test_nothing_is_reported_as_constrained_under_conventional(kb):
    out = engine.recommend(kb, ["B_DEF", "ZN_DEF"], system="conventional")
    assert out.constrained == []


def test_conditions_with_organic_options_are_unaffected(kb):
    for condition in ["OC_LOW", "N_LOW", "P_LOW", "K_LOW"]:
        out = engine.recommend(kb, [condition], system="organic")
        assert out.recommendations, f"{condition} lost every option under the constraint"


# ------------------------------------------------- D-07: mineral amendments stay

def test_lime_survives_the_constraint(kb):
    # Permitted under most organic standards, so requires_synthetic must be 0.
    out = engine.recommend(kb, ["PH_STRONG_ACIDIC"], system="organic")
    assert "LIME" in ids(out)


def test_gypsum_survives_the_constraint(kb):
    out = engine.recommend(kb, ["PH_STRONG_ALKALINE"], system="organic")
    assert "GYPSUM" in ids(out)


# ------------------------------------------------- D-25: grades never softened

def test_evidence_grades_do_not_change_between_systems(kb):
    conditions = ["OC_LOW", "N_LOW", "P_LOW"]
    conv = {r.practice_id: r.best_grade
            for r in engine.recommend(kb, conditions, system="conventional").recommendations}
    org = {r.practice_id: r.best_grade
           for r in engine.recommend(kb, conditions, system="organic").recommendations}
    for pid, grade in org.items():
        assert conv[pid] == grade, f"{pid} was graded differently inside the pathway"


def test_jeevamrutha_is_never_presented_as_strong_inside_the_pathway(kb):
    out = engine.recommend(kb, ["OC_LOW", "N_LOW"], system="organic")
    for rec in out.recommendations:
        if rec.practice_id == "JEEVAMRUTHA":
            assert rec.best_grade not in ("A", "B")
            for code in lang.enabled():
                assert "strong" not in rec.evidence_label_for(code).lower()


# ------------------------------------------------- D-28: the yield trade-off

def test_the_yield_tradeoff_is_disclosed_inside_the_pathway(kb):
    out = engine.recommend(kb, ["OC_LOW"], system="organic")
    assert any("20%" in limit for limit in out.standing_limits)


def test_the_yield_tradeoff_is_not_shown_to_other_systems(kb):
    for system in ("conventional", "transition"):
        out = engine.recommend(kb, ["OC_LOW"], system=system)
        assert not any("20%" in limit for limit in out.standing_limits)


def test_standing_limits_are_not_mutated_between_calls(kb):
    before = list(engine.STANDING_LIMITS)
    engine.recommend(kb, ["OC_LOW"], system="organic")
    assert engine.STANDING_LIMITS == before


# ------------------------------------------------- D-29: schema matches registry

def test_schema_language_check_lists_every_registered_language():
    """If this fails, a language was registered but saving a farmer would break."""
    sql = db.SCHEMA.read_text(encoding="utf-8")
    match = re.search(r"preferred_language IN \(([^)]*)\)", sql)
    assert match, "the preferred_language CHECK constraint has moved or gone"
    in_schema = set(re.findall(r"'(\w+)'", match.group(1)))
    assert in_schema == set(lang.LANGUAGES), (
        f"schema.sql allows {sorted(in_schema)} but lang.LANGUAGES has "
        f"{sorted(lang.LANGUAGES)}"
    )


# ------------------------------------------------- D-26 refinements

def test_a_condition_with_a_strong_organic_option_is_not_flagged(kb):
    # Excluding INM must not make nitrogen look unaddressed when grade-A
    # primary options (biofertilisers, green manure) remain in the plan.
    out = engine.recommend(kb, ["N_LOW"], crop_id="paddy", system="organic")
    assert constrained_for(out, "N_LOW") is None


def test_remaining_options_respect_the_crop_filter(kb):
    # Rhizobium is legume-only; it must never be offered as a remaining
    # option for paddy, even though a rule links it to the condition.
    out = engine.recommend(kb, ["N_LOW", "ZN_DEF", "B_DEF"], crop_id="paddy", system="organic")
    for entry in out.constrained:
        assert "RHIZOBIUM" not in entry["remaining"]
        for pid in entry["remaining"]:
            assert pid in {r.practice_id for r in out.recommendations}
