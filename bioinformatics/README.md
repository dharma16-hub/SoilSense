# Bioinformatics pipeline (Module B)

Re-analyses **one public amplicon dataset at a time** and writes results the app displays
under *Microbial research → Our re-analysis*.

| Step | Script | Tool | Output |
|---|---|---|---|
| 1 Retrieve | `01_fetch.sh` | ENA Portal API (SRA Toolkit fallback) | `raw/*.fastq.gz`, `run_table.tsv` |
| 2 QC | `02_qc.sh` | FastQC + MultiQC | `qc/multiqc_report.html` |
| 3 Denoise + taxonomy | `03_qiime2_denoise.sh` | QIIME 2: cutadapt, DADA2, SILVA (16S) / UNITE (ITS) | `export/feature-table.tsv`, `export/taxonomy.tsv` |
| 4 Community stats | `05_diversity.py` | `soilsense.diversity` (NumPy/SciPy) | `data/processed/*.csv`, `summary.txt` |

The numbering skips 4 deliberately: the ITS run is the same step 3 with `MARKER="ITS"`.

## Run order

```bash
conda activate qiime2-amplicon
# 1. edit config/pipeline.env (ACCESSION, MARKER)
bash bioinformatics/01_fetch.sh          # then write runs_16S.txt from run_table.tsv and re-run
bash bioinformatics/02_qc.sh             # set primers + truncation lengths from the paper and MultiQC
bash bioinformatics/03_qiime2_denoise.sh
python bioinformatics/05_diversity.py --table work/PRJEB88143_16S/export/feature-table.tsv \
   --taxonomy work/PRJEB88143_16S/export/taxonomy.tsv \
   --metadata work/PRJEB88143_16S/sample_metadata.tsv --group farming_system --label "PRJEB88143 16S"
```

`sample_metadata.tsv` is built from the study's own metadata (ENA sample attributes and the paper's
supplementary tables). Keep the original treatment labels.

## Scientific rules

1. **One study at a time.** Never concatenate tables from different BioProjects: primers, platforms,
   regions and designs create batch effects larger than most treatment effects.
2. **Use the original design.** Groups, replicates and blocking come from the paper, not from us.
3. **Function is inferred, not measured.** 16S/ITS gives taxonomy. Any functional label (for example
   "nitrogen fixer") is a taxonomic association or a prediction (PICRUSt2/FUNGuild), clearly labelled.
   Direct functional claims need shotgun metagenomics or assays.
4. **Differential taxa are exploratory.** `differential_taxa()` (CLR + Mann–Whitney + BH-FDR) is a screen;
   confirm with a compositional method (ANCOM-BC, ALDEx2) before reporting.
5. **Record versions.** SILVA/UNITE release, QIIME 2 release, DADA2 parameters and rarefaction seed go
   into `summary.txt` and the methods section.
6. **Cross-check.** `qiime diversity core-metrics` on the same table should reproduce Shannon and
   Bray–Curtis from `05_diversity.py` (test suite verifies the maths against hand-computed values).

## Paired designs: relic DNA (PMA-treated vs untreated)

When each soil is split into a PMA-treated half (DNA from intact cells only) and an untreated half
(intact + relic DNA), the halves are paired and must be compared within each soil:

```bash
python bioinformatics/05_diversity.py --table <feature-table.tsv> --taxonomy <taxonomy.tsv> \
   --metadata <metadata.tsv> --group treatment --pair soil_id --label "Carini 2020 PMA"
```

Extra outputs in `data/processed/`:

| File | What it holds |
|---|---|
| `paired_alpha.csv` | Wilcoxon signed-rank test on within-soil differences in Shannon and richness |
| `within_pair_distance.csv` | Bray–Curtis distance between the two halves of each soil (relic-DNA effect size per soil) |
| `paired_differential_taxa.csv` | per-genus within-pair CLR difference, Wilcoxon + BH-FDR (exploratory) |
| `tracked_taxa.csv` | beneficial genera (Bacillus, Rhizobium, Pseudomonas, Azotobacter, …) in each treatment |

PERMANOVA permutations are restricted within soils (`strata`), equivalent to `vegan::adonis2(strata = soil_id)`.
Rarefaction can drop one half of a pair; incomplete pairs are excluded from paired tests automatically.

**Candidate public dataset:** Carini et al. 2020, mBio 11:e02776-19 (Colorado hillslope soils, 16S + ITS,
PMA vs untreated over 6 months). Confirm the deposited reads include both treatments and build the
`soil_id` column from the paper's sample map before running. These are natural soils, not farmland.
