# Decision log — SoilSense Bio v4

Each entry: **what was decided**, **why**, and **what it costs** (the trade-off). The decisions follow
the project brief (“SoilSense Bio — Karnataka Soil Biological Intelligence Platform”). Where the build
departs from the brief, the entry says so.

---

## A. Scientific integrity

### D-01 Soil chemistry and microbiome research are kept in separate modules that never mix
- **Decision.** Module A (soil) only interprets measured chemistry. Module B (microbiome) only shows published
  research and our re-analysis of public data. No code path infers microbes from NPK/pH/OC. A banner on
  the home page and microbiome page says so in both languages, and the same point appears on every
  plan and downloadable report.
- **Why.** This is the central credibility point in the brief. A farmer-facing tool that implied “your soil
  lacks *Azotobacter*” from a nitrogen value would be scientifically false.
- **Trade-off.** The product feels less “magical”. We accept that: credibility with KVKs and UAS scientists
  is the adoption path.

### D-02 Rule engine, not machine learning
- **Decision.** `soilsense/engine.py` is a transparent rule table (`practice_conditions.csv`): soil condition →
  practice, with a priority (1 primary, 2 supporting, 3 exploratory) and a written rationale per row.
- **Why.** Brief requires explainability. There is also no labelled outcome data (farm → practice → measured result)
  to train on, so any ML model would just learn the rules we gave it, with less transparency.
- **Trade-off.** Rules don’t generalise to unseen combinations and must be curated by hand. ML is reserved for
  later tasks where it helps (study matching, literature triage — see roadmap).

### D-03 Every farmer-facing statement traces to a database row
- **Decision.** Recommendations carry `rule row → study_results rows → research_studies row (DOI/PMID/URL)`.
  `db.validate()` refuses to build the database if any rule, result or reference range points at a missing record.
  The test suite enforces this (`test_every_recommendation_is_traceable`).
- **Why.** Brief: “Every scientific statement shown to the farmer should be traceable to a research record.”
- **Trade-off.** Adding knowledge is slower (four CSVs to touch). That friction is intentional.

### D-04 An explicit evidence grade on every recommendation
- **Decision.** Studies are graded **A** meta-analysis, **B** long-term replicated trial, **C** individual field
  trial, **D** observational comparison, **I** indirect (evidence for the input class, not this organism),
  and *none* (standard practice, no study curated). The plan shows the grade in plain words in English and Kannada.
- **Why.** Farmers and extension officers need to see the difference between “many studies agree” and
  “one trial in Gujarat”.
- **Trade-off.** Grades are a simplification of study quality; the full design text is kept alongside.

### D-05 Indirect evidence can never make a recommendation look strong
- **Decision.** The biofertilizer meta-analysis (S001) does not specifically cover K- or Zn-solubilisers. Those links
  are tagged `evidence_scope = indirect`, and the engine grades such practices **I**, not **A**.
- **Why.** Found during the build: without this rule, zinc-solubilising bacteria showed “Strong evidence” only
  because a general inoculant meta-analysis was attached. A regression test now locks it in.
- **Trade-off.** One more column to maintain.

### D-06 No doses and no yield promises — enforced by a test
- **Decision.** Guidance text points to the Soil Health Card, the product label, or the UAS / KVK package of practices.
  `test_no_dose_numbers_in_guidance` fails the build if a dose (e.g. “5 t/ha”) appears in guidance.
- **Why.** Brief: “It should not invent a dosage or promise a yield increase.” Wrong doses cause real harm
  (boron toxicity, over-liming).
- **Trade-off.** Less actionable on its own; the farmer still needs the SHC or KVK for quantities. That is the
  correct division of responsibility.

### D-07 Chemical correctives stay in the plan, and are marked as such
- **Decision.** Liming, gypsum, salinity management, micronutrient correction and INM are in the knowledgebase
  even though the project is biology-first.
