"""District reference distributions curated from published surveys (D-31).

Every figure a farmer or a proposal reader sees here must trace to a citation.
These tests enforce that rather than trusting curation discipline.
"""
import pandas as pd
import pytest

from soilsense import db


@pytest.fixture(scope="module")
def con(tmp_path_factory):
    return db.build(tmp_path_factory.mktemp("districts") / "soilsense.db")


def rows(con):
    return db.table(con, "district_profiles")


def test_the_table_is_populated(con):
    assert len(rows(con)) > 0


def test_every_row_cites_a_study_that_exists(con):
    orphans = db.query(con,
        "SELECT d.district, d.parameter, d.source_id FROM district_profiles d "
        "LEFT JOIN research_studies s ON s.study_id = d.source_id WHERE s.study_id IS NULL")
    assert orphans.empty, f"district figures with no source: {orphans.to_dict('records')}"


def test_parameters_match_the_soil_parameters_the_app_collects(con):
    known = set(db.SOIL_PARAMS)
    found = set(rows(con)["parameter"])
    assert found <= known, f"unknown parameters: {sorted(found - known)}"


# db.table() reads through pandas, so a SQL NULL in a numeric column arrives as
# NaN rather than None. `x is not None` lets NaN through and `not nan` is False,
# so every absence check below goes through pd.notna.

def test_every_row_records_how_many_samples_it_rests_on(con):
    missing = [f"{r['district']}/{r['parameter']}" for r in rows(con).to_dict("records")
               if not pd.notna(r["n_samples"]) or float(r["n_samples"]) <= 0]
    assert not missing, f"rows without a sample count: {missing}"


def test_class_percentages_are_plausible(con):
    for r in rows(con).to_dict("records"):
        pcts = [r[k] for k in ("pct_low", "pct_medium", "pct_high") if pd.notna(r[k])]
        if not pcts:
            continue  # reported only as a range, e.g. EC (100% non-saline)
        total = sum(float(p) for p in pcts)
        assert 95 <= total <= 105, (
            f"{r['district']} {r['parameter']}: class percentages sum to {total}")


def test_a_partially_classified_row_is_not_silently_accepted(con):
    # Either all three class percentages are present or none are. One or two
    # means a curation slip, which the sum check above would miss.
    for r in rows(con).to_dict("records"):
        present = sum(1 for k in ("pct_low", "pct_medium", "pct_high") if pd.notna(r[k]))
        assert present in (0, 3), (
            f"{r['district']} {r['parameter']}: {present} of 3 class percentages filled")


def test_the_mean_lies_inside_the_reported_range(con):
    for r in rows(con).to_dict("records"):
        if not all(pd.notna(r[k]) for k in ("value_min", "value_mean", "value_max")):
            continue
        assert float(r["value_min"]) <= float(r["value_mean"]) <= float(r["value_max"]), (
            f"{r['district']} {r['parameter']}: mean outside its own range")


def test_unverified_sources_are_flagged_rather_than_hidden(con):
    # D-09: bibliographic data not yet confirmed is labelled, not quietly used.
    unverified = db.query(con,
        "SELECT DISTINCT s.study_id, s.metadata_verified FROM district_profiles d "
        "JOIN research_studies s ON s.study_id = d.source_id WHERE s.metadata_verified = '0'")
    for r in unverified.to_dict("records"):
        notes = db.query(con, "SELECT notes FROM research_studies WHERE study_id = ?",
                         (r["study_id"],)).iloc[0]["notes"]
        assert "VERIFICATION PENDING" in (notes or "").upper(), (
            f"{r['study_id']} is unverified but its notes do not say so")
