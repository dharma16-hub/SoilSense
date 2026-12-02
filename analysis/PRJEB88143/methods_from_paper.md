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

**Open: primer sequences.** The paper gives primer names, not sequences. The sequences have to
come from its references 31 and 32, and will be checked against the first bases of the reads
on Galaxy before any trimming. Primers are not assumed from "typical V3–V4" sets.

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
| `…-T-R{r}T{t}` | 36 | Field soil, treatment T1–T9 × replicate R1–R4 | Pattern certain; **treatment meanings open** (need the paper's treatment table) |
| `…-T-S-B1-{n}` | 3 | Natural farming input, Beejamrit, 3 replicates | Code "B" assumed to mean Beejamrit; **confirm** |
| `…-T-S-J1-{n}` | 3 | Input, Jeevamrit | "J" assumed Jeevamrit; **confirm** |
| `…-T-S-Gh1-{n}` | 3 | Input, Ghanjeevamrit | "Gh" assumed Ghanjeevamrit; **confirm** |
| `…-T-S-CFS1-{n}`, `CFS4`, `NFS1` | 9 | Three further soil groups of 3 | **Open.** Possibly conventional-farm and natural-farm reference soils; the paper must say |

The 16S runs of the nine input samples have no marker in their file names (`G1-1`, `J1-2`,
`NF-S-B-1-3`, …). Each is the partner of an ITS run from the same BioSample, so they are 16S.
This is recorded per row (`marker_16S_source`).

## Things to keep in mind for later steps

- **9 treatments, not 10.** Press coverage described nine natural farming treatments plus a
  conventional control; the files show T1–T9. Either the control is one of T1–T9, or it is one of
  the CFS/NFS groups. The treatment table decides which comparison is the main one.
- **V3–V4 on 2 × 250.** The amplicon is roughly 460 bp, so read pairs overlap by only a few tens
  of bases. Truncation lengths must leave enough overlap to merge (decided on day 4 from the
  quality profiles).
- **NovaSeq quality scores are binned.** DADA2's default error model assumes full-resolution
  scores; with binned scores it can fit poorly. Check the learned error plots and record the
  choice made.
- **Input samples are not soil.** They are analysed alongside the soils only for question 2
  (which taxa in treated soil are also in the inputs) and excluded from soil diversity comparisons.
