#!/usr/bin/env bash
# Step 2 — read quality control. Use the MultiQC report to set TRUNC_LEN_F/R.
set -euo pipefail
source "$(dirname "$0")/config/pipeline.env"
cd "$WORKDIR"
mkdir -p qc
fastqc -t "$THREADS" -o qc raw/*.fastq.gz
multiqc -f -o qc qc
echo "Open $WORKDIR/qc/multiqc_report.html, then set truncation lengths in config/pipeline.env"
