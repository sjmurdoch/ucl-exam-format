# /// script
# requires-python = ">=3.11"
# dependencies = ["pypdf>=5", "pytest>=8", "pytest-xdist>=3.6"]
# ///
"""Tests for the exam template and build.sh.

Run all:  uv run tests/test_exam.py
Run one:  uv run tests/test_exam.py -k turn_over

Every test works in a temporary copy, so the repository is never modified. Tests of what appears in
the PDFs run LaTeX; tests of build.sh's error handling use a fake latexmk, which is faster and lets
them fail or be interrupted at an exact point.
"""

import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest
from pypdf import PdfReader

REPO = Path(__file__).resolve().parent.parent
BASE = re.search(r"^BASE=(\S+)$", (REPO / "build.sh").read_text(), re.M).group(1)
SOLUTIONS = [
    "Solution can go here",
    "The solution for the subpart",
    "And here is the solution for the part",
    "Solution to the question",
]
WATERMARK = "Do Not Print"

# Records the switch it was given, then fails or hangs if this is the chosen build (1 or 2).
FAKE_LATEXMK = r"""#!/bin/sh
cat printanswers.tex >> calls
n=$(wc -l < calls)
if [ "$n" -eq "$FAKE_BUILD" ]; then
    case "$FAKE_ACTION" in
        fail) exit 12 ;;
        hang) : > hanging; exec sleep 60 ;;
    esac
fi
for name; do :; done  # the last argument is the exam name
cp printanswers.tex "$name.pdf"
"""


class Exam:
    """A temporary copy of the template."""

    def __init__(self, path: Path):
        self.path = path
        (path / "out").mkdir(parents=True)
        for name in ("build.sh", "printanswers.tex", f"{BASE}.tex"):
            shutil.copy(REPO / name, path)
        self.tex = path / f"{BASE}.tex"
        self.switch = path / "printanswers.tex"
        self.root_pdf = path / f"{BASE}.pdf"
        self.paper = path / "out" / f"{BASE}-Paper.pdf"
        self.solutions = path / "out" / f"{BASE}-Solutions.pdf"
        self.env = dict(os.environ)

    def replace(self, old: str, new: str) -> None:
        source = self.tex.read_text()
        assert source.count(old) == 1, f"expected exactly one {old!r} in {self.tex.name}"
        self.tex.write_text(source.replace(old, new))

    def set_questions(self, body: str) -> None:
        source = self.tex.read_text()
        start = source.index(r"\begin{questions}") + len(r"\begin{questions}")
        end = source.index(r"\end{questions}")
        self.tex.write_text(f"{source[:start]}\n{body}\n{source[end:]}")

    def fake_latexmk(self, action: str = "", build: int = 0) -> None:
        bin_dir = self.path / "bin"
        bin_dir.mkdir()
        (bin_dir / "latexmk").write_text(FAKE_LATEXMK)
        (bin_dir / "latexmk").chmod(0o755)
        self.env |= {
            "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            "FAKE_ACTION": action,
            "FAKE_BUILD": str(build),
        }

    def run(self) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["./build.sh"],
            cwd=self.path,
            env=self.env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            timeout=120,
        )

    def start(self) -> subprocess.Popen:
        """Start a build with stdin left open, so that a prompt would wait as in a terminal."""
        return subprocess.Popen(
            ["./build.sh"],
            cwd=self.path,
            env=self.env,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )

    def build(self) -> None:
        result = self.run()
        assert result.returncode == 0, result.stdout[-3000:]


def wait_for(path: Path) -> None:
    deadline = time.monotonic() + 30
    while not path.exists():
        assert time.monotonic() < deadline, f"{path.name} never appeared"
        time.sleep(0.02)


def kill(process: subprocess.Popen) -> None:
    if process.poll() is None:
        os.killpg(process.pid, signal.SIGKILL)
    process.communicate()


def pages(pdf: Path) -> list[str]:
    return [" ".join(page.extract_text().split()) for page in PdfReader(pdf).pages]


def text(pdf: Path) -> str:
    return " ".join(pages(pdf))


def assert_no_answers(pdf: Path) -> None:
    content = text(pdf)
    assert [s for s in [*SOLUTIONS, WATERMARK] if s in content] == []


def assert_has_answers(pdf: Path) -> None:
    content = text(pdf)
    assert [s for s in [*SOLUTIONS, WATERMARK] if s not in content] == []


@pytest.fixture
def exam(tmp_path):
    # A space in the path checks the quoting in build.sh
    return Exam(tmp_path / "my exam")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """The template as it stands, built once and shared by read-only tests."""
    exam = Exam(tmp_path_factory.mktemp("built") / "my exam")
    exam.build()
    return exam


# Keep the tests that share the build on one worker, so that it is only built once
shares_build = pytest.mark.xdist_group("built")