- **Why.** Recommending only Jeevamrutha to a farmer with pH 4.8 or a measured zinc deficiency would be negligent.
  The goal in the brief is to reduce *unnecessary* synthetic inputs, not necessary ones.
- **Trade-off.** Slightly dilutes the “biological” message. These items show “No study curated yet — confirm with
  your soil lab or KVK” until local studies are added.

### D-08 Reference ranges are data, with a source per row
- **Decision.** `reference_ranges.csv` holds every threshold with a `source_id`. OC/N/P/K/S/EC come from the
  ICAR-IISS Soil Health Card table; Zn/Fe/Mn/Cu from DTPA critical limits; B from the hot-water convention.
- **Why.** An agronomist can change a threshold without touching code, and every rating cites its basis.
- **Trade-off / departure.** For pH the IISS table uses 6.5–7.0 as neutral; we use finer classes (5.5 / 6.5 / 7.5 / 8.5)
  so strongly acidic and possibly sodic soils can trigger lime/gypsum advice. This is flagged in the data for
  agronomist sign-off.

### D-09 Uncertain bibliographic data is labelled, not hidden
- **Decision.** `metadata_verified = 0` on records whose details I could not fully confirm (e.g. the turmeric
  BMC Plant Biology paper’s DOI and author list; the link between PRJEB88143 and that paper; the journal of
  the IISR turmeric study). The engine adds “bibliographic details pending verification” to the limitations.
- **Why.** Fabricated or wrong citations would destroy trust faster than missing ones.
- **Trade-off.** Visible “pending” notes in the demo. First task in week 1: verify these.

## B. Bioinformatics

### D-10 One dataset at a time; PRJEB88143 first
- **Decision.** The pipeline is configured per BioProject (`config/pipeline.env`), and nothing pools projects.
  PRJEB88143 is the first target because the same study measured 16S, ITS, soil chemistry, enzymes and yield.
- **Why.** Brief warns that primers, platforms and designs create batch effects. A within-study comparison is
  the only valid one.
- **Trade-off.** No “big pooled Indian soil microbiome” figure. That would be an attractive but invalid output.

### D-11 QIIME 2 + DADA2 for processing; our own NumPy/SciPy statistics for the app
- **Decision.** Heavy processing (cutadapt, DADA2, SILVA/UNITE classification) uses QIIME 2 as the brief specifies.
  Diversity statistics (Shannon, Simpson, Chao1, Bray–Curtis, Jaccard, PCoA, PERMANOVA, CLR screen) are
  re-implemented in `soilsense/diversity.py`.
- **Why.** QIIME 2 is the standard and reviewers expect it. But it can’t run on free app hosting, and scikit-bio
  is a heavy dependency. Our implementations are ~200 lines, tested against hand-computed values, and
  cross-checkable against `qiime diversity core-metrics`.
- **Trade-off.** We own the correctness of those functions. Tests cover them, and the README requires a cross-check.

### D-12 ENA Portal API for downloads, SRA Toolkit as fallback
- **Decision.** `01_fetch.sh` pulls the run table and FASTQ links from ENA and verifies MD5 checksums.
- **Why.** ENA mirrors SRA and serves ready FASTQ with checksums — fewer steps than prefetch + fasterq-dump.
- **Trade-off.** Depends on ENA availability; the SRA route is documented in the script.

### D-13 Functional labels and differential taxa are explicitly “inferred / exploratory”
- **Decision.** Function tables show an `evidence_type` column (“Established biofertilizer organism” vs “Observed in
  amplicon study”). `differential_taxa()` is documented as a screen requiring ANCOM-BC/ALDEx2 confirmation.
- **Why.** Brief: 16S/ITS cannot establish metabolic function.
- **Trade-off.** Weaker-sounding claims; correct ones.

### D-14 The app never shows placeholder sequencing results
- **Decision.** Until the pipeline writes `data/processed/`, Module B says “No processed sequencing results yet”.
  The synthetic tables used to test the statistics live only in the test suite.
- **Why.** I couldn’t download sequencing data in this build environment, and a demo built on fake microbiome
  numbers would contradict the whole premise.
