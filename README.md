# SoilSense Bio 🌱 — v4

[![tests](https://github.com/dharma16-hub/SoilSense/actions/workflows/tests.yml/badge.svg)](https://github.com/dharma16-hub/SoilSense/actions/workflows/tests.yml)

**▶ Try it live: [soilsense-bio-v4.streamlit.app](https://soilsense-bio-v4.streamlit.app)** (free, no sign-up) · **Project page: [dharma16-hub.github.io/SoilSense](https://dharma16-hub.github.io/SoilSense/)**

**Soil biological intelligence for Karnataka and Tamil Nadu.** Free, evidence-linked guidance on
organic and biological soil practices, built on a farmer's own soil test, in **English, ಕನ್ನಡ and தமிழ்**.

> SoilSense reads soil **chemistry**. It does not, and cannot, tell which microbes are in a farmer's soil.
> Microbiome content is published research and our re-analysis of public data, shown as context.

## What's in the box

| Module | Where | What it does |
|---|---|---|
| A · Soil Health Explorer | `soilsense/soil.py`, app → *My soil* | Classifies pH, EC, OC, N, P, K, S, Zn, Fe, Mn, Cu, B against sourced reference ranges; flags likely unit errors; status chart; district comparison from published surveys |
| B · Microbiome Knowledge Explorer | `soilsense/diversity.py`, `bioinformatics/`, app → *Microbial research* | Functional-group catalogue, microbiome studies, public datasets; Tested diversity statistics and our DADA2 re-analysis of the natural-farming trial PRJEB88143, shown in plain language |
| C · Organic Farming Knowledgebase | `data/seed/farming_practices.csv`, app → *Organic practices* | 18 practices with mechanism, guidance, cautions, organisms and linked studies, in three languages |
| D · Recommendation Engine | `soilsense/engine.py`, `data/seed/practice_conditions.csv` | Transparent rules: soil condition → crop- and system-compatible practice → graded evidence → applicability, limitations and named gaps |
| E · Farmer Interface | `app.py`, `soilsense/i18n.py`, `soilsense/report.py` | Streamlit app in English, Kannada and Tamil; PDF (English) and HTML (English + Kannada) reports; anonymous use |

Knowledgebase: 17 studies + 5 reference standards, 26 study results, 35 rules, 18 practices,
14 organisms, 12 crops, 1 district profile (Villupuram, 864 samples). Engine `rules-0.2.0`.

## New in v4.1

- **A new look for reviewers and farmers alike:** the app's own header, colours and fonts (matching the
  [project page](https://dharma16-hub.github.io/SoilSense/)); navigation as a journey across the top
  (① My soil → ② My plan, research pages below); **See a sample report** opens a finished plan in one click;
  evidence grades shown as badges (letter + word, one green ramp, never colour alone); every limit or caveat
  in one recognisable style.
- 165 tests.

## New in v4

- **Our own microbiome result in the app.** The *Microbial research* page shows the re-analysis of the public
  natural-farming trial PRJEB88143 (16S, 42 soils): no detectable effect of mulch or Ghanjeevamrit dose on soil
  bacteria; natural and conventional soils differ, but the comparison is confounded; no sign that brews seed the
  soil. Every number is read from `analysis/PRJEB88143/results/16S/`, in English, Kannada and Tamil (D-36).
- Full method, parameters and limits: [`analysis/PRJEB88143/FINDINGS.md`](analysis/PRJEB88143/FINDINGS.md).
- 138 tests.

## New in v3

- **Tamil** as a third language, and complete Kannada: interface, practice text, rule rationales and every
  sentence the engine writes. All drafts are flagged as unreviewed (D-32, D-33, D-35).
- **Natural farming pathway.** A farmer can declare an organic / no-synthetic-inputs system. The plan then
  excludes synthetic practices, says plainly which measured limitations it cannot fully address, keeps
  evidence grades unchanged, and discloses that organic yields average about 20% lower (D-24 to D-28, D-34).
- **District baselines** from published surveys (D-31) and the evidence review: microbial abundance
  and activity are supported, diversity is not established (D-27).
- Databases made by older versions upgrade themselves on start-up.
- 129 tests (from 37), run on every push by GitHub Actions (Python 3.11 and 3.13).

## Quick start

```bash
pip install -r requirements-dev.txt
python -m pytest -q -p no:cacheprovider     # 165 tests
streamlit run app.py
```

The knowledge tables are rebuilt from `data/seed/*.csv` every time the app starts. Click
**Load illustrative example** on *My soil* to try it (pH 6.2, OC 0.45%, turmeric, Chikkaballapura).

The complete specification, reasoning, metadata and a self-contained rebuild of every file are in
`SoilSense_Bio_Handbook.docx` (kept alongside the project, not in the repository).

### Load the WELL Labs soil dataset
Download from data.welllabs.org (check usage conditions) into `data/raw/`, then:
```bash
python -m soilsense.welllabs data/raw/<file> --dry-run     # review column mapping + units
python -m soilsense.welllabs data/raw/<file> --p-unit ppm  # load (set units to match the file)
```

### Run the microbiome pipeline
See `bioinformatics/README.md` (QIIME 2 environment required; PRJEB88143 configured first).

### Deploy
Push to GitHub → Streamlit Community Cloud → main file `app.py`. Community Cloud's disk is not persistent,
so saved farmer samples reset on redeploy. Move to PostgreSQL before real-farmer pilots (D-15).

## Adding knowledge
1. Add the study to `research_studies.csv` (grade A–D, `metadata_verified`).
2. Add one row per finding to `study_results.csv` (`evidence_scope` direct/indirect).
3. If it introduces a practice or condition, edit `farming_practices.csv` / `practice_conditions.csv`,
   with `_en`, `_kn` and `_ta` text.
4. `python -m pytest -q -p no:cacheprovider` — the build refuses broken links, missing sources,
   untranslated text and dose numbers in guidance.

## Repository layout
```
app.py                  Streamlit UI (Module E + page per module)
soilsense/              core package: db, soil, engine, lang, i18n, diversity, charts, report, welllabs
data/seed/              curated knowledgebase (source of truth, reviewed in git)
data/raw/  data/processed/   imported soil data / pipeline outputs (empty in repo)
bioinformatics/         ENA → QC → QIIME 2 → diversity statistics
tests/                  pytest suite incl. Streamlit-free smoke test of every page in three languages
DECISIONS.md            35 design decisions, their reasons and trade-offs
```

## Before field use
- Verify the 9 records with `metadata_verified = 0` (DOIs, author lists, PRJEB88143 ↔ paper link).
- Agronomist sign-off on `reference_ranges.csv` and `practice_conditions.csv`.
- Native-speaking agronomist review of all Kannada and Tamil text.
- Tamil Nadu crop list and TNAU studies (the crop list is still Karnataka's).
- Run the pipeline on PRJEB88143 and confirm results against the paper.

Not agronomic advice: consult your Krishi Vigyan Kendra, Soil Health Card or a qualified agronomist.

Licence: code [MIT](LICENSE); knowledgebase in `data/seed/` [CC BY-NC 4.0](data/seed/LICENSE) (free for research and teaching; commercial use by permission). Cited studies remain their authors'.
Built by Dharmarajan Selvaraj, M.Sc. Bioinformatics, REVA University, Bengaluru, with substantial AI assistance.
