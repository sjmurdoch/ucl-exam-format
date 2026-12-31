# Styling the MIT exam class to match UCL practice

This example shows how to approximate the UCL exam style using the MIT exam class.

It's not perfect, and in particular doesn't have the same cover-page formatting utilities as the CS style, but it is hopefully a helpful starting point.

The documentation for the [exam package](http://mirrors.ctan.org/macros/latex/contrib/exam/examdoc.pdf) will give some useful guidance.

## Building the exam

You need a LaTeX installation with `latexmk`, such as TeX Live or MacTeX. Run `./build.sh` from this folder to create two PDFs from the same source file:

- `out/COMP00XX-2026-MSP-Paper.pdf` is the exam paper, without solutions.
- `out/COMP00XX-2026-MSP-Solutions.pdf` includes the solutions, and has a "Do Not Print" watermark.

The script deletes the previous PDFs first and stops if there is a LaTeX error or an undefined reference. Always check that the paper has no solutions in it before you send it to anyone.

## Adapting the template

- Edit the cover page and questions in `COMP00XX-2026-MSP.tex`. If you rename this file, change `BASE` in `build.sh` to match.
- The module code is in two places: the cover page and the page footer (`\lfoot`).
- The cover page counts the questions and marks automatically. If students choose which questions to answer, type these numbers by hand instead.
- To see solutions while you are writing, uncomment the `\printanswers` line. `build.sh` still leaves them out of the paper.
- PDFs in the main folder and everything in `out/` are ignored by git, so that solutions are not published by accident. The `.tex` file contains the solutions too, so keep the repository for a real exam private.

## Proofreading

[PROOFREADING.md](PROOFREADING.md) has instructions that you can give to an AI agent to proofread your exam. The agent will see the questions and solutions, so only use a service that you are allowed to share unreleased exams with.

## Tests

If you change the template itself, run `uv run tests/test_exam.py` to check it. This needs [uv](https://docs.astral.sh/uv/). Some tests look for the text of the example questions, so they will fail once you replace those with your own.

## Questions and licence

If you have any questions, let me know.

You are welcome to use it for your own work, without restriction, and so it is distributed under the <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a> license.

*-- Steven Murdoch, December 2026*
