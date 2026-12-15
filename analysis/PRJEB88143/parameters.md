# Parameters and the reason for each

Every processing choice for PRJEB88143, with why it was made. Updated as each step is done.
Galaxy server: usegalaxy.eu, history "PRJEB88143 16S".

## 16S primers (checked 5 December 2026)

The paper names its primers but gives no sequences (see `methods_from_paper.md`). The candidates
from its reference 31 (Klindworth *et al.* 2013) were checked against the first bases of the raw
reads of sample T1_R1 (run ERR14823032), forward and reverse, in Galaxy's dataset preview.

| Read | Primer found | Sequence | Position | Evidence |
|---|---|---|---|---|
| R1 | S-D-Bact-0341-b-S-17 (341F) | `CCTACGGGNGGCWGCAG` | base 1 | Reads .1, .3, .4 begin `CCTACGGGTGGCTGCAG`, `CCTACGGGAGGCAGCAG`, `CCTACGGGCGGCAGCAG` |
| R2 | S-D-Bact-0785-a-A-21 (785R) | `GACTACHVGGGTATCTAATCC` | base 1 | Reads .2, .4, .6, .7 match exactly at every degenerate position; read .1 has one mismatch |

Consequences:

- **Primers are still in the reads**, so they must be removed before DADA2. Left in, their
  degenerate positions (N, W, H, V) would be read as biological variation and inflate ASV counts.
- **No heterogeneity spacer**: both primers start at base 1, so a 5′-anchored trim is appropriate
  (Cutadapt `-g ^…` / `-G ^…`), discarding read pairs where the primer is not found.
- Amplicon 341–785 is about 465 bp with primers, about 427 bp without. With 2 × 250 reads minus
  17 and 21 primer bases (233 + 229 = 462 bases), the overlap is about 35 bases before any
  quality truncation. Truncation on day 4 must keep forward + reverse length ≥ 427 + 12
  (DADA2's minimum overlap) or pairs will not merge.

## Quality score encoding

The quality lines use only `F`, `:` and `,` (Phred 37, 25, 11): NovaSeq binned scores, as
expected. DADA2's default error model is fit on full-resolution scores; the learned error plots
will be checked on day 4 and any adjustment recorded here.

## Truncation lengths (worked out 8 December 2026, to confirm on Sunday)

`truncation.py` chooses DADA2's `truncLen` so that pairs stay mergeable: forward + reverse must
cover the ~427-base insert, a 20-base allowance for longer V3–V4 inserts, and DADA2's 12-base
minimum overlap, i.e. 459 bases. After primer removal the reads offer only 233 + 229 = 462.

Run on quality curves like the two test samples (forward ~36 → 33, reverse ~34 → 30), it gives
**truncLen = 233, 226**: no forward truncation and 3 bases off the reverse read. In other words,
this design leaves almost no room for quality truncation.

Consequence for day 4: quality control has to come from **maxEE** (expected-error filtering, e.g.
`maxEE = 2, 2`) rather than from cutting tails. Truncating "where quality drops", as many tutorials
do, would silently discard every pair from taxa with longer inserts and bias the community.
Confirm with `truncation.py` on the FastQC data of all 54 samples, and record the read-tracking
table (pairs kept at each step); a merge rate far below ~80% means the lengths are wrong.

## What was run on Galaxy (12–13 December 2026)

All 54 16S samples were imported with fasterq-dump (54 read pairs, none failed; single-end and
"other" outputs empty, as expected for paired data).

### Cutadapt (Galaxy wrapper, paired collection)

| Setting | Value | Reason |
|---|---|---|
| R1 5′ adapter (`-g`) | `CCTACGGGNGGCWGCAG` (341F) | Confirmed at base 1 of the reads on 5 Dec |
| R2 5′ adapter (`-G`) | `GACTACHVGGGTATCTAATCC` (785R) | Confirmed at base 1 of the reads on 5 Dec |
| IUPAC wildcards | matched (Cutadapt default) | N, W, H, V are degenerate primer positions |
| Discard untrimmed reads | yes | A pair without the primer is off-target or junk |
| Minimum length | 50 | Drops very short inserts (primer dimers seen in QC) |

The planned 3′ adapter trim was dropped: adapter read-through occurred in at most ~2.4% of reads
(very short inserts), and those pairs cannot merge, so DADA2 removes them anyway.

### DADA2 filterAndTrim (Galaxy, DADA2 1.38.0)

| Setting | Forward | Reverse | Reason |
|---|---|---|---|
| trimLeft / trimRight | 0 / 0 | 0 / 0 | Primers already removed by Cutadapt |
| truncLen | 232 | 226 | Keeps 458 bases, ~31 overlap over the ~427-base insert (`truncation.py` gave 233/226; one base of margin so reads one base short are not discarded) |
| maxEE | 2 | 2 | Quality control by expected errors, since there is no room to truncate tails |
| maxN, minLen, minQ | 0, 20, 0 | 0, 20, 0 | Defaults |

Spot check: ERR14822382 kept 94,586 of 107,240 pairs (88%); ERR14822424 kept 100,992 of
127,644 (79%). The full read-tracking table will be added once the ASV table is built.

### Error model (learnErrors, defaults): a known NovaSeq artefact

The learned error curves are **not monotonic**. For most substitutions the fitted rate follows the
observed points at low quality, then dips to about 10⁻⁵–10⁻⁶ near Q 30 and rises again at Q 37.
Real error rates cannot rise with quality; the dip comes from NovaSeq's binned quality scores
(only Q 11, 25 and 37 occur, as seen in the raw reads), which leave the loess fit unconstrained
between the bins.

Decision: proceed with the default model, because Galaxy's DADA2 wrapper offers no alternative
error function, and record it. The artefact mainly affects calls of rare variants; community-level
comparisons are expected to be robust, but this is an assumption. **Sensitivity check for later:**
rerun `learnErrors` in R with a monotonic error function (the binned-quality modification
discussed in DADA2 issue #1307) and compare ASV counts and PERMANOVA results.

### Merging, chimeras and taxonomy (13–15 December 2026)

| Step (Galaxy) | Setting | Reason |
|---|---|---|
| mergePairs | defaults (minOverlap 12, maxMismatch 0) | Truncation left ~31 bases of overlap |
| makeSequenceTable | — | Lengths bimodal at ~402–408 and ~422–428 bases, few elsewhere; no length filter applied |
| removeBimeraDenovo | method "consensus" | DADA2 default for per-sample inference; ran ~9 h |
| assignTaxonomy | SILVA 138, minBoot 50, no species, seed 42 | Standard 16S reference; 50 is DADA2's default bootstrap cut-off |

Result: 58,353 ASVs, 8,549,230 reads in 54 samples (38,997 to 459,049 per sample).
SILVA assigned a phylum to 96.6% of ASVs and a genus to 39.7%. Tables are committed
gzipped as `asv_table.tsv.gz` (ASVs × samples, rows named by sequence) and `taxonomy.tsv.gz`.
A per-step read-tracking table was not exported from Galaxy; it remains to do.

## Still to set

- ITS primers: check the ITS reads the same way before trimming (candidates in `methods_from_paper.md`).
