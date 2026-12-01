"""Import and harmonise the WELL Labs Karnataka soil nutrient dataset
(503 samples · 421 fields · ~30 villages, Raichur and Chikkaballapura).

The file is downloaded manually from https://data.welllabs.org (subject to its
licence/usage conditions) and placed in data/raw/. Column names are matched via
an alias table because the exact export headers must be confirmed on download;
any column that is not recognised is reported, never silently dropped.

Usage:
    python -m soilsense.welllabs data/raw/welllabs_soil.geojson
    python -m soilsense.welllabs data/raw/welllabs_soil.csv --p-unit ppm --k-unit ppm
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import pandas as pd

from . import db
from .soil import PLAUSIBLE

ALIASES = {
    "source_record": ["sample_id", "sampleid", "sample_no", "sample_number", "id", "sample_code"],
    "field_id": ["field_id", "fieldid", "field", "plot_id", "farm_id"],
    "district": ["district", "district_name", "dist"],
    "village": ["village", "village_name", "gram_panchayat", "gp"],
    "sampled_on": ["date", "sample_date", "sampling_date", "collection_date"],
    "ph": ["ph", "soil_ph", "ph_value", "ph_1_2", "ph_h2o"],
    "ec": ["ec", "ec_ds_m", "electrical_conductivity", "ec_dsm"],
    "oc": ["oc", "oc_pct", "oc_percent", "organic_carbon", "soc", "organic_carbon_pct"],
    "n": ["n", "available_n", "nitrogen", "n_kg_ha", "av_n"],
    "p": ["p", "available_p", "phosphorus", "p_kg_ha", "av_p", "p2o5"],
    "k": ["k", "available_k", "potassium", "k_kg_ha", "av_k", "k2o"],
    "s": ["s", "sulphur", "sulfur", "s_ppm"],
    "zn": ["zn", "zinc", "zn_ppm"],
    "fe": ["fe", "iron", "fe_ppm"],
    "mn": ["mn", "manganese", "mn_ppm"],
    "cu": ["cu", "copper", "cu_ppm"],
    "b": ["b", "boron", "b_ppm"],
    "crop_id": ["crop", "crop_name", "current_crop"],
}

# mg/kg (ppm) -> kg/ha for a 15 cm furrow slice (2.24 million kg soil/ha)
PPM_TO_KG_HA = 2.24
# oxide -> element
P2O5_TO_P = 0.4364
K2O_TO_K = 0.8301


def _norm(c: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(c).strip().lower()).strip("_")


def read_any(path: Path) -> pd.DataFrame:
    path = Path(path)
    if path.suffix.lower() in (".geojson", ".json"):
        gj = json.loads(path.read_text())
        rows = []
        for f in gj.get("features", []):
            props = dict(f.get("properties") or {})
            geom = f.get("geometry") or {}
            if geom.get("type") == "Point":
                props["lon"], props["lat"] = geom["coordinates"][:2]
            rows.append(props)
        return pd.DataFrame(rows)
    if path.suffix.lower() in (".xlsx", ".xls"):
        return pd.read_excel(path)
    return pd.read_csv(path)


def map_columns(df: pd.DataFrame) -> tuple[dict, list]:
    normed = {_norm(c): c for c in df.columns}
    mapping = {}
    for target, aliases in ALIASES.items():
        for a in aliases:
            if a in normed and normed[a] not in mapping.values():
                mapping[target] = normed[a]
                break
    unmapped = [c for c in df.columns if c not in mapping.values()]
    return mapping, unmapped


def harmonise(df: pd.DataFrame, n_unit="kg/ha", p_unit="kg/ha", k_unit="kg/ha",
              oc_unit="%") -> tuple[pd.DataFrame, dict]:
    mapping, unmapped = map_columns(df)
    out = pd.DataFrame({t: df[c] for t, c in mapping.items()})
    for p in PLAUSIBLE:
        if p in out:
            out[p] = pd.to_numeric(out[p], errors="coerce")

    # Unit harmonisation (explicit, logged)
    conversions = []
    if "n" in out and n_unit == "ppm":
        out["n"] *= PPM_TO_KG_HA; conversions.append("N ppm→kg/ha ×2.24")
    for col, unit, oxide in (("p", p_unit, P2O5_TO_P), ("k", k_unit, K2O_TO_K)):
        if col not in out:
            continue
        src = mapping[col]
        if _norm(src) in ("p2o5", "k2o") or unit.endswith("oxide"):
            out[col] *= oxide; conversions.append(f"{col.upper()} oxide→element ×{oxide}")
        if unit.startswith("ppm"):
            out[col] *= PPM_TO_KG_HA; conversions.append(f"{col.upper()} ppm→kg/ha ×2.24")
    if "oc" in out and oc_unit == "g/kg":
        out["oc"] /= 10; conversions.append("OC g/kg→% ÷10")

    # Text harmonisation
    for c in ("district", "village"):
        if c in out:
            out[c] = out[c].astype(str).str.strip().str.title().replace({"Nan": None})
    if "district" in out:
        out["district"] = out["district"].replace({"Chikkaballapur": "Chikkaballapura",
                                                   "Chikballapur": "Chikkaballapura"})

    # Plausibility screen: flag, don't delete — a reviewer decides.
    flags = []
    for p, (lo, hi) in PLAUSIBLE.items():
        if p in out:
            bad = out[p].notna() & ~out[p].between(lo, hi)
            for i in out.index[bad]:
                flags.append((i, p, out.at[i, p]))
                out.at[i, p] = None
    report = dict(rows=len(out), mapping=mapping, unmapped=unmapped, conversions=conversions,
                  implausible_values=flags,
                  missing_rate={p: float(out[p].isna().mean()) for p in PLAUSIBLE if p in out})
    return out, report


def load(con, df: pd.DataFrame, source="welllabs") -> int:
    n = 0
    for i, r in df.iterrows():
        rec = r.to_dict()
        sid = f"{source}:{rec.get('source_record') or i}"
        db.save_sample(con, rec, source=source, source_record=str(rec.get("source_record") or i),
                       district=rec.get("district"), village=rec.get("village"),
                       field_id=None if pd.isna(rec.get("field_id")) else str(rec.get("field_id")),
                       sampled_on=None if pd.isna(rec.get("sampled_on")) else str(rec.get("sampled_on")),
                       sample_id=sid)
        n += 1
    return n


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--db", default=str(db.DEFAULT_DB))
    ap.add_argument("--n-unit", default="kg/ha", choices=["kg/ha", "ppm"])
    ap.add_argument("--p-unit", default="kg/ha", choices=["kg/ha", "ppm", "kg/ha-oxide", "ppm-oxide"])
    ap.add_argument("--k-unit", default="kg/ha", choices=["kg/ha", "ppm", "kg/ha-oxide", "ppm-oxide"])
    ap.add_argument("--oc-unit", default="%", choices=["%", "g/kg"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    raw = read_any(Path(a.path))
    df, rep = harmonise(raw, a.n_unit, a.p_unit, a.k_unit, a.oc_unit)
    print(f"Rows read: {rep['rows']}")
    print("Column mapping:", json.dumps(rep["mapping"], indent=1))
    print("Unmapped columns (review!):", rep["unmapped"])
    print("Unit conversions:", rep["conversions"] or "none")
    print(f"Implausible values set to NULL: {len(rep['implausible_values'])}")
    print("Missing rate:", {k: f"{v:.0%}" for k, v in rep["missing_rate"].items()})
    if not a.dry_run:
        con = db.connect(a.db)
        con.executescript(db.SCHEMA.read_text())
        print(f"Loaded {load(con, df)} samples into {a.db}")


if __name__ == "__main__":
    main()