# --- The template as it stands ---


@shares_build
def test_paper_has_no_answers(built):
    assert_no_answers(built.paper)


@shares_build
def test_solutions_have_every_answer_and_watermark(built):
    assert_has_answers(built.solutions)


@shares_build
def test_pdf_left_in_root_is_the_paper(built):
    assert_no_answers(built.root_pdf)


@shares_build
def test_build_leaves_sources_unchanged(built):
    assert built.switch.read_bytes() == b""
    assert built.tex.read_bytes() == (REPO / built.tex.name).read_bytes()


@shares_build
@pytest.mark.parametrize("version", ["paper", "solutions"])
def test_cover_page_totals(built, version):
    cover = pages(getattr(built, version))[0]
    assert "Answer all TWO questions." in cover
    assert "A maximum of 13 marks is available." in cover


@shares_build
def test_marks_are_displayed(built):
    content = text(built.paper)
    for expected in (
        "[5 marks]",
        "[3 marks]",
        "[4 marks]",
        "[1 mark]",
        "[Total for Question 1: 12 marks]",
        "[Total for Question 2: 1 mark]",
    ):
        assert expected in content


@shares_build
@pytest.mark.parametrize("version", ["paper", "solutions"])
def test_no_unresolved_values(built, version):
    assert "??" not in text(getattr(built, version))


# --- Switching answers on and off ---


def test_uncommented_printanswers_does_not_reach_paper(exam):
    exam.replace("%\\printanswers\n", "\\printanswers\n")
    exam.build()
    assert_no_answers(exam.paper)
    assert_has_answers(exam.solutions)


def test_leftover_switch_does_not_reach_paper(exam):
    exam.switch.write_text("\\printanswers\n")
    exam.build()
    assert_no_answers(exam.paper)
    assert exam.switch.read_bytes() == b""


def test_rebuild_picks_up_changes(exam):
    exam.build()
    exam.replace("Another subpart", "Changed subpart")
    exam.build()
    assert "Changed subpart" in text(exam.paper)
    assert "Changed subpart" in text(exam.solutions)
    assert_no_answers(exam.paper)


def test_latex_error_only_in_paper_does_not_leak_answers(exam):
    off = r"\DraftwatermarkOptions{stamp=false}"
    exam.replace(off, off + r"\undefinedmacro")
    assert exam.run().returncode != 0
    assert_has_answers(exam.solutions)
    assert not exam.paper.exists()
    assert exam.switch.read_bytes() == b""


def test_latex_error_does_not_wait_for_input(exam):
    exam.replace("Another subpart", r"\undefinedmacro")
    process = exam.start()
    try:
        assert process.wait(timeout=30) != 0
    finally:
        kill(process)
    assert exam.switch.read_bytes() == b""


def test_build_works_after_an_interrupted_build(exam):
    process = exam.start()
    try:
        wait_for(exam.path / f"{BASE}.log")
        os.killpg(process.pid, signal.SIGINT)
        assert process.wait(timeout=30) != 0
    finally:
        kill(process)
    exam.build()
    assert_no_answers(exam.paper)
    assert_has_answers(exam.solutions)


def test_leftover_latex_files_do_not_block_the_build(exam):
    (exam.path / f"{BASE}.aux").write_text("\\undefinedmacro\n")
    exam.build()
    assert_no_answers(exam.paper)


def test_solution_can_refer_to_a_label_inside_it(exam):
    exam.replace(
        "Solution can go here",
        r"Solution can go here \begin{equation}\label{eq:a}x=1\end{equation}"
        r" See \eqref{eq:a} on page~\pageref{eq:a}.",
    )
    exam.build()
    assert "See (1) on page 1." in text(exam.solutions)
    assert_no_answers(exam.paper)


def test_question_cannot_refer_to_a_label_inside_a_solution(exam):
    exam.replace("Another subpart", r"See~\ref{hidden}")
    exam.replace("Solution can go here", r"\label{hidden}Solution can go here")
    assert exam.run().returncode != 0
    assert not exam.paper.exists()


def test_undefined_reference_fails_the_build(exam):
    exam.replace("Another subpart", r"See question~\ref{nolabel}")
    assert exam.run().returncode != 0
    assert not exam.paper.exists()


def test_symbols_print_as_typed(exam):
    exam.replace("Another subpart", "Test a < b, c > d, e | f")
    exam.build()
    assert "a < b, c > d, e | f" in text(exam.paper)


# --- build.sh error handling, with a fake latexmk ---


def test_builds_solutions_then_paper(exam):
    exam.fake_latexmk()
    exam.build()
    assert exam.solutions.read_text() == "\\printanswers\n"
    assert exam.paper.read_text() == "\\noprintanswers\n"


