#!/bin/sh

# Stop if a build fails, so a leftover PDF is never published as the paper
set -e

BASE=COMP00XX-2026-MSP

# Always leave printanswers.tex empty, even if the build fails or is interrupted
trap ': > printanswers.tex' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

# -gg starts afresh, so nothing left by an earlier build can break this one. -Werror rejects
# undefined references. The other options stop at a LaTeX error instead of asking what to do.
build() {
    latexmk -pdf -gg -Werror -interaction=nonstopmode -halt-on-error "${BASE}"
}

rm -f "${BASE}.pdf" "out/${BASE}-Solutions.pdf" "out/${BASE}-Paper.pdf"

printf '%s\n' '\printanswers' > printanswers.tex
build
mv "${BASE}.pdf" "out/${BASE}-Solutions.pdf"

# printf because sh's echo can turn \n into a newline
printf '%s\n' '\noprintanswers' > printanswers.tex
build
cp "${BASE}.pdf" "out/${BASE}-Paper.pdf"
