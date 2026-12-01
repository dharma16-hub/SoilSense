"""A database built by an older version must upgrade in place (the app reuses
data/soilsense.db between runs; tests normally start from an empty file)."""
import sqlite3

from soilsense import db


def _old_database(path):
    con = sqlite3.connect(path)
    con.executescript("""
        CREATE TABLE farmers (
            farmer_id TEXT PRIMARY KEY, created_at TEXT,
            preferred_language TEXT NOT NULL DEFAULT 'kn'
                CHECK (preferred_language IN ('en','kn')));
        CREATE TABLE reference_ranges (parameter TEXT, label_en TEXT, label_kn TEXT);
    """)
    con.execute("INSERT INTO farmers VALUES ('F1', '2026-01-01', 'kn')")
    con.commit()
    con.close()


def test_old_database_gains_new_columns_and_keeps_farmers(tmp_path):
    path = tmp_path / "old.db"
    _old_database(path)
    con = db.build(path)
    try:
        cols = {r[1] for r in con.execute("PRAGMA table_info(reference_ranges)")}
        assert "label_ta" in cols
        assert con.execute("SELECT preferred_language FROM farmers WHERE farmer_id='F1'").fetchone()[0] == "kn"
        con.execute("UPDATE farmers SET preferred_language='ta' WHERE farmer_id='F1'")   # old CHECK would reject
        fk = con.execute("SELECT sql FROM sqlite_master WHERE name='soil_samples'").fetchone()[0]
        assert "farmers_old" not in fk
    finally:
        con.close()


def test_building_twice_is_harmless(tmp_path):
    path = tmp_path / "t.db"
    db.build(path).close()
    con = db.build(path)
    try:
        assert con.execute("SELECT COUNT(*) FROM farming_practices").fetchone()[0] == 18
    finally:
        con.close()