- **Trade-off.** Module B’s re-analysis panel is empty until the team runs the pipeline (≈1–2 days with QIIME 2).

## C. Data and engineering

### D-15 SQLite now, PostgreSQL-compatible schema
- **Decision.** `schema.sql` is portable SQL; the MVP runs on SQLite.
- **Why.** The brief names PostgreSQL, but Streamlit Community Cloud has no database server, and the whole
  knowledgebase is a few hundred rows. SQLite removes a hosting cost and a failure point for the hackathon.
- **Trade-off.** No concurrent multi-user writes at scale, and Community Cloud’s disk resets on redeploy, so saved
  farmer samples are not durable there. Move to managed PostgreSQL (e.g. Supabase / Neon free tier) when real
  farmers use it — the schema runs unchanged.

### D-16 CSVs in git are the source of truth; the database is rebuilt on start-up
- **Decision.** `data/seed/*.csv` → `db.build()` at app start. User tables are preserved across rebuilds.
- **Why.** The science lead can review knowledge changes as diffs in a pull request, without database tools.
- **Trade-off.** Not suitable once non-technical curators edit content. Then a small admin UI is needed (roadmap).
  A bug found in testing — rebuilding failed once saved recommendations referenced practices — is fixed and tested.

### D-17 WELL Labs import via an alias table plus explicit unit conversion
- **Decision.** `soilsense/welllabs.py` maps headers through aliases, converts ppm→kg/ha (×2.24) and oxide→element
  only when told to, prints unmapped columns, and nulls (not deletes) implausible values. `--dry-run` shows
  the mapping before loading.
- **Why.** I couldn’t download the dataset here, so the exact headers and units are unknown. Silent unit errors
  (P in ppm read as kg/ha) are the most common soil-data mistake.
- **Trade-off.** Someone must check the dry-run output once. The district comparison in Module A stays hidden until
  ≥10 samples exist for that district.

### D-18 Privacy by design: anonymous farmers
- **Decision.** The `farmers` table holds a random UUID, language and district — no name, phone or GPS.
  Example values are never saved.
- **Why.** Free access and trust; avoids DPDP Act 2023 consent obligations for the MVP.
- **Trade-off.** No follow-up with farmers and no longitudinal tracking yet. Add consented accounts later.

### D-19 Matplotlib instead of Plotly
- **Decision.** Charts use Matplotlib with the project’s status colours, and every colour is paired with a text label.
- **Why.** The same figure goes into the app, the PDF and the HTML report. Matplotlib is also lighter on the
  low-end Android phones farmers use.
- **Trade-off.** No hover interactivity. The values are printed on the chart and in the table, so nothing is hidden.

## D. Farmer interface

### D-20 Kannada first-draft translations, flagged for native review
- **Decision.** All UI text, practice names, summaries, guidance and rationales exist in Kannada (`i18n.py` and
  the seed CSVs). Scientific evidence rows stay in English, with a Kannada note explaining why.
- **Why.** Farmers need the action in Kannada. Translating study findings risks changing their scientific meaning.
- **Trade-off.** My Kannada needs review by a native-speaking agronomist before field use (week 4 task).

### D-21 PDF in English; bilingual report as HTML
- **Decision.** Two downloads: a PDF (English) and an HTML report (English + Kannada) that prints to PDF from the phone browser.
- **Why.** ReportLab doesn’t shape Kannada script (conjuncts and vowel signs break). Browsers shape it correctly.
- **Trade-off.** Two formats instead of one. A Kannada PDF needs a HarfBuzz-based renderer (WeasyPrint) — roadmap.

### D-22 Single-file Streamlit app with sidebar navigation
- **Decision.** `app.py` holds six pages (Home, My soil, Plan, Practices, Microbial research, Data & methods) as
  functions, driven from the sidebar.
- **Why.** It’s easy to smoke-test (each page is a function), and session state is shared without multipage plumbing.
- **Trade-off.** One ~400-line file. Split it into `pages/` once it grows.

