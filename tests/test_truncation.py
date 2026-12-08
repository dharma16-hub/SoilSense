"""Tests for analysis/PRJEB88143/truncation.py (DADA2 truncation chooser)."""
import importlib.util
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("truncation", ROOT / "analysis/PRJEB88143/truncation.py")
tr = importlib.util.module_from_spec(_spec)
sys.modules["truncation"] = tr          # dataclasses need the module registered
_spec.loader.exec_module(tr)


def _profile(start, end, n=250):
    return np.linspace(start, end, n)


def test_choice_keeps_pairs_mergeable():
    c = tr.choose(_profile(36, 33), _profile(35, 30))
    assert c.feasible
    assert c.trunc_f + c.trunc_r == tr.INSERT + tr.VARIATION + tr.MIN_OVERLAP
    assert c.trunc_f <= 250 - tr.PRIMER_F and c.trunc_r <= 250 - tr.PRIMER_R


def test_trimming_falls_on_the_worse_read():
    good_f = tr.choose(_profile(36, 35), _profile(35, 20))     # reverse tail poor
    good_r = tr.choose(_profile(35, 20), _profile(36, 35))     # forward tail poor
    assert good_f.trunc_r < good_r.trunc_r
    assert good_f.trunc_f > good_r.trunc_f


def test_infeasible_when_reads_are_too_short():
    c = tr.choose(_profile(36, 33, n=200), _profile(35, 30, n=200))
    assert not c.feasible and "Cannot keep pairs mergeable" in c.explain()


def test_reads_binned_fastqc_module(tmp_path):
    lines = ["##FastQC\t0.12.1", ">>Basic Statistics\tpass", ">>END_MODULE",
             ">>Per base sequence quality\tpass", "#Base\tMean\tMedian"]
    lines += [f"{i}\t36.0\t37" for i in range(1, 10)]
    lines += ["10-14\t35.0\t37", "15-19\t34.5\t37"]
    lines += [">>END_MODULE"]
    p = tmp_path / "fastqc_data.txt"
    p.write_text("\n".join(lines) + "\n")
    q = tr.read_fastqc_quality(p)
    assert len(q) == 19 and q[0] == 36.0 and q[9] == q[13] == 35.0 and q[18] == 34.5


def test_reads_two_column_table(tmp_path):
    p = tmp_path / "q.tsv"
    p.write_text("position\tmean\n1\t36\n2\t35\n3\t34\n")
    assert list(tr.read_fastqc_quality(p)) == [36, 35, 34]
