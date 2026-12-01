"""Database layer: builds the SQLite knowledgebase from the curated seed CSVs.

The seed CSVs in data/seed/ are the source of truth (reviewable in git by the
science lead). The database is a build artefact and can be regenerated at any time.
"""
from __future__ import annotations

import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SEED_DIR = ROOT / "data" / "seed"
DEFAULT_DB = ROOT / "data" / "soilsense.db"
SCHEMA = Path(__file__).with_name("schema.sql")

# Load order respects foreign keys.
SEED_TABLES = [
    "reference_ranges",
    "crops",
    "microbes",
    "research_studies",
    "farming_practices",
    "microbial_functions",
    "practice_conditions",
    "study_results",
    "sequencing_datasets",
    "district_profiles",
]

SOIL_PARAMS = ["ph", "ec", "oc", "n", "p", "k", "s", "zn", "fe", "mn", "cu", "b"]


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect(path: Path | str = DEFAULT_DB) -> sqlite3.Connection:
    con = sqlite3.connect(str(path), check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def build(path: Path | str = DEFAULT_DB, seed_dir: Path = SEED_DIR) -> sqlite3.Connection:
    """(Re)create the knowledge tables from seed CSVs. User tables are preserved."""
    con = connect(path)
    # Saved recommendations reference practices, so FK enforcement is paused while the
    # knowledge tables are swapped; validate() then re-checks every constraint.
    con.execute("PRAGMA foreign_keys = OFF")
    # Knowledge tables are a build artefact: drop and recreate them so a database
    # made by an older version picks up new columns (CREATE TABLE IF NOT EXISTS
    # alone never adds a column to an existing table).
    for table in reversed(SEED_TABLES):
        con.execute(f"DROP TABLE IF EXISTS {table}")
    _migrate_user_tables(con)
    con.executescript(SCHEMA.read_text())
    con.execute("PRAGMA foreign_keys = OFF")
    with con:
        for table in SEED_TABLES:
            df = pd.read_csv(seed_dir / f"{table}.csv", dtype=str, keep_default_na=False)
            cols = list(df.columns)
            rows = [[None if v == "" else v for v in r] for r in df.itertuples(index=False)]
            con.executemany(
                f"INSERT INTO {table} ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                rows,
            )
    con.execute("PRAGMA foreign_keys = ON")
    validate(con)
    return con


def _migrate_user_tables(con: sqlite3.Connection) -> None:
    """Bring user tables made by an older schema up to date without losing rows.

    Only one change so far: `farmers.preferred_language` used to allow just
    'en' and 'kn', so saving a Tamil profile would fail on an old database.
    """
    row = con.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='farmers'").fetchone()
    if row is None or "'ta'" in row[0]:
        return
    old_cols = [r[1] for r in con.execute("PRAGMA table_info(farmers)")]
    # legacy_alter_table stops SQLite rewriting soil_samples' foreign key to
    # point at the renamed table.
    con.execute("PRAGMA legacy_alter_table = ON")
    con.execute("ALTER TABLE farmers RENAME TO farmers_old")
    con.execute("PRAGMA legacy_alter_table = OFF")
    con.executescript(SCHEMA.read_text())
    new_cols = {r[1] for r in con.execute("PRAGMA table_info(farmers)")}
    cols = ",".join(c for c in old_cols if c in new_cols)
    with con:
        con.execute(f"INSERT INTO farmers ({cols}) SELECT {cols} FROM farmers_old")
        con.execute("DROP TABLE farmers_old")


def validate(con: sqlite3.Connection) -> None:
    """Integrity checks that keep every farmer-facing statement traceable."""
    problems = []
    fk = con.execute("PRAGMA foreign_key_check").fetchall()
    if fk:
        problems.append(f"foreign-key violations: {[tuple(r) for r in fk]}")
    orphan_rules = con.execute(
        "SELECT pc.practice_id FROM practice_conditions pc "
        "LEFT JOIN farming_practices fp USING(practice_id) WHERE fp.practice_id IS NULL"
    ).fetchall()
    if orphan_rules:
        problems.append(f"rules reference unknown practices: {[r[0] for r in orphan_rules]}")
    bad_district_src = con.execute(
        "SELECT d.source_id FROM district_profiles d LEFT JOIN research_studies s "
        "ON s.study_id = d.source_id WHERE s.study_id IS NULL"
    ).fetchall()
    if bad_district_src:
        problems.append(f"district profiles without a source: {[r[0] for r in bad_district_src]}")
    bad_src = con.execute(
        "SELECT r.source_id FROM reference_ranges r LEFT JOIN research_studies s "
        "ON s.study_id = r.source_id WHERE s.study_id IS NULL"
    ).fetchall()
    if bad_src:
        problems.append(f"reference ranges without a source: {[r[0] for r in bad_src]}")
    if problems:
        raise ValueError("Knowledgebase validation failed: " + "; ".join(problems))


def table(con: sqlite3.Connection, name: str) -> pd.DataFrame:
    return pd.read_sql_query(f"SELECT * FROM {name}", con)


def query(con: sqlite3.Connection, sql: str, params: tuple = ()) -> pd.DataFrame:
    return pd.read_sql_query(sql, con, params=params)


# ---- user data ----------------------------------------------------------------

def create_farmer(con, language: str = "en", district: str | None = None) -> str:
    fid = str(uuid.uuid4())
    with con:
        con.execute(
            "INSERT INTO farmers (farmer_id, preferred_language, district, created_at) VALUES (?,?,?,?)",
            (fid, language, district, now_iso()),
        )
    return fid


def save_sample(con, values: dict, *, farmer_id: str | None = None, source: str = "farmer_entry",
                source_record: str | None = None, district=None, village=None, field_id=None,
                sampled_on=None, crop_id=None, farming_system=None, sample_id=None) -> str:
    sid = sample_id or str(uuid.uuid4())
    cols = ["sample_id", "farmer_id", "source", "source_record", "district", "village", "field_id",
            "sampled_on", "crop_id", "farming_system", "created_at"] + SOIL_PARAMS
    vals = [sid, farmer_id, source, source_record, district, village, field_id, sampled_on,
            crop_id, farming_system, now_iso()] + [_num(values.get(p)) for p in SOIL_PARAMS]
    with con:
        con.execute(
            f"INSERT OR REPLACE INTO soil_samples ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
            vals,
        )
    return sid


def save_recommendations(con, sample_id: str, recs, engine_version: str) -> None:
    with con:
        con.execute("DELETE FROM recommendations WHERE sample_id = ?", (sample_id,))
        for r in recs:
            con.execute(
                "INSERT INTO recommendations VALUES (?,?,?,?,?,?,?,?)",
                (str(uuid.uuid4()), sample_id, r.practice_id, ";".join(r.conditions),
                 ";".join(e["result_id"] for e in r.evidence), r.best_grade,
                 engine_version, now_iso()),
            )


def _num(v):
    if v is None or v == "":
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if f != f else f  # NaN -> None


if __name__ == "__main__":
    c = build()
    for t in SEED_TABLES:
        print(f"{t:22s} {c.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:>4} rows")
    print(f"Built {DEFAULT_DB}")