### D-23 Verify the app without Streamlit installed
- **Decision.** `tests/test_app_smoke.py` replaces `streamlit` with a recorder and runs every page in both languages,
  plus the full farmer flow, invalid input and the microbiome results panel.
- **Why.** The build environment had no network access to install Streamlit. The smoke test caught a real bug:
  `st.session_state.values` collides with the mapping’s `.values()` method.
- **Trade-off.** It doesn’t test visual layout; run `streamlit run app.py` once locally before the demo.

## E. Tamil Nadu edition and the natural farming pathway

### D-24 The natural farming pathway is a declared constraint, not a recommendation
- **Decision.** A farmer entering the pathway states that they farm without synthetic inputs. SoilSense then plans
  within that boundary. It never presents the pathway as the evidence-preferred option, and never presents
  conventional management as the evidence-preferred option either.
- **Why.** The practices in this tradition sit mostly at grades C, D and I. Recommending them would break D-04 and
  D-05; grading them all down would be useless to the farmer the section exists for. Changing the *contract*
  rather than the grades resolves both.
- **Trade-off.** The tool declines to answer "is natural farming better?", which some users will want answered.

### D-25 Evidence grades are never softened inside the pathway
- **Decision.** A practice graded I in the main engine is graded I here. Context changes; the grade does not.
- **Why.** A farmer who has committed to this path is owed more clarity about which parts rest on trials and which
  rest on principle, not less.
- **Trade-off.** The pathway will look thinly evidenced in places. That is an accurate picture, not a defect.

### D-26 A limitation that cannot be addressed within the constraint is named, not dropped
- **Decision.** Where a soil condition is only addressable by a practice the farmer has excluded, the plan states
  it explicitly: this limitation is not adequately addressed by what is available to you, here is the partial
  option, here is the gap. The engine already computes `unaddressed`; this extends it to
  constraint-excluded conditions.
- **Why.** Silently omitting a measured deficiency because it is inconvenient for the chosen path is the worst
  thing this tool could do to a farmer.
- **Trade-off.** Some plans will end on an unsolved problem. That is the honest outcome.
- **Note.** Lime, gypsum and rock phosphate are permitted under most organic standards (D-07), so the conflict
  arises mainly with acute micronutrient deficiency.

### D-27 Microbial abundance and microbial diversity are separate claims
- **Decision.** The tool may state that organic management increases soil microbial **abundance and activity**.
  It may not state that it increases microbial **diversity**. Added to `STANDING_LIMITS`.
- **Why.** S013 (Lori et al. 2017; 56 studies, 149 paired comparisons) reports biomass C +41%, PLFA +59%,
  dehydrogenase +74% — but gives **no** quantitative effect size for diversity. The authors identified 21 studies
  on community structure, declined to analyse them, and stated the direction still requires analysis. S016 found
  richness unchanged between systems. The two claims are routinely conflated in advocacy; this tool will not.
- **Trade-off.** The weaker-sounding claim is the defensible one.

### D-28 The yield trade-off is disclosed wherever the pathway is offered
- **Decision.** Any plan generated inside the natural farming pathway states that organic systems yield roughly
  20% less on average in published meta-analyses.
- **Why.** A farmer choosing this path is making an economic decision about their household. Withholding the
  number because it is unflattering to the tradition would be advocacy, not advice.
- **Trade-off.** It is a global average and may not describe their field. The plan says so.

### D-29 Languages are a data decision, not a code decision
- **Decision.** `soilsense/lang.py` holds a language registry and two readers: `pick()` for in-code string
  tables and `field()` for seed-CSV columns. Both accept the existing `(en, kn)` tuples and `*_en` / `*_kn`
  columns, and both fall back to English when a language is missing. Adding a language means registering it
  and supplying `<field>_<code>` columns — no change to `engine.py`, `i18n.py`, `report.py` or `app.py`.
