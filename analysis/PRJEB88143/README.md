# Re-analysis of PRJEB88143: soil microbiome under natural farming (turmeric, Gujarat)

Status: **in progress** · started 3 December 2026 · analyst: Dharmarajan Selvaraj

This folder re-analyses one public amplicon dataset from raw reads, independently of the
original authors' pipeline, and records every choice so the result can be checked or repeated.
It is Module B of SoilSense Bio: the published-context side, never linked to a farmer's own soil.

## The dataset

| Item | Value | Status |
|---|---|---|
| Accession | PRJEB88143 (ENA) | confirmed |
| Study | *Metagenomic insights reveal the impact of natural farming on soil nutrients, enzyme activities, microbial communities, and yield in turmeric cultivation.* BMC Plant Biology. doi:10.1186/s12870-025-07781-3 | confirmed (S016 in `data/seed/research_studies.csv`) |
| Site | Sardarkrushinagar Dantiwada Agricultural University, Banaskantha, Gujarat | confirmed |
| Season | June 2023 – January 2024, turmeric var. GNT-3 | from press summary; confirm in paper |
| Design | Natural farming: 3 × 3 factorial of wheat straw mulch (0, 5.0, 7.5 t/ha) × Ghanjeevamrit (2.5, 3.5, 4.0 t/ha), T1–T9 × 4 replicates = 36 soils. Conventional control (CFS): 6 soils outside the grid | confirmed (paper Table 1) |
| Inputs | Beejamrit, Jeevamrit, Ghanjeevamrit: 3 samples each, sequenced (file codes B1, J1, Gh1) | samples confirmed; code meanings assumed |
| Other soils | CFS1, CFS4 (conventional, 3 each) and NFS1 (natural farming, 3) | system confirmed; suffixes open |
| Markers | 16S rRNA V3–V4 (bacteria), ITS1 (fungi) | 16S primers confirmed on reads (Klindworth 341F/785R, still present); ITS primers to check |
| Samples, platform, reads | 54 samples × 2 markers = 108 paired-end runs; Illumina NovaSeq 6000, 2 × 250; DNeasy PowerSoil Pro | confirmed (ENA + methods) |

## Questions

1. **Reproduce.** Starting from raw reads, do we recover the paper's main community result
   (higher richness and evenness under natural farming; more *Priestia*, Acidobacteria,
   *Humicola* and *Mortierella*)?
2. **Separate the soil from the input.** How much of the community in treated soil is also
   present in the sequenced inputs? Amplicon data cannot tell living from relic DNA, so taxa
   shared with cow-derived inputs may partly be DNA carried in rather than organisms that grew.
   This is a question the data can frame, not settle (see "Live versus dead" below).
3. **State what one site can show.** A single site and season cannot carry a general claim. The
   paper reports turmeric yields roughly doubled (40.7 vs 19.3 t/ha fresh rhizome); meta-analyses
   put organic yields about 20% lower on average (D-28). Both can be true; the write-up says why.

## What this analysis will not claim

- **Function.** 16S and ITS give taxonomy. "Nitrogen fixer" and similar labels are associations,
  not measured activity.
- **Live versus dead.** Without a PMA-treated split, relic DNA is counted with living cells
  (Carini et al. 2016 estimate about 40% of amplifiable 16S in bulk soil is relic).
- **Differential abundance as a finding.** CLR + Mann–Whitney + BH-FDR is a screen; anything
  reported must be confirmed with ANCOM-BC or ALDEx2.
- **Pooling.** No other BioProject is combined with this one.

## Workflow

Run on [usegalaxy.eu](https://usegalaxy.eu) (free, server-side), statistics locally with
`bioinformatics/05_diversity.py`. 16S first; ITS afterwards with the same steps.

| # | Step | Tool | Output in this folder | Done |
|---|---|---|---|---|
| 1 | Plan and design | — | `README.md` | ✓ 3 Dec |
| 2 | Sample metadata, primers, platform | ENA run table, paper methods | `sample_metadata.tsv`, `runs.tsv`, `methods_from_paper.md` | ✓ 3 Dec (treatment meanings and primer sequences still open) |
| 3 | Import, primer check and QC | Galaxy: ENA import, dataset preview, FastQC, MultiQC | `parameters.md` (primers), `qc/` summary, read counts | primers confirmed 5 Dec; QC in progress |
| 4 | Primer removal and denoising | Cutadapt; DADA2 (filterAndTrim, learnErrors, dada, mergePairs, removeBimeraDenovo) | `parameters.md` with a reason for every value | ✓ 15 Dec: 58,353 ASVs, 8.55 M reads in 54 samples; non-monotonic NovaSeq error curves recorded |
| 5 | Taxonomy | DADA2 assignTaxonomy, SILVA 138 | `asv_table.tsv.gz`, `taxonomy.tsv.gz`, `read_tracking.tsv` | ✓ 15 Dec (read tracking still to export) |
| 6 | Community statistics | `stats_16S.py`: factorial PERMANOVA (mulch × Ghanjeevamrit) + betadisper within natural farming; natural vs conventional; input-borne share | `results/16S/` tables, `summary.md`, `figure1.png/.svg` | ✓ 15 Dec on the real ASV table |
| 7 | Limitations and comparison with the paper | — | `FINDINGS.md` | first version 15 Dec; comparison with the paper still to do |

## Provenance rules

- Every parameter is written in `parameters.md` with the reason it was chosen. Primers are copied
  from the paper, never guessed.
- Tool versions (Galaxy tool versions, DADA2, SILVA release) and the rarefaction seed are recorded.
- The Galaxy history will be published and linked here, so each step can be re-run.
- Raw reads are not stored in this repository; they stay at ENA.
