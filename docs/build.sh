#!/bin/sh
# Rebuild every document in the set from source.
# Run from the repository root:  sh docs/build.sh
set -e
cd "$(dirname "$0")/.."
export TEXINPUTS="/home/sandbox/texmf:"

# the report is one file assembled from four parts
cat docs/src/part0.tex docs/src/part1.tex docs/src/part2.tex docs/src/part3.tex > report.tex

# the LaTeX documents (the report and the build guide need two passes: the first
# writes the contents file, the second reads it and fills in the page numbers)
for job in "report.tex" "docs/src/documentation.tex" "docs/src/study_guide.tex" "docs/src/team_guide.tex"; do
  name=$(basename "$job" .tex)
  passes=2
  i=0
  while [ $i -lt $passes ]; do
    pdflatex -interaction=nonstopmode -output-directory=docs "$job" > "/tmp/$name.log" 2>&1 || true
    i=$((i + 1))
  done
  printf '%s: errors=%s pages=%s\n' "$name" \
    "$(grep -cE '^!' "/tmp/$name.log")" \
    "$(pdfinfo "docs/$name.pdf" | awk '/Pages/{print $2}')"
done

# the Arabic guide is HTML: the cover figure, then Chrome prints it, then the page numbers
python3 docs/design/team_split_cover.py
google-chrome --headless=old --disable-gpu --no-sandbox --no-first-run --no-pdf-header-footer \
  --virtual-time-budget=8000 --print-to-pdf=docs/team_guide_ar.pdf \
  "file://$(pwd)/docs/src/team_guide_ar.html" > /dev/null 2>&1
python3 docs/design/stamp_pages.py
printf 'team_guide_ar: pages=%s\n' "$(pdfinfo docs/team_guide_ar.pdf | awk '/Pages/{print $2}')"
