#!/usr/bin/env bash
# Step 3 — QIIME 2: import -> primer removal -> DADA2 -> taxonomy -> export.
# Works for 16S (SILVA) and ITS (UNITE) depending on MARKER.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
source "$HERE/config/pipeline.env"
cd "$WORKDIR"
[[ "$FWD_PRIMER" == "TODO" ]] && { echo "Set primers in config/pipeline.env first" >&2; exit 1; }

python "$HERE/make_manifest.py" raw manifest.tsv
qiime tools import --type 'SampleData[PairedEndSequencesWithQuality]' \
  --input-path manifest.tsv --input-format PairedEndFastqManifestPhred33V2 --output-path demux.qza

qiime cutadapt trim-paired --i-demultiplexed-sequences demux.qza \
  --p-front-f "$FWD_PRIMER" --p-front-r "$REV_PRIMER" --p-discard-untrimmed \
  --p-cores "$THREADS" --o-trimmed-sequences trimmed.qza
qiime demux summarize --i-data trimmed.qza --o-visualization trimmed.qzv

qiime dada2 denoise-paired --i-demultiplexed-seqs trimmed.qza \
  --p-trunc-len-f "$TRUNC_LEN_F" --p-trunc-len-r "$TRUNC_LEN_R" \
  --p-max-ee-f "$MAX_EE_F" --p-max-ee-r "$MAX_EE_R" --p-n-threads "$THREADS" \
  --o-table table.qza --o-representative-sequences rep-seqs.qza --o-denoising-stats dada2-stats.qza
qiime metadata tabulate --m-input-file dada2-stats.qza --o-visualization dada2-stats.qzv

if [[ "$MARKER" == "16S" ]]; then CLASSIFIER="$HERE/$SILVA_CLASSIFIER"; else CLASSIFIER="$HERE/$UNITE_CLASSIFIER"; fi
qiime feature-classifier classify-sklearn --i-classifier "$CLASSIFIER" --i-reads rep-seqs.qza \
  --p-n-jobs "$THREADS" --o-classification taxonomy.qza

if [[ "$MARKER" == "16S" ]]; then
  qiime taxa filter-table --i-table table.qza --i-taxonomy taxonomy.qza \
    --p-exclude mitochondria,chloroplast --o-filtered-table table-filt.qza
else
  cp table.qza table-filt.qza
fi

mkdir -p export
qiime tools export --input-path table-filt.qza --output-path export
biom convert -i export/feature-table.biom -o export/feature-table.tsv --to-tsv
qiime tools export --input-path taxonomy.qza --output-path export
echo "Exported: $WORKDIR/export/feature-table.tsv and taxonomy.tsv"
echo "Optional cross-check: qiime diversity core-metrics (compare with 05_diversity.py output)"
