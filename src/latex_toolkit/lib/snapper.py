"""Find sentence boundaries between words with the ``snapper`` sentence formatter.

``snapper`` (the snapper-fmt package) knows abbreviations (``i.e.``, ``e.g.``,
``cf.``, ``Fig. 2``, ``et al.``, ``Dr.``), initials and decimals. It is used
only as an oracle: the caller passes words, and gets back where sentences end;
the caller writes the line breaks into its own source, so nothing snapper
changes besides whitespace can reach the output.

Usage and API
-------------
``sentence_breaks(paragraphs, file_format=...)`` takes paragraphs as lists of
words and returns, for each gap between two words, whether a sentence ends
there. A missing or failing ``snapper`` raises ``RuntimeError``; output that
does not match the input raises ``ValueError``.

Implementation Approach
-----------------------
The words are joined with single spaces, the paragraphs with blank lines (for
LaTeX inside a ``document`` environment), and sent to ``snapper`` with an
unlimited line width. Its output is aligned with that input character by
character: whitespace it adds inside a word is ignored, any other difference
is an error, and a line break in a gap marks a sentence boundary.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path


def sentence_breaks(paragraphs: Sequence[Sequence[str]], *, file_format: str) -> list[list[bool]]:
    """Return, for each gap between consecutive words of each paragraph, whether a sentence ends there.

    Parameters
    ----------
    paragraphs : sequence of sequence of str
        Paragraphs, each a list of words; a word contains no whitespace.
    file_format : str
        ``"latex"`` (LaTeX prose) or ``"plaintext"``.

    Returns
    -------
    list of list of bool
        For each paragraph, one value per gap (``len(words) - 1`` values).

    Raises
    ------
    RuntimeError
        ``snapper`` is not installed or fails.
    ValueError
        ``snapper``'s output differs from its input in more than whitespace.

    Examples
    --------
    Basic usage:

    >>> sentence_breaks([["One", "e.g.", "this.", "Two."]], file_format="plaintext")
    [[False, False, True]]
    """
    # Build the input, remembering where each gap is.
    prefix, suffix = ("\\begin{document}\n", "\n\\end{document}\n") if file_format == "latex" else ("", "\n")
    pieces = [prefix]
    gap_at: dict[int, tuple[int, int]] = {}
    position = len(prefix)
    for number, words in enumerate(paragraphs):
        if number:
            pieces.append("\n\n")
            position += 2
        for index, word in enumerate(words):
            if index:
                gap_at[position] = (number, index - 1)
                pieces.append(" ")
                position += 1
            pieces.append(word)
            position += len(word)
    pieces.append(suffix)
    sent = "".join(pieces)
    returned = _run_snapper(sent, file_format)

    # Align the output with the input: the same characters in the same order;
    # a line break in a gap is a sentence boundary.
    breaks = [[False] * max(len(words) - 1, 0) for words in paragraphs]
    i = j = 0
    while i < len(sent):
        if sent[i].isspace():
            end_sent = i
            while end_sent < len(sent) and sent[end_sent].isspace():
                end_sent += 1
            end_returned = j
            while end_returned < len(returned) and returned[end_returned].isspace():
                end_returned += 1
            if i in gap_at:
                number, gap = gap_at[i]
                breaks[number][gap] = "\n" in returned[j:end_returned]
            i, j = end_sent, end_returned
            continue
        while j < len(returned) and returned[j].isspace():
            j += 1  # snapper puts a space before ~ after an abbreviation: not a gap of the input
        if j >= len(returned) or returned[j] != sent[i]:
            raise ValueError("the sentence formatter changed the text")
        i += 1
        j += 1
    if returned[j:].strip():
        raise ValueError("the sentence formatter added text")
    return breaks


def _run_snapper(text: str, file_format: str) -> str:
    """Return ``snapper``'s formatting of ``text``."""
    completed = subprocess.run(
        [str(_find_snapper()), "--format", file_format, "--max-width", "0"],
        input=text.encode("utf-8"),
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        message = completed.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"snapper failed with exit code {completed.returncode}: {message}")
    return completed.stdout.decode("utf-8", errors="replace")


def _find_snapper() -> Path:
    """Locate the ``snapper`` program installed with the snapper-fmt package."""
    # Prefer the interpreter's own scripts folder, so an environment that is
    # not activated still finds the snapper installed next to this package.
    scripts = Path(sys.executable).parent
    for candidate in (scripts / "snapper.exe", scripts / "snapper", scripts / "Scripts" / "snapper.exe"):
        if candidate.is_file():
            return candidate
    located = shutil.which("snapper")
    if located is None:
        raise RuntimeError("snapper is not installed; run: latex-toolkit install")
    return Path(located)
