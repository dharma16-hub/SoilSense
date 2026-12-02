# What the paper and ENA say about how the data were made

Source: the methods section of the paper (BMC Plant Biology, doi:10.1186/s12870-025-07781-3,
open access) and the ENA read-run report for PRJEB88143, downloaded 3 December 2026.
Anything not stated in either source is marked **open**.

## Laboratory and sequencing (from the paper's methods)

| Item | Value |
|---|---|
| Samples extracted | Soil, and the natural farming inputs |
| DNA extraction | DNeasy PowerSoil Pro Kit (Qiagen), 15 min vortexing for homogenisation and lysis |
| Bacteria | 16S rRNA gene, **V3–V4** region, primers "ILL_HP-16S-F / ILL_HP-16S-R" (Illumina-barcoded), cited as the paper's reference 31 |
| Fungi | **ITS1** region, primers "ILL_HP-FN-F / ILL_HP-FN-R", cited as reference 32 |
| Clean-up and indexing | QIAseq beads; index PCR with IDT-compatible indexes |
| Library QC | Normalised to 4 nM; checked on QIAxcel Advanced |
| Platform | Illumina **NovaSeq 6000**, paired-end **2 × 250** |

**Primer sequences: candidates, to be confirmed on the reads.** The paper names its primers but
gives no sequences. It cites:

- Ref 31: Klindworth A *et al.* (2013) *Nucleic Acids Res* 41:e1. Its recommended bacterial pair,
  which is also Illumina's standard V3–V4 pair:
  `S-D-Bact-0341-b-S-17` **CCTACGGGNGGCWGCAG** / `S-D-Bact-0785-a-A-21` **GACTACHVGGGTATCTAATCC**.
- Ref 32: Bellemain E *et al.* (2010) *BMC Microbiol* 10:189, an in-silico evaluation of fungal ITS
  primers. It does not name one pair, so for ITS1 the usual candidates are ITS1-F
  **CTTGGTCATTTAGAGGAAGTAA** or ITS1 **TCCGTAGGTGAACCTGCGG** (forward) with ITS2
  **GCTGCGTTCTTCATCGATGC** (reverse).

Before trimming, the first ~25 bases of R1 and R2 are checked on Galaxy for each candidate,
and whether the primers are still present in the reads at all. Only the pair actually found is
used, and that result is recorded in `parameters.md`.

## What the ENA record shows

| Item | Value |
|---|---|
| Runs | 108 (54 × 16S, 54 × ITS), paired-end, one run per sample per marker |
| Samples | 54 BioSamples; each has one 16S run and one ITS run |
| Taxon | "metagenome" (tax_id 256318) for every run |
| Sample attributes | None useful in the report; groups are read from the submitted file names |

`runs.tsv` lists every run with its marker and FASTQ links. `sample_metadata.tsv` has one row
per sample with both run accessions.

### How the samples were decoded from file names

| File-name pattern | Count | Read as | Confidence |
|---|---|---|---|
| `…-T-R{r}T{t}` | 36 | Field soil under natural farming, NFS-T1 to T9 × replicate R1–R4 | Confirmed by Table 1 |
| `…-T-S-B1-{n}` | 3 | Natural farming input, Beejamrit, 3 replicates | Code "B" assumed to mean Beejamrit; **confirm** |
| `…-T-S-J1-{n}` | 3 | Input, Jeevamrit | "J" assumed Jeevamrit; **confirm** |
| `…-T-S-Gh1-{n}` | 3 | Input, Ghanjeevamrit | "Gh" assumed Ghanjeevamrit; **confirm** |
| `…-T-S-CFS1-{n}`, `CFS4` | 6 | Conventional Farming System soil (CFS is the paper's control, Table 1) | System confirmed; **meaning of the suffixes 1 and 4 open** (sampling time? plot?) |
| `…-T-S-NFS1-{n}` | 3 | Natural Farming System soil, outside the T×R grid | **Open**: a separate reference sample, or soil from NFS-T1? |

The 16S runs of the nine input samples have no marker in their file names (`G1-1`, `J1-2`,
`NF-S-B-1-3`, …). Each is the partner of an ITS run from the same BioSample, so they are 16S.
This is recorded per row (`marker_16S_source`).

## The treatment design (paper, Table 1)

Conventional control (CFS): urea, DAP and MoP before sowing (urea split at 90 DAS).
Natural farming (NFS): every treatment receives Beejamrit seed treatment and Jeevamrit
(soil application at sowing, 30 and 60 DAS; foliar spray at 90 and 120 DAS). The nine treatments
are a **3 × 3 factorial**:

| | Ghanjeevamrit 2.5 t/ha | 3.5 t/ha | 4.0 t/ha |
|---|---|---|---|
| No mulch | T1 | T2 | T3 |
| Wheat straw mulch 5.0 t/ha | T4 | T5 | T6 |
| Wheat straw mulch 7.5 t/ha | T7 | T8 | T9 |

What this means for the analysis:

- **Within natural farming the design is clean.** Mulch level and Ghanjeevamrit dose can be
  tested separately (and for interaction), with 4 replicates per cell. This is the strongest
  comparison the dataset supports.
- **Natural vs conventional is confounded.** The two systems differ in fertiliser, every
  natural farming input and (for T4–T9) mulch at once, and the conventional soils sit outside the
  replicated grid. A difference between them cannot be attributed to any one input.
- **There is no natural farming treatment without Ghanjeevamrit or Jeevamrit**, so the brews'
  own effect cannot be separated from the organic matter they bring (see D-25 in `DECISIONS.md`).
  The input samples allow a partial check (question 2).

## Things to keep in mind for later steps

- **Still open from the paper:** what the suffixes in CFS1 and CFS4 mean, what NFS1 is, and
  when soil was sampled (the soil-sampling paragraph of the methods should say).
- **V3–V4 on 2 × 250.** The amplicon is roughly 460 bp, so read pairs overlap by only a few tens
  of bases. Truncation lengths must leave enough overlap to merge (decided on day 4 from the
  quality profiles).
- **NovaSeq quality scores are binned.** DADA2's default error model assumes full-resolution
  scores; with binned scores it can fit poorly. Check the learned error plots and record the
  choice made.
- **Input samples are not soil.** They are analysed alongside the soils only for question 2
  (which taxa in treated soil are also in the inputs) and excluded from soil diversity comparisons.
