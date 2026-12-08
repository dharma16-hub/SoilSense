"""Choose DADA2 truncation lengths that keep read pairs mergeable (day 4 helper).

V3-V4 (341F-785R) on 2 x 250 reads leaves little overlap: after primer removal
the reads are 233 and 229 bases, the insert is about 427 bases and DADA2 needs
at least 12 overlapping bases to merge. Truncating each read where its quality
drops, as is usual, would lose most pairs. So the question is turned round:

    keep forward + reverse >= insert + length variation + minimum overlap,
    and among the pairs of lengths that do, cut the bases most likely to be wrong.

"Most likely to be wrong" is measured as expected errors, sum of 10^(-Q/10)
over the bases kept, using the per-position mean quality from FastQC. With a
fixed total length this places the trimming on whichever read tail is worse.

Input: one fastqc_data.txt (FastQC "RawData" output) per read direction, or a
two-column table position, mean quality. Positions are raw read positions;
the primer length is subtracted to give DADA2's truncLen, which Galaxy applies
to reads that Cutadapt has already trimmed.

Usage:
  python analysis/PRJEB88143/truncation.py --r1 R1_fastqc_data.txt --r2 R2_fastqc_data.txt
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np

PRIMER_F = 17          # CCTACGGGNGGCWGCAG (341F), confirmed on reads 5 Dec 2026
PRIMER_R = 21          # GACTACHVGGGTATCTAATCC (785R)
INSERT = 427           # 341F-785R amplicon without primers (E. coli numbering)
VARIATION = 20         # allowance for taxa with longer V3-V4 inserts
MIN_OVERLAP = 12       # DADA2 mergePairs default


def read_fastqc_quality(path: Path) -> np.ndarray:
    """Mean quality per raw position (1-based positions -> array index 0) from
    FastQC's 'Per base sequence quality' module; binned rows like '10-14' are
    expanded to every position they cover."""
    lines = Path(path).read_text().splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if l.startswith(">>Per base sequence quality"))
    except StopIteration:
        return _read_two_column(lines)
    values: dict[int, float] = {}
    for line in lines[start + 1:]:
        if line.startswith(">>END_MODULE"):
            break
        if line.startswith("#"):
            continue
        base, mean = line.split("\t")[:2]
        lo, _, hi = base.partition("-")
        for pos in range(int(lo), int(hi or lo) + 1):
            values[pos] = float(mean)
    return np.array([values[p] for p in range(1, max(values) + 1)])


def _read_two_column(lines: list[str]) -> np.ndarray:
    pairs = [l.replace(",", "\t").split("\t")[:2] for l in lines if l.strip() and l[0].isdigit()]
    pos = np.array([int(p) for p, _ in pairs])
    q = np.array([float(v) for _, v in pairs])
    out = np.full(pos.max(), np.nan)
    out[pos - 1] = q
    return out


@dataclass
class Choice:
    trunc_f: int
    trunc_r: int
    required: int
    available: int
    expected_errors_f: float
    expected_errors_r: float
    feasible: bool

    def explain(self) -> str:
        if not self.feasible:
            return (f"Cannot keep pairs mergeable: after primer removal the reads give {self.available} bases, "
                    f"but {self.required} are needed. Do not truncate (truncLen 0,0) and expect DADA2 to lose "
                    f"longer inserts, or merge with justConcatenate and say so.")
        return (f"truncLen = {self.trunc_f},{self.trunc_r}: keeps {self.trunc_f + self.trunc_r} bases, "
                f"{self.trunc_f + self.trunc_r - (self.required - MIN_OVERLAP - VARIATION)} more than the "
                f"{self.required - MIN_OVERLAP - VARIATION}-base insert (needed: {self.required}). "
                f"Expected errors kept: forward {self.expected_errors_f:.2f}, reverse {self.expected_errors_r:.2f} "
                f"per read, at mean quality.")


def _post_primer(q: np.ndarray, primer: int) -> np.ndarray:
    return q[primer:]


def choose(q_f: np.ndarray, q_r: np.ndarray, primer_f: int = PRIMER_F, primer_r: int = PRIMER_R,
           insert: int = INSERT, variation: int = VARIATION, min_overlap: int = MIN_OVERLAP) -> Choice:
    """Pick (truncLen_F, truncLen_R) in post-primer coordinates."""
    f, r = _post_primer(q_f, primer_f), _post_primer(q_r, primer_r)
    ef = np.cumsum(10 ** (-f / 10))          # expected errors of the first n bases, n = index + 1
    er = np.cumsum(10 ** (-r / 10))
    required = insert + variation + min_overlap
    available = len(f) + len(r)
    if available < required:
        return Choice(len(f), len(r), required, available, float(ef[-1]), float(er[-1]), False)
    best = None
    for tf in range(max(1, required - len(r)), len(f) + 1):
        tr = required - tf
        if not 1 <= tr <= len(r):
            continue
        cost = ef[tf - 1] + er[tr - 1]
        if best is None or cost < best[0] - 1e-12:
            best = (cost, tf, tr)
    _, tf, tr = best
    return Choice(tf, tr, required, available, float(ef[tf - 1]), float(er[tr - 1]), True)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--r1", required=True, type=Path, help="fastqc_data.txt for forward reads")
    ap.add_argument("--r2", required=True, type=Path, help="fastqc_data.txt for reverse reads")
    ap.add_argument("--insert", type=int, default=INSERT)
    ap.add_argument("--variation", type=int, default=VARIATION)
    a = ap.parse_args(argv)
    c = choose(read_fastqc_quality(a.r1), read_fastqc_quality(a.r2), insert=a.insert, variation=a.variation)
    print(c.explain())


if __name__ == "__main__":
    main()