- **Why.** v2 hard-coded exactly two languages in tuples and column pairs. Tamil would have meant editing every
  one by hand, and a fourth language would mean doing it again. The Tamil Nadu edition made this the blocker.
- **Trade-off.** `Recommendation` temporarily carries both the old `name_en` / `name_kn` attributes and the new
  `texts` dict, so existing callers keep working. The old attributes should be removed once `report.py` and
  `app.py` move to `text()`, `evidence_label_for()` and `priority_label_for()`.
- **Note.** `LANGUAGES["ta"]["enabled"]` is `False` until Tamil text exists and has been reviewed. The registry
  also records `reviewed`, which is `False` for Kannada and Tamil alike (D-20) — the interface should say so
  rather than present first-draft text as final.

### D-30 `requires_synthetic` marks what the constraint excludes
- **Decision.** `farming_practices.requires_synthetic` is 1 for INM and MICRONUTRIENT_SHC and 0 for everything
  else, including lime, gypsum and the biofertilisers. `recommend()` takes a `system` argument and filters on it
  only when the system is `organic`; `transition` keeps every option, because a farmer mid-conversion may still
  use synthetic inputs.
- **Why.** The exclusion has to live in the data, next to the practice it describes, rather than as a list inside
  the engine that drifts as practices are added.
- **Trade-off.** One flag cannot express every certification standard. It encodes the common case — no synthetic
  fertiliser — and nothing finer.
- **What this exposed.** Five conditions (B_DEF, FE_DEF, MN_DEF, CU_DEF, S_DEF) are covered by MICRONUTRIENT_SHC
  and nothing else. Before D-26, an organic farmer with boron deficiency would have received an empty plan with
  no explanation. The engine now reports the gap. **Open agronomic question:** gypsum is a sulphur source and is
  organic-permitted, so a GYPSUM -> S_DEF rule is probably missing from `practice_conditions.csv`. That is an
  agronomic judgement and needs sign-off before it goes in, not a patch from me.

### D-31 District baselines come from published surveys, not a raw dataset
- **Decision.** `district_profiles.csv` holds one row per district and parameter — range, mean, class
  distribution, sample count — curated from published district soil fertility surveys, each row carrying the
  `study_id` it came from. `db.validate()` rejects any row whose source is missing.
- **Why.** No public Tamil Nadu equivalent of the WELL Labs field-level dataset appears to exist. Published
  district surveys do: the Villupuram appraisal rests on 864 georeferenced samples from 144 villages. For a
  government or institutional audience this is the stronger basis — every figure carries a citation instead of
  resting on a dataset whose usage conditions are unconfirmed.
- **Trade-off.** District-level aggregates, not field-level samples, so the comparison is coarser than the
  Karnataka design intended. Curating each district is manual work: one district is in, the rest follow the
  same template.
- **Note.** The Villupuram data was sampled in 2011-12. It is a baseline distribution, not current status, and
  the interface must say so wherever it is shown.

### D-32 Tamil is enabled with English fallback rather than withheld until complete
- **Decision.** `LANGUAGES["ta"]["enabled"] = True`. Interface strings, crop names and district names can carry
  Tamil; practice guidance, summaries and cautions do not yet and fall back to English (D-29).
- **Why.** Waiting for a complete translation before shipping any of it would have meant no Tamil at all for
  months. The fallback makes a partial translation safe rather than broken.
- **Trade-off.** A Tamil-selecting farmer sees mixed Tamil and English until the guidance is translated. That is
  visibly incomplete, which is honest; `reviewed` stays `False` and the interface should say so.
- **What must not happen.** Machine-translated or unreviewed Tamil practice guidance must not be added to close
  the gap cosmetically. Guidance text tells a farmer what to do to their land, and neither the author of this
  project nor the assistant helping with it reads Tamil. It waits for a Tamil-reading agronomist.

