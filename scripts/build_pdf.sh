#!/bin/sh
# Сборка статьи: Markdown → LaTeX (исходник для arXiv) и PDF (pdflatex — совместимо с arXiv).
set -e
cd "$(dirname "$0")/.."
OUT=docs/paper/build; mkdir -p "$OUT"
.venv/bin/python -I scripts/make_figures.py >/dev/null  # рисунки 1–2 рядом с .tex
{
cat <<'YAML'
---
title: "Exclusivity Without Added Value: Chiral Switches in the United States and Europe"
author: |
  Yury Sharafanovich\
  Independent researcher, Nice, France\
  ORCID: [0009-0005-1518-2067](https://orcid.org/0009-0005-1518-2067)
date: "December 2026"
geometry: margin=2.2cm
fontsize: 10pt
fontfamily: mathptmx
colorlinks: true
header-includes:
  - \usepackage{booktabs}
  - \usepackage{newunicodechar}
  - \newunicodechar{≈}{\ensuremath{\approx}}
  - \newunicodechar{→}{\ensuremath{\rightarrow}}
  - \newunicodechar{≤}{\ensuremath{\leq}}
  - \newunicodechar{−}{\ensuremath{-}}
  - \newunicodechar{×}{\ensuremath{\times}}
  - \newunicodechar{°}{\ensuremath{^\circ}}
  - \AtBeginEnvironment{longtable}{\scriptsize}
  - \usepackage{etoolbox}
  - |
    ```{=latex}
    \makeatletter\@ifundefined{KV@Gin@alt}{\define@key{Gin}{alt}{}}{}\makeatother
    ```
---
YAML
# заметка о черновике и строка заголовка из .md не нужны — заголовок в метаданных
sed -e '1d' -e '/^\*Draft v0\./d' docs/paper/paper_en.md
printf '\n\\newpage\n\n## Appendix: Tables\n\n'
sed -e '1d' docs/paper/tables.md
} > "$OUT/paper_en_full.md"
pandoc --resource-path=.:docs/paper/build --shift-heading-level-by=-1 -f markdown+lists_without_preceding_blankline "$OUT/paper_en_full.md" -s -o "$OUT/paper_en.tex" --pdf-engine=pdflatex
pandoc --resource-path=.:docs/paper/build --shift-heading-level-by=-1 -f markdown+lists_without_preceding_blankline "$OUT/paper_en_full.md" -o "$OUT/paper_en.pdf" --pdf-engine=pdflatex
echo "OK: $OUT/paper_en.pdf, $OUT/paper_en.tex (+ fig2_shift.pdf, fig1_timeline.pdf рядом с .tex)"
