#!/bin/sh
# Rebuild all three PDFs from their LaTeX sources in docs/src.
# Run from the repository root:  sh docs/build.sh
set -e
cd "$(dirname "$0")/.."
export TEXINPUTS="/home/sandbox/texmf:"

# the report is one file assembled from four parts
cat docs/src/part0.tex docs/src/part1.tex docs/src/part2.tex docs/src/part3.tex > report.tex

for job in "report.tex" "docs/src/documentation.tex" "docs/src/study_guide.tex"; do
  pdflatex -interaction=nonstopmode -output-directory=docs "$job" > "/tmp/$(basename "$job" .tex).log" 2>&1 || true
  name=$(basename "$job" .tex)
  printf '%s: errors=%s pages=%s\n' "$name" \
    "$(grep -cE '^!' "/tmp/$name.log")" \
    "$(pdfinfo "docs/$name.pdf" | awk '/Pages/{print $2}')"
done
