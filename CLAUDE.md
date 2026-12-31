# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

A template for UCL Computer Science exam papers, approximating the UCL CS style (by Jens Krinke and Nicolas Gold) with the MIT `exam` LaTeX class. It is distributed under CC0 as an example for others to adapt, so keep the explanatory comments intact. The class is documented in the [exam package manual](http://mirrors.ctan.org/macros/latex/contrib/exam/examdoc.pdf).

## Build

- `./build.sh` builds a paper and a solutions PDF for every exam and delivery, as `out/EXAM-DELIVERY-Paper.pdf` and `out/EXAM-DELIVERY-Solutions.pdf`.
- `DELIVERIES=A7U ./build.sh COMP00XX-2026-MSP` builds only one exam and delivery, which is quicker.
- `latexmk -pdf COMP00XX-2026-MSP` builds one version for A7U, with solutions if `\printanswers` is uncommented.

## Tests

- `uv run tests/test_exam.py` runs all tests. It needs `uv` and a LaTeX installation with `latexmk`; the Python dependencies are declared in the script itself.
- `uv run tests/test_exam.py -k turn_over` runs the matching tests. Other pytest options also work.

The tests build temporary copies, so they never modify the repository. Some check the text of the example questions and cover page, so update them when changing that content.

## Structure

UCL requires each paper to be for exactly one module and delivery, so there are four papers: two assessment periods (`MSP` is Main Summer, `LSA` is Late Summer) for each of two deliveries (A7U and A7P).

- `COMP00XX-2026-MSP.tex` and `COMP00XX-2026-LSA.tex` hold the questions and solutions for each period, and set `\examperiod`.
- `cover.tex` is the shared cover page, with the module title and code.
- `ucl-exam.sty` is the shared formatting, `\fordelivery` and the workarounds for the `exam` class.

`build.sh` defines `\deliveries`, `\delivery`, and `\examversion` as `\printanswers` or `\noprintanswers`, on the LaTeX command line. `ucl-exam.sty` runs `\examversion` when it loads and again when the questions start, and ignores `\printanswers` in between. No source file changes during a build.

`build.sh` runs LaTeX in a temporary folder and only moves finished PDFs to `out/`, so a failed build leaves no PDF containing solutions under a misleading name, and a manual build or preview in the repository does not interfere. It stops at the first failure, including an undefined reference.

The class typesets hidden solutions and discards the result, so labels inside them are never defined but citations would still reach the bibliography. `\ignorehiddenreferences` makes references and citations do nothing there. If it does not know a citation command, the build may fail but the source is not listed in the paper.

To preview answers with a manual `latexmk` build, uncomment the `\printanswers` line. `build.sh` ignores it anywhere before the questions. Within the questions it works, so that a sample answer can be shown deliberately. The same setting controls the "With Solutions / Do Not Print" watermark.

The exam names are listed in `EXAMS` and the deliveries in `ALL_DELIVERIES`, both in `build.sh`. `\fordelivery` with a delivery that is not listed fails the build.

## Writing questions

- Marks are the optional argument to `\question`, `\part` or `\subpart` (e.g. `\subpart[5]`). They are only displayed where `\droppoints` is placed, after the question text and before the `solution` environment.
- Use `\fordelivery{A7P}{...}` for content that only one delivery should see. Totals are counted for each paper separately.
- End each question with `\droptotalpoints` to show its total.
- The number of questions and total marks on the cover page are counted automatically. If students choose which questions to answer, type them by hand instead.
- The "TURN OVER" and "CONTINUED" footers use `\facingorover`, not the class's `\oddeven`, because question page numbers restart at 1 after the cover pages.

## Proofreading

When asked to proofread an exam, follow `PROOFREADING.md`.

## Line endings

`build.sh` must have LF line endings; with CRLF it fails with `bad interpreter: /bin/sh^M`. The committed files use LF.

## Git workflow

Work and commit directly on `main` unless told otherwise; do not create a branch first.
