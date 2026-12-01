"""Build a QIIME 2 paired-end manifest from a folder of *_1.fastq.gz / *_2.fastq.gz files."""
import sys
from pathlib import Path

raw, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
rows = ["sample-id\tforward-absolute-filepath\treverse-absolute-filepath"]
for f in sorted(raw.glob("*_1.fastq.gz")):
    r = f.with_name(f.name.replace("_1.fastq.gz", "_2.fastq.gz"))
    if not r.exists():
        sys.exit(f"Missing reverse read for {f.name}")
    rows.append(f"{f.name.replace('_1.fastq.gz', '')}\t{f}\t{r}")
out.write_text("\n".join(rows) + "\n")
print(f"{len(rows) - 1} samples -> {out}")
