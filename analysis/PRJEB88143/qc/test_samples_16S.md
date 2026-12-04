# QC of two 16S test samples (5 December 2026)

Before importing all 54 samples, two were run through FastQC 0.74+galaxy1 and MultiQC on
usegalaxy.eu (history "PRJEB88143 16S") to check the data and choose settings.

| Sample | Run | System | Read pairs | GC | Duplicate reads |
|---|---|---|---|---|---|
| T1_R1 | ERR14823032 | Natural farming (no mulch, Ghanjeevamrit 2.5 t/ha) | ~0.5 M | 58% (R1), 56% (R2) | 91.6%, 91.2% |
| CFS1_1 | ERR14822986 | Conventional | ~0.1 M | 58%, 57% | 83.4%, 89.0% |

## Findings

- **Base quality is high throughout.** Mean Phred score stays above 30 at every position in all
  four files; the lowest (a reverse read) declines from about 34 to about 30 near base 250. Little
  or no quality truncation is needed, which matters because the expected read overlap is only
  about 35 bases (`parameters.md`).
- **Adapter content is low**, at most about 2.4% of reads by the read end. In some files it starts
  near base 50, meaning a small fraction of very short inserts (likely primer dimers or off-target
  products). Plan: a 3′ adapter trim in Cutadapt alongside primer removal, then DADA2's length and
  merge filters.
- **High duplication is expected** for amplicon data (many identical copies of the same region)
  and is not corrected.
- **Sequencing depth varies about five-fold** between these two samples. Depth will be handled
  before diversity comparisons (rarefaction to a recorded depth and seed, with a sensitivity check).

## Next

Import all 54 16S runs (`../runs_16S.txt`) as a paired collection, then run the same QC on all of
them before trimming.
