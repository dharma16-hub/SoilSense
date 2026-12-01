#!/usr/bin/env bash
# Step 1 — retrieve raw reads and run metadata for ONE BioProject.
# ENA mirrors INSDC (SRA/ENA/DDBJ) and serves direct FASTQ links, which is simpler
# than prefetch/fasterq-dump; the SRA Toolkit route is kept as a fallback.
set -euo pipefail
source "$(dirname "$0")/config/pipeline.env"
mkdir -p "$WORKDIR/raw"
cd "$WORKDIR"

FIELDS="run_accession,sample_accession,sample_alias,sample_title,library_layout,instrument_model,fastq_ftp,fastq_md5,read_count"
curl -sS "https://www.ebi.ac.uk/ena/portal/api/filereport?accession=${ACCESSION}&result=read_run&fields=${FIELDS}&format=tsv" \
  > run_table.tsv
echo "Runs found: $(($(wc -l < run_table.tsv) - 1))"
echo ">>> Inspect run_table.tsv: split 16S vs ITS runs into runs_${MARKER}.txt (one run accession per line)."

if [[ ! -s "runs_${MARKER}.txt" ]]; then
  echo "Create runs_${MARKER}.txt before downloading." >&2; exit 1
fi

# Download + verify checksums
tail -n +2 run_table.tsv | while IFS=$'\t' read -r run _ _ _ _ _ ftp md5 _; do
  grep -qx "$run" "runs_${MARKER}.txt" || continue
  IFS=';' read -ra urls <<< "$ftp"; IFS=';' read -ra sums <<< "$md5"
  for i in "${!urls[@]}"; do
    f="raw/$(basename "${urls[$i]}")"
    [[ -s "$f" ]] || curl -sS -o "$f" "https://${urls[$i]}"
    echo "${sums[$i]}  $f" | md5sum -c --quiet
  done
done
# Fallback: prefetch --option-file runs_${MARKER}.txt && fasterq-dump --split-files --outdir raw <run>
echo "Downloaded to $WORKDIR/raw"
