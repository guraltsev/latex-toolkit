"""The notes command: strip the conversation notes for a coauthor, and apply them to the version that comes back.

The functions are tested on strings, the command line on temporary files through the dispatcher.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from latex_toolkit.notes import apply_notes, strip_notes

SOURCE = Path(__file__).resolve().parents[1] / "src"

EXAMPLE = "Let $x$ be real \\toLLM{is it?} \\fromLLM{yes}. Then done.\n\\toLLM{say more here}\nNext sentence.\n"


def test_strip_removes_notes_inline_and_on_their_own_line():
    clean, groups = strip_notes(EXAMPLE)
    assert clean == "Let $x$ be real. Then done.\nNext sentence.\n"
    assert [g["kind"] for g in groups] == ["inline", "line"]
    assert groups[0]["notes"] == ["\\toLLM{is it?}", "\\fromLLM{yes}"]
    assert groups[1]["notes"] == ["\\toLLM{say more here}"]


def test_apply_on_the_clean_copy_gives_back_the_original():
    clean, groups = strip_notes(EXAMPLE)
    result, reports = apply_notes({"notes": groups}, clean)
    assert result == EXAMPLE
    assert [r["how"] for r in reports] == ["exact", "exact"]


def test_apply_follows_the_coauthors_edits_as_in_the_readme():
    clean, groups = strip_notes(EXAMPLE)
    back = "Intro added.\n" + clean.replace("Next sentence.", "Next sentence, edited.")
    result, reports = apply_notes({"notes": groups}, back)
    assert result == (
        "Intro added.\nLet $x$ be real \\toLLM{is it?} \\fromLLM{yes}. Then done.\n"
        "\\toLLM{say more here}\nNext sentence, edited.\n"
    )
    assert all(r["how"] in ("exact", "context") for r in reports)
    assert [r["line"] for r in reports] == [2, 3]


def test_notes_in_comments_and_escaped_braces():
    text = "A \\toLLM{is $\\{x\\}$ {ok}?} B.\n% \\toLLM{not a note}\n"
    clean, groups = strip_notes(text)
    assert clean == "A B.\n% \\toLLM{not a note}\n"
    assert groups[0]["notes"] == ["\\toLLM{is $\\{x\\}$ {ok}?}"]
    assert apply_notes({"notes": groups}, clean)[0] == text


def test_one_unchanged_side_is_enough_and_a_deleted_place_is_unplaced():
    text = (
        "The first part has a long sentence about the estimate of the norm \\toLLM{check C}.\n"
        "Unrelated middle line.\n"
        "A paragraph that the coauthor deletes entirely \\toLLM{gone?}.\n"
    )
    clean, groups = strip_notes(text)
    back = "The first part has a long sentence about the estimates of the norms.\nUnrelated middle line, changed.\n"
    result, reports = apply_notes({"notes": groups}, back)
    # The text after the first note is unchanged: it goes right before the period.
    assert [r["how"] for r in reports] == ["context", "unplaced"]
    assert result.startswith("The first part has a long sentence about the estimates of the norms \\toLLM{check C}.\n")
    assert "gone?" not in result


def test_both_sides_changed_goes_to_the_most_similar_line_for_review():
    text = "The first part has a long sentence about the estimate of the norm \\toLLM{check C}.\nShort.\n"
    clean, groups = strip_notes(text)
    back = "The first part has a long sentence about the estimates of the norms here.\nLonger now.\n"
    result, reports = apply_notes({"notes": groups}, back)
    assert reports[0]["how"] == "similar" and reports[0]["ratio"] >= 0.75
    assert result.startswith(
        "The first part has a long sentence about the estimates of the norms here. \\toLLM{check C}\n"
    )


def test_other_macros_can_be_named():
    clean, groups = strip_notes("A \\xnote{mine} B.\n", macros=["xnote"])
    assert clean == "A B.\n" and groups[0]["notes"] == ["\\xnote{mine}"]


def run(*args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "latex_toolkit", "notes", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=os.environ | {"PYTHONPATH": str(SOURCE)},
        check=False,
    )


def test_command_line_strip_apply_show_and_review(tmp_path):
    paper = tmp_path / "paper.tex"
    paper.write_text(EXAMPLE + "Last line \\toLLM{to be lost}.\n", encoding="utf-8")

    # strip: a clean copy and a notes file beside the paper, which is unchanged.
    done = run("strip", "paper.tex", cwd=tmp_path)
    assert done.returncode == 0, done.stderr
    assert paper.read_text(encoding="utf-8").startswith(EXAMPLE)
    clean = (tmp_path / "paper.clean.tex").read_text(encoding="utf-8")
    record = json.loads((tmp_path / "paper.notes.json").read_text(encoding="utf-8"))
    assert record["format"] == "latex-toolkit-notes/1" and len(record["notes"]) == 3
    assert "-Last line \\toLLM{to be lost}." in record["diff"]

    # show lists the places.
    assert "1. line 1: \\toLLM{is it?} \\fromLLM{yes}" in run("show", "paper.notes.json", cwd=tmp_path).stdout

    # apply to a version whose last line is gone: exit 3, a review file, a backup.
    back = tmp_path / "back.tex"
    back.write_text(clean.replace("Last line.\n", ""), encoding="utf-8")
    done = run("apply", "paper.notes.json", "back.tex", "--json", cwd=tmp_path)
    assert done.returncode == 3, done.stderr
    report = json.loads(done.stdout)
    assert [r["how"] for r in report["reports"]][2] == "unplaced"
    assert all(r["how"] in ("exact", "context") for r in report["reports"][:2])
    review = json.loads((tmp_path / "paper.notes.review.json").read_text(encoding="utf-8"))
    assert review["groups"][0]["notes"] == ["\\toLLM{to be lost}"]
    assert (tmp_path / ".backup").is_dir()
    assert back.read_text(encoding="utf-8") == EXAMPLE

    # A file that is not a notes file is an error.
    (tmp_path / "other.json").write_text("{}", encoding="utf-8")
    assert run("apply", "other.json", "back.tex", cwd=tmp_path).returncode == 1
