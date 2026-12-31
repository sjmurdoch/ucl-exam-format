# Styling the MIT exam class to match UCL practice

This example shows how to approximate the UCL exam style using the MIT exam class.

It's not perfect, and in particular doesn't have the same cover-page formatting utilities as the CS style, but it is hopefully a helpful starting point.

The documentation for the [exam package](http://mirrors.ctan.org/macros/latex/contrib/exam/examdoc.pdf) will give some useful guidance.

## Building the exam

You need a LaTeX installation with `latexmk`, such as TeX Live or MacTeX. Each exam paper is for exactly one delivery of the module (A7U or A7P) in one assessment period, so `./build.sh` creates four papers in `out/`:

| | A7U | A7P |
|---|---|---|
| Main Summer | `COMP00XX-2026-MSP-A7U-Paper.pdf` | `COMP00XX-2026-MSP-A7P-Paper.pdf` |
| Late Summer | `COMP00XX-2026-LSA-A7U-Paper.pdf` | `COMP00XX-2026-LSA-A7P-Paper.pdf` |

Each paper has a matching `-Solutions.pdf`, which includes the solutions and has a "Do Not Print" watermark.

To build only one assessment period, name it: `./build.sh COMP00XX-2026-MSP`. To build only one delivery, use `DELIVERIES=A7U ./build.sh`.

The script deletes the previous PDFs that it is about to build, and stops if there is a LaTeX error or an undefined reference. Always check that the papers have no solutions in them before you send them to anyone.

## Adapting the template

- Write the questions in `COMP00XX-2026-MSP.tex` (Main Summer) and `COMP00XX-2026-LSA.tex` (Late Summer). Each file also sets its assessment period.
- Set the module title and code, cohorts and instructions in `cover.tex`, which all the papers share. The delivery is filled in automatically, and the module code and delivery are also in the page footer.
- Both deliveries get the same questions unless you say otherwise. To include something for one delivery only, use `\fordelivery{A7P}{...}` around it, including its marks and solution. Verbatim text and code listings do not work inside it.
- If you rename the exam files or add another, change `EXAMS` in `build.sh`. If your deliveries are not A7U and A7P, change `ALL_DELIVERIES` in `build.sh`.
- The cover page counts the questions and marks automatically for each paper. If students choose which questions to answer, type these numbers by hand instead.
- To see solutions while you are writing, uncomment the `\printanswers` line. `build.sh` still leaves them out of the papers. A manual build shows the A7U paper; to see another, change `\delivery` in `ucl-exam.sty`.
- To show a sample answer to students deliberately, use `{\printanswers \begin{solution}...\end{solution}}` within the questions. The braces stop it from affecting later solutions.
- PDFs in the main folder and everything in `out/` are ignored by git, so that solutions are not published by accident. The `.tex` files contain the solutions too, so keep the repository for a real exam private.

## Proofreading

[PROOFREADING.md](PROOFREADING.md) has instructions that you can give to an AI agent to proofread your exam. The agent will see the questions and solutions, so only use a service that you are allowed to share unreleased exams with.

## Tests

If you change the template itself, run `uv run tests/test_exam.py` to check it. This needs [uv](https://docs.astral.sh/uv/). Some tests look for the text of the example questions, so they will fail once you replace those with your own.

## Questions and licence

If you have any questions, let me know.

You are welcome to use it for your own work, without restriction, and so it is distributed under the <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a> license.

*-- Steven Murdoch, December 2026*
