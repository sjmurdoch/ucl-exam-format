#!/bin/sh

# Stop if a build fails, so that a broken paper is never published
set -e

BASE=COMP00XX-2026-MSP

cd "$(dirname "$0")"

# Build in a temporary folder, away from the files of any manual build or preview
WORK=$(mktemp -d "${TMPDIR:-/tmp}/exam.XXXXXX")

# Always leave printanswers.tex empty, even if the build fails or is interrupted
trap ': > printanswers.tex; rm -rf "${WORK}"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

# Usage: build VERSION SWITCH
# -Werror rejects undefined references. -interaction and -halt-on-error stop at a LaTeX error
# instead of asking what to do.
build() {
    # printf because sh's echo can turn \n into a newline
    printf '%s\n' "$2" > printanswers.tex
    latexmk -pdf -Werror -interaction=nonstopmode -halt-on-error \
        -outdir="${WORK}" -auxdir="${WORK}" -jobname="${BASE}-$1" "${BASE}"
    mv "${WORK}/${BASE}-$1.pdf" out/
}

rm -f "out/${BASE}-Solutions.pdf" "out/${BASE}-Paper.pdf"
build Solutions '\printanswers'
build Paper '\noprintanswers'