@pytest.mark.parametrize("build", [1, 2])
def test_failed_build_stops_and_removes_old_pdfs(exam, build):
    exam.fake_latexmk("fail", build)
    for pdf in (exam.root_pdf, exam.paper, exam.solutions):
        pdf.write_text("old")
    assert exam.run().returncode == 12
    assert len((exam.path / "calls").read_text().splitlines()) == build
    assert not exam.paper.exists()
    assert not exam.root_pdf.exists()
    assert exam.solutions.exists() == (build == 2)
    assert exam.switch.read_bytes() == b""


@pytest.mark.parametrize("build", [1, 2])
@pytest.mark.parametrize("sig", [signal.SIGHUP, signal.SIGINT, signal.SIGTERM])
def test_interrupted_build_resets_switch(exam, sig, build):
    exam.fake_latexmk("hang", build)
    process = exam.start()
    try:
        wait_for(exam.path / "hanging")
        assert exam.switch.read_bytes() != b""
        # Signal the whole group, as a terminal does for Ctrl-C
        os.killpg(process.pid, sig)
        assert process.wait(timeout=30) == 128 + sig
    finally:
        kill(process)
    assert exam.switch.read_bytes() == b""
    assert not exam.paper.exists()


# --- Cover page totals ---


@pytest.mark.parametrize(
    ("count", "word"), [(1, "ONE"), (3, "THREE"), (10, "TEN"), (11, "11")]
)
def test_totals_follow_the_questions(exam, count, word):
    exam.set_questions("\n".join([r"\question[7] Text \droppoints"] * count))
    exam.build()
    cover = pages(exam.paper)[0]
    assert f"Answer all {word} questions." in cover
    assert f"A maximum of {7 * count} marks is available." in cover


# --- Page-turn footers, for double-sided printing ---


@pytest.mark.parametrize(
    ("covers", "turns"),
    [
        (1, ["CONTINUED", "TURN OVER", "CONTINUED"]),
        (2, ["TURN OVER", "CONTINUED", "TURN OVER"]),
        (3, ["CONTINUED", "TURN OVER", "CONTINUED"]),
    ],
)
def test_turn_over_footers(exam, covers, turns):
    exam.replace(r"\end{coverpages}", "\\newpage Extra cover\n" * (covers - 1) + r"\end{coverpages}")
    exam.set_questions(r"\question[1] One \newpage Two \newpage Three \newpage Four \droppoints")
    exam.build()
    body = pages(exam.paper)[covers:]
    assert len(body) == 4
    for page, turn in zip(body, turns):
        other = "CONTINUED" if turn == "TURN OVER" else "TURN OVER"
        where = "over page" if turn == "TURN OVER" else "on next page"
        assert turn in page
        assert other not in page
        assert f"[Question 1 continues {where}]" in page
    assert "END OF PAPER" in body[-1]
    assert "TURN OVER" not in body[-1] and "CONTINUED" not in body[-1]
    assert ["[Question 1 continues]" in page for page in body] == [False, True, True, True]


# --- Repository state ---


def test_answers_are_off_in_the_repository():
    assert (REPO / "printanswers.tex").read_bytes() == b""
    assert not re.search(r"^\s*\\printanswers", (REPO / f"{BASE}.tex").read_text(), re.M)


@pytest.mark.parametrize(
    "name", ["build.sh", ".gitignore", "out/.gitignore", "README.md", f"{BASE}.tex"]
)
def test_line_endings_are_lf(name):
    assert b"\r" not in (REPO / name).read_bytes()


def test_build_script_is_executable():
    assert os.access(REPO / "build.sh", os.X_OK)


def test_generated_files_are_ignored_by_git(tmp_path):
    (tmp_path / "out").mkdir()
    for name in (".gitignore", "out/.gitignore"):
        shutil.copy(REPO / name, tmp_path / name)
    # Leave out the user's own ignore rules, which could hide a missing entry
    env = os.environ | {"GIT_CONFIG_GLOBAL": os.devnull, "XDG_CONFIG_HOME": str(tmp_path)}
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, env=env, check=True)
    ignored = [
        f"{BASE}.pdf",
        f"{BASE}.aux",
        f"{BASE}.log",
        f"out/{BASE}-Paper.pdf",
        f"out/{BASE}-Solutions.pdf",
    ]
    kept = ["out/.gitignore", "figures/diagram.pdf", f"{BASE}.tex", "printanswers.tex"]
    result = subprocess.run(
        ["git", "check-ignore", "--no-index", *ignored, *kept],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
    )
    assert result.stdout.splitlines() == ignored


if __name__ == "__main__":
    # At most four workers, so that LaTeX builds do not overload the machine
    workers = str(min(4, os.cpu_count() or 1))
    options = ["-n", workers, "--dist", "loadgroup", "-p", "no:cacheprovider"]
    sys.exit(pytest.main([__file__, *options, *sys.argv[1:]]))
