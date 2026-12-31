#!/bin/sh

# Build a paper and a solutions PDF for every exam and delivery, or only for the exams named:
#   ./build.sh [EXAM...]
# To build only some deliveries: DELIVERIES=A7U ./build.sh

# Stop if a build fails, so that a broken paper is never published
set -e

# One .tex file for each assessment period
EXAMS="COMP00XX-2026-MSP COMP00XX-2026-LSA"
# If you change this list, also change \deliveries in ucl-exam.sty
DELIVERIES=${DELIVERIES:-A7U A7P}

cd "$(dirname "$0")"

[ $# -gt 0 ] || set -- ${EXAMS}
for exam in "$@"; do
    if [ ! -f "${exam}.tex" ]; then
        echo "build.sh: there is no exam called ${exam}.tex" >&2
        exit 1
    fi
done

# Build in a temporary folder, away from the files of any manual build or preview
WORK=$(mktemp -d "${TMPDIR:-/tmp}/exam.XXXXXX")

trap 'rm -rf "${WORK}"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

# Usage: build EXAM DELIVERY VERSION SWITCH
# SWITCH is run by ucl-exam.sty at the start of the document, so it overrides the exam's preamble.
# -Werror rejects undefined references. -interaction and -halt-on-error stop at a LaTeX error
# instead of asking what to do. -pvc- and -pv- turn off previews set in the user's configuration.
build() {
    latexmk -pdf -pvc- -pv- -usepretex="\def\delivery{$2}\def\examversion{$4}" \
        -Werror -interaction=nonstopmode -halt-on-error \
        -outdir="${WORK}" -auxdir="${WORK}" -jobname="$1-$2-$3" "$1"
    mv "${WORK}/$1-$2-$3.pdf" out/
}

# Remove all the old PDFs first, so that a failure cannot leave a mixture of old and new
for exam in "$@"; do
    for delivery in ${DELIVERIES}; do
        rm -f "out/${exam}-${delivery}-Solutions.pdf" "out/${exam}-${delivery}-Paper.pdf"
    done
done

for exam in "$@"; do
    for delivery in ${DELIVERIES}; do
        build "${exam}" "${delivery}" Solutions '\printanswers'
        build "${exam}" "${delivery}" Paper '\noprintanswers'
    done
done
