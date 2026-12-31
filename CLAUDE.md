# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

A template for UCL Computer Science exam papers, approximating the UCL CS style (by Jens Krinke and Nicolas Gold) with the MIT `exam` LaTeX class. It is distributed under CC0 as an example for others to adapt, so keep the `.tex` file self-contained and its explanatory comments intact. The class is documented in the [exam package manual](http://mirrors.ctan.org/macros/latex/contrib/exam/examdoc.pdf).

## Build

- `./build.sh` builds both versions with `latexmk`: `out/COMP00XX-2026-MSP-Solutions.pdf` and `out/COMP00XX-2026-MSP-Paper.pdf`. Run it from the repository root.
- `latexmk -pdf COMP00XX-2026-MSP` builds one version, with solutions if `\printanswers` is uncommented.

## Tests

- `uv run tests/test_exam.py` runs all tests. It needs `uv` and a LaTeX installation with `latexmk`; the Python dependencies are declared in the script itself.
- `uv run tests/test_exam.py -k turn_over` runs the matching tests. Other pytest options also work.

The tests build temporary copies, so they never modify the repository. Some check the text of the example questions and cover page, so update them when changing that content.

## How the two versions are produced

One source file generates both PDFs. For each version, `build.sh` defines `\examversion` as `\printanswers` or `\noprintanswers` on the LaTeX command line, and the main `.tex` file runs it. No file in the repository changes during a build.

`build.sh` runs LaTeX in a temporary folder and only moves finished PDFs to `out/`, so a failed build leaves no PDF containing solutions under a misleading name, and a manual build or preview in the repository does not interfere. It stops at the first failure, including an undefined reference.

The class typesets hidden solutions and discards the result, so labels inside them are never defined but citations would still reach the bibliography. `\ignorehiddenreferences` makes references and citations do nothing there. If it does not know a citation command, the build may fail but the source is not listed in the paper.

To preview answers with a manual `latexmk` build, uncomment the `\printanswers` line. `build.sh` overrides it, so keep the `\examversion` line after it. The same setting controls the "With Solutions / Do Not Print" watermark.

When renaming the exam file, also update `BASE` in `build.sh`. The module code also appears separately in the `\lfoot` footer and on the cover page.

## Writing questions

- Marks are the optional argument to `\question`, `\part` or `\subpart` (e.g. `\subpart[5]`). They are only displayed where `\droppoints` is placed, after the question text and before the `solution` environment.
- End each question with `\droptotalpoints` to show its total.
- The number of questions and total marks on the cover page are counted automatically. If students choose which questions to answer, type them by hand instead.
- The "TURN OVER" and "CONTINUED" footers use `\facingorover`, not the class's `\oddeven`, because question page numbers restart at 1 after the cover pages.

## Proofreading

When asked to proofread an exam, follow `PROOFREADING.md`.

## Line endings

`build.sh` must have LF line endings; with CRLF it fails with `bad interpreter: /bin/sh^M`. The committed files use LF.

## Git workflow

Work and commit directly on `main` unless told otherwise; do not create a branch first.
