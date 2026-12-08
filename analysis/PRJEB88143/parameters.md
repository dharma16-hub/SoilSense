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

## Still to set

- ITS primers: check the ITS reads the same way before trimming (candidates in `methods_from_paper.md`).
- maxEE and error-model choice: day 4, from the full MultiQC profiles and the learned error plots.