### D-33 Kannada and Tamil throughout, as reviewed-later drafts
- **Decision.** Every interface string, condition label, parameter name, evidence grade, priority, practice name,
  practice summary, soil status word and crop name now exists in English, Kannada and Tamil. The seed CSVs gained
  `name_ta`, `summary_ta` (practices), `label_ta` (reference ranges) and `name_ta` (crops). The smoke test renders
  every page in all three languages, and a test fails if any interface string is identical to its English.
- **Why.** The project lead's call: this is a prototype, and a visibly complete bilingual interface with honest
  "first draft, not reviewed" labelling is more useful for showing the idea than a half-English one. Review by a
  native-speaking agronomist is required before any farmer uses it (D-20, D-32).
- **Trade-off.** The Tamil was drafted by the AI assistant and has not been read by a Tamil speaker. It may contain
  wrong register or wrong technical terms. `LANGUAGES["ta"]["reviewed"]` stays `False` and the app says so.
- **Still English.** Practice guidance, cautions, mechanisms and rule rationales — the text that tells a farmer what
  to *do*. Next pass.

### D-34 D-26 refined: flag real gaps only
- **Decision.** A condition appears under "limitations your farming system cannot fully address" only if no grade
  A/B primary practice survives the constraint, and its "remaining" list contains only practices actually in the
  farmer's plan (after the crop filter).
- **Why.** Previewing the Tamil plan showed two faults in the first version. Excluding INM flagged nitrogen as
  unaddressed although five strong organic options remained — a false alarm that teaches farmers to ignore the box.
  And Rhizobium was offered as "remaining" for paddy, though the crop filter had already removed it.
- **Trade-off.** The threshold (A/B at priority 1) is a judgement call; it is written in one place in `engine.py`.

### D-35 Everything the farmer reads is drafted in Kannada and Tamil

- **Decision:** Practice mechanisms, guidance and cautions, all 35 rule rationales, and every
  sentence the engine writes itself (applicability, limitations, standing limits, the organic
  yield note) now carry Kannada and Tamil drafts, as do the remaining page labels and table
  headers. The engine keeps its English attributes (`applicability`, `limitations`,
  `standing_limits`) unchanged and adds `why(lang)`, `applicability_for(lang)`,
  `limitations_for(lang)` and `standing_limits_for(lang)`.
- **Why:** A prototype shown to a Tamil Nadu audience that switches to English the moment it
  says something substantive is not a Tamil prototype. Drafting everything now, clearly marked as
  unreviewed, gives a native-speaking agronomist a complete text to correct rather than a
  partial one to extend.
- **Kept in English, on purpose:** paper titles, citations, study findings and study context.
  They are quotations of English-language sources; translating them would put words in the
  authors' mouths. The first-draft notice says so.
- **Trade-off:** About 150 farmer-facing sentences are now unreviewed machine-assisted drafts in
  two languages. Every one is flagged as such in the interface. A test fails if any translated
  guidance contains a number with a unit, so translation cannot introduce a dose the English
  never gave.

---

### D-36 The app shows our own re-analysis, read from its result files
- **Decision.** The *Microbial research* page reports the PRJEB88143 16S re-analysis (15 Dec 2026). The page reads
  every number from `analysis/PRJEB88143/results/16S/`; none is typed into the interface text.
- **Why.** A re-run (for example the planned DADA2 error-model check) then updates the app without hand edits, so
  the app cannot drift from the analysis. The null result on dose is shown as plainly as the positive one.
- **What it costs.** One site and one season; the natural vs conventional contrast is confounded and says so. The
  knowledgebase grades for mulch (B) and brews (C) are left unchanged: this study gives no reason to raise them.

## Departures from the brief, summarised

| Brief said | Built | Reason |
|---|---|---|
| PostgreSQL | SQLite, portable schema | free hosting, tiny data (D-15) |
| Plotly | Matplotlib | one figure for app + PDF + HTML (D-19) |
| R / ggplot2 for stats | Python (SciPy) | one language for the team, testable (D-11) |
| Farmer registration | Anonymous access only | privacy, consent (D-18) |
| Upload soil report | Manual entry | OCR of varied SHC formats is unreliable; roadmap |
