#!/bin/sh

# Stop if a build fails, so a leftover PDF is never published as the paper
set -e

BASE=COMP00XX-2025-MSP

rm -f "${BASE}.pdf" "out/${BASE}-Solutions.pdf" "out/${BASE}-Paper.pdf"

printf '%s\n' '\printanswers' > printanswers.tex
latexmk -pdf "${BASE}"
mv "${BASE}.pdf" "out/${BASE}-Solutions.pdf"

# printf because sh's echo can turn \n into a newline
printf '%s\n' '\noprintanswers' > printanswers.tex
latexmk -pdf "${BASE}"
cp "${BASE}.pdf" "out/${BASE}-Paper.pdf"
