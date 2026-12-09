#!/bin/sh
# Rebuild documentation.pdf and study_guide.pdf from their markdown sources,
# using the shared LaTeX preamble so they match report.pdf.
set -e
cd "$(dirname "$0")"

build() {
  name="$1"
  main="$2"
  sub="$3"

  # first line of the markdown is the document title: split it at " - "
  pandoc "$name.md" -t latex --shift-heading-level-by=-1 > "/tmp/$name.body.tex"

  {
    cat docstyle.tex
    printf '\\renewcommand{\\amzrunhead}{%s}\n' "$main"
    printf '\\begin{document}\n'
    printf '\\amzdoctitle{%s}{%s}\n' "$main" "$sub"
    cat "/tmp/$name.body.tex"
    printf '\n\\end{document}\n'
  } > "/tmp/$name.tex"

  TEXINPUTS=/home/sandbox/texmf: pdflatex -interaction=nonstopmode -output-directory=. "/tmp/$name.tex" > "/tmp/$name.log" 2>&1 || true
  TEXINPUTS=/home/sandbox/texmf: pdflatex -interaction=nonstopmode -output-directory=. "/tmp/$name.tex" > "/tmp/$name.log" 2>&1 || true
  echo "$name: errors=$(grep -cE '^!' "/tmp/$name.log") pages=$(pdfinfo "$name.pdf" | awk '/Pages/{print $2}')"
}

build documentation "Game of the Amazons" "plain-language documentation"
build study_guide "Game of the Amazons" "study guide for the viva"
