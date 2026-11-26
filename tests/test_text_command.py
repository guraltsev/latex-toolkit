"""The command line that every command for text shares: in place with a backup, -o, -B, modes, errors.

The tests call a real command's ``main`` (math-dollar2latex, and sentence-per-line for line endings) on files in a
temporary folder; the clipboard is replaced by an in-memory one. What each command does to the text is covered by its
own tests.
"""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from latex_toolkit.math_dollar2latex import main as dollar2latex
from latex_toolkit.sentence_per_line import main as sentence_per_line


def test_input_is_changed_in_place_after_a_backup(tmp_path: Path) -> None:
    """``COMMAND INPUT`` rewrites INPUT and keeps the original in ``.backup/`` beside it."""
    paper = tmp_path / "paper.tex"
    paper.write_text("Inline $x$.", encoding="utf-8")

    assert dollar2latex([str(paper)]) == 0

    assert paper.read_text(encoding="utf-8") == "Inline \\(x\\)."
    (backup,) = (tmp_path / ".backup").iterdir()
    assert backup.name.startswith("paper.tex.") and backup.read_text(encoding="utf-8") == "Inline $x$."


def test_output_keeps_the_input_and_no_backup_skips_the_backup(tmp_path: Path) -> None:
    """``-o OUTPUT`` leaves INPUT as it is; ``-B`` rewrites INPUT without a backup."""
    paper = tmp_path / "paper.tex"
    paper.write_text("Inline $x$.", encoding="utf-8")

    assert dollar2latex([str(paper), "-o", str(tmp_path / "out.tex")]) == 0
    assert paper.read_text(encoding="utf-8") == "Inline $x$."
    assert (tmp_path / "out.tex").read_text(encoding="utf-8") == "Inline \\(x\\)."
    assert dollar2latex([str(paper), "-B"]) == 0
    assert paper.read_text(encoding="utf-8") == "Inline \\(x\\)."
    assert not (tmp_path / ".backup").exists()


def test_without_arguments_the_clipboard_is_transformed(monkeypatch: pytest.MonkeyPatch) -> None:
    """No input and no mode transforms the clipboard text."""
    copied: list[str] = []
    monkeypatch.setitem(sys.modules, "pyperclip", SimpleNamespace(paste=lambda: "Inline $x$.", copy=copied.append))

    assert dollar2latex([]) == 0
    assert copied == ["Inline \\(x\\)."]


@pytest.mark.parametrize(
    "arguments",
    [
        pytest.param(["paper.tex", "--stdin"], id="input-and-stdin"),
        pytest.param(["--clipboard", "--stdin"], id="clipboard-and-stdin"),
        pytest.param(["--stdin", "-o", "out.tex"], id="stdin-and-output"),
    ],
)
def test_conflicting_modes_are_a_wrong_command_line(arguments: list[str]) -> None:
    """Two sources, or an output without a file, exit with status 2."""
    with pytest.raises(SystemExit) as stopped:
        dollar2latex(arguments)

    assert stopped.value.code == 2


def test_a_missing_input_is_reported_in_one_line(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A file that cannot be read exits with status 1 and a message naming the command, without a traceback."""
    assert dollar2latex([str(tmp_path / "missing.tex")]) == 1

    err = capsys.readouterr().err
    assert err.startswith("latex-toolkit math-dollar2latex: ") and "missing.tex" in err and "Traceback" not in err


def test_sentence_per_line_keeps_crlf_line_endings_of_a_file(tmp_path: Path) -> None:
    """A CRLF file stays CRLF, also on the new lines."""
    paper = tmp_path / "paper.tex"
    paper.write_bytes(b"First sentence. Second sentence.\r\nThird one.\r\n")

    assert sentence_per_line([str(paper), "-B"]) == 0
    assert paper.read_bytes() == b"First sentence.\r\nSecond sentence.\r\nThird one.\r\n"
