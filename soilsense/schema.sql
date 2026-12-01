-- SoilSense Bio database schema.
-- Written in portable SQL: runs on SQLite (MVP) and PostgreSQL (production)
-- without changes, apart from swapping TEXT timestamps for TIMESTAMPTZ if desired.

CREATE TABLE IF NOT EXISTS farmers (
    farmer_id          TEXT PRIMARY KEY,          -- random UUID; no name/phone stored
    -- Must list every code in soilsense.lang.LANGUAGES. tests/test_pathway.py
    -- asserts the two agree, so adding a language cannot silently break saves (D-29).
    preferred_language TEXT NOT NULL DEFAULT 'en'
        CHECK (preferred_language IN ('en','kn','ta')),
    district           TEXT,
    created_at         TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS soil_samples (
    sample_id     TEXT PRIMARY KEY,
    farmer_id     TEXT REFERENCES farmers(farmer_id),
    source        TEXT NOT NULL,                   -- 'farmer_entry' | 'welllabs' | ...
    source_record TEXT,                            -- original ID in source dataset (provenance)
    district      TEXT,
    village       TEXT,
    field_id      TEXT,
    sampled_on    TEXT,
    ph REAL, ec REAL, oc REAL,                     -- pH units, dS/m, %
    n REAL, p REAL, k REAL,                        -- kg/ha (available)
    s REAL, zn REAL, fe REAL, mn REAL, cu REAL, b REAL,  -- mg/kg
    crop_id       TEXT,
    farming_system TEXT,
    created_at    TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_soil_district ON soil_samples(district);
CREATE INDEX IF NOT EXISTS idx_soil_source ON soil_samples(source);

CREATE TABLE IF NOT EXISTS reference_ranges (
    parameter TEXT NOT NULL, unit TEXT NOT NULL, class TEXT NOT NULL,
    min REAL NOT NULL, max REAL NOT NULL,
    label_en TEXT NOT NULL, label_kn TEXT NOT NULL, label_ta TEXT,
    source_id TEXT NOT NULL,
    PRIMARY KEY (parameter, class)
);

CREATE TABLE IF NOT EXISTS crops (
    crop_id TEXT PRIMARY KEY, name_en TEXT NOT NULL, name_kn TEXT NOT NULL, name_ta TEXT,
    crop_type TEXT NOT NULL, is_legume INTEGER NOT NULL, seasons TEXT
);

CREATE TABLE IF NOT EXISTS microbes (
    microbe_id TEXT PRIMARY KEY, name TEXT NOT NULL, rank TEXT, kingdom TEXT,
    functional_group TEXT, name_kn TEXT, notes TEXT
);

CREATE TABLE IF NOT EXISTS research_studies (
    study_id TEXT PRIMARY KEY, citation TEXT, title TEXT NOT NULL, year INTEGER,
    journal TEXT, doi TEXT, pmid TEXT, accession TEXT, url TEXT,
    location TEXT, in_karnataka INTEGER NOT NULL DEFAULT 0,
    design TEXT, evidence_grade TEXT NOT NULL,
    crops TEXT, metadata_verified INTEGER NOT NULL DEFAULT 0, notes TEXT
);

CREATE TABLE IF NOT EXISTS farming_practices (
    practice_id TEXT PRIMARY KEY, name_en TEXT NOT NULL, name_kn TEXT NOT NULL, name_ta TEXT,
    category TEXT, applies_to TEXT NOT NULL, is_biological INTEGER NOT NULL,
    -- 1 = the practice depends on a synthetic input, so it is unavailable to a
    -- farmer who has declared the no-synthetic-inputs constraint (D-24).
    -- Lime, gypsum and rock phosphate are mineral amendments permitted under
    -- most organic standards, so they stay 0 (D-07).
    requires_synthetic INTEGER NOT NULL DEFAULT 0,
    summary_en TEXT, summary_kn TEXT, summary_ta TEXT,
    mechanism_en TEXT, mechanism_kn TEXT, mechanism_ta TEXT,
    guidance_en TEXT, guidance_kn TEXT, guidance_ta TEXT,
    cautions_en TEXT, cautions_kn TEXT, cautions_ta TEXT
);

CREATE TABLE IF NOT EXISTS microbial_functions (
    function_id TEXT PRIMARY KEY,
    microbe_id TEXT NOT NULL REFERENCES microbes(microbe_id),
    function TEXT NOT NULL,
    practice_id TEXT REFERENCES farming_practices(practice_id),
    evidence_type TEXT NOT NULL,
    source TEXT REFERENCES research_studies(study_id),
    crops_note TEXT
);

CREATE TABLE IF NOT EXISTS practice_conditions (       -- the rule table
    practice_id TEXT NOT NULL REFERENCES farming_practices(practice_id),
    condition TEXT NOT NULL,
    priority INTEGER NOT NULL,                         -- 1 primary, 2 supporting, 3 exploratory
    rationale_en TEXT, rationale_kn TEXT, rationale_ta TEXT,
    PRIMARY KEY (practice_id, condition)
);

CREATE TABLE IF NOT EXISTS study_results (
    result_id TEXT PRIMARY KEY,
    study_id TEXT NOT NULL REFERENCES research_studies(study_id),
    practice_id TEXT NOT NULL REFERENCES farming_practices(practice_id),
    treatment TEXT, comparison TEXT, outcome TEXT,
    direction TEXT CHECK (direction IN ('positive','negative','mixed','none')),
    evidence_scope TEXT NOT NULL DEFAULT 'direct' CHECK (evidence_scope IN ('direct','indirect')),
    microbial_evidence TEXT, finding TEXT, context TEXT
);

CREATE TABLE IF NOT EXISTS sequencing_datasets (
    accession TEXT PRIMARY KEY, archive TEXT, marker TEXT,
    linked_study_id TEXT REFERENCES research_studies(study_id),
    description TEXT, status TEXT, notes TEXT
);

-- District reference distributions, curated from published soil fertility surveys
-- rather than a raw sample dataset. Every row carries the study it came from, so
-- any figure shown to a farmer or quoted in a proposal can be traced to a citation.
CREATE TABLE IF NOT EXISTS district_profiles (
    district TEXT NOT NULL,
    state TEXT NOT NULL,
    parameter TEXT NOT NULL,
    unit TEXT NOT NULL,
    n_samples INTEGER,
    value_min REAL, value_max REAL, value_mean REAL,
    pct_low REAL, pct_medium REAL, pct_high REAL,
    rating TEXT,
    source_id TEXT NOT NULL REFERENCES research_studies(study_id),
    notes TEXT,
    PRIMARY KEY (district, parameter)
);

CREATE TABLE IF NOT EXISTS recommendations (
    recommendation_id TEXT PRIMARY KEY,
    sample_id TEXT NOT NULL REFERENCES soil_samples(sample_id),
    practice_id TEXT NOT NULL REFERENCES farming_practices(practice_id),
    conditions TEXT NOT NULL,          -- ';'-joined condition codes
    evidence_result_ids TEXT,          -- ';'-joined study_results IDs
    best_grade TEXT,
    engine_version TEXT NOT NULL,
    generated_at TEXT NOT NULL
);
