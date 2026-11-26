"""The dispatcher ``python -m latex_toolkit``: commands are found from their folders, and run by name.

The tests run the dispatcher in child processes: on the package as it is, and on a copy of the package in a temporary
folder with one more command folder, which must be found without editing anything else. Nothing is mocked. What the
commands do to text is covered by their own tests.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "src"


def dispatch(*args: str, source: Path = SOURCE, stdin: str = "") -> subprocess.CompletedProcess[str]:
    """Run ``python -m latex_toolkit ARGS`` with the package from ``source``."""
    environment = os.environ | {"PYTHONPATH": str(source)}
    return subprocess.run(
        [sys.executable, "-m", "latex_toolkit", *args],
        input=stdin,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=environment,
        check=False,
    )


def test_every_command_folder_is_a_command_with_its_summary() -> None:
    """The listing names each command folder, ``_`` spelled ``-``, with its one-line summary; ``lib`` is not one."""
    listing = dispatch().stdout

    for name in ("sentence-per-line", "full-normalize", "math-dollar2latex", "mdt-sentence-per-line", "template"):
        assert f"\n  {name} " in listing
    assert "  lib " not in listing
    assert "one prose sentence per line, changing only whitespace (LaTeX)" in listing


def test_a_new_command_folder_is_found_and_runs_without_editing_a_list(tmp_path: Path) -> None:
    """A folder with ``SUMMARY`` and ``main`` in its ``__init__.py`` is listed and runs as its command."""
    copy = tmp_path / "src"
    shutil.copytree(SOURCE / "latex_toolkit", copy / "latex_toolkit", ignore=shutil.ignore_patterns("__pycache__"))
    command = copy / "latex_toolkit" / "shout_case"
    command.mkdir()
    (command / "__init__.py").write_text(
        '"""Upper-case text."""\n\n'
        "from latex_toolkit.lib.text_command import run_text_command\n\n"
        'SUMMARY = "upper-case everything (an example)"\n\n\n'
        "def main(argv=None):\n"
        '    return run_text_command(argv, transform=str.upper, description="Upper-case.", package=__package__)\n',
        encoding="utf-8",
    )

    listing = dispatch(source=copy).stdout
    done = dispatch("shout-case", "--stdin", source=copy, stdin="Some text.\n")
    usage = dispatch("shout-case", "--help", source=copy).stdout

    assert "\n  shout-case " in listing and "upper-case everything (an example)" in listing
    assert done.returncode == 0 and done.stdout == "SOME TEXT.\n"
    assert usage.startswith("usage: latex-toolkit shout-case")


def test_an_unknown_command_exits_2_and_names_the_known_ones() -> None:
    """An unknown command name is refused with exit status 2."""
    done = dispatch("frobnicate")

    assert done.returncode == 2
    assert "unknown command 'frobnicate' (known: brace-args, " in done.stderr


def test_a_command_reads_stdin_and_writes_only_the_result() -> None:
    """``python -m latex_toolkit sentence-per-line --stdin`` writes exactly the formatted text."""
    done = dispatch("sentence-per-line", "--stdin", stdin="First sentence. Second sentence.")

    assert done.returncode == 0, done.stderr
    assert done.stdout == "First sentence.\nSecond sentence."
    assert done.stderr == ""
