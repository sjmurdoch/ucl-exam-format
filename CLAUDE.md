# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

A template for UCL Computer Science exam papers, approximating the UCL CS style (by Jens Krinke and Nicolas Gold) with the MIT `exam` LaTeX class. It is distributed under CC0 as an example for others to adapt, so keep the `.tex` file self-contained and its explanatory comments intact. The class is documented in the [exam package manual](http://mirrors.ctan.org/macros/latex/contrib/exam/examdoc.pdf).

## Build

- `./build.sh` builds both versions with `latexmk`: `out/COMP00XX-2025-MSP-Solutions.pdf` and `out/COMP00XX-2025-MSP-Paper.pdf`. Run it from the repository root.
- `latexmk -pdf COMP00XX-2025-MSP` builds one version, with or without solutions according to the current `printanswers.tex`.

There are no automated tests. To check a change, run the build and confirm that the solutions are absent from the Paper PDF and present in the Solutions PDF, for example with `pdftotext`.

## How the two versions are produced

One source file generates both PDFs. `build.sh` overwrites `printanswers.tex` with `\printanswers` for the solutions build, then with a blank line for the paper build, and the main `.tex` file inputs it. Do not put content in `printanswers.tex`.

The `\printanswers` line directly above `\input{printanswers.tex}` in the main file must stay commented out when running `build.sh`. If it is active, it overrides the empty `printanswers.tex` and the Paper PDF, intended for students, contains the solutions. The same setting controls the "With Solutions / Do Not Print" watermark.

When renaming the exam file, also update `BASE` in `build.sh`. The module code also appears separately in the `\lfoot` footer and on the cover page.

## Writing questions

- Marks are the optional argument to `\question`, `\part` or `\subpart` (e.g. `\subpart[5]`). They are only displayed where `\droppoints` is placed, after the question text and before the `solution` environment.
- End each question with `\droptotalpoints` to show its total.
- The number of questions and total marks on the cover page are typed by hand, so update them when questions or marks change.

## Line endings

`build.sh` must have LF line endings; with CRLF it fails with `bad interpreter: /bin/sh^M`. The committed files use LF.

## Git workflow

Work and commit directly on `main` unless told otherwise; do not create a branch first.
