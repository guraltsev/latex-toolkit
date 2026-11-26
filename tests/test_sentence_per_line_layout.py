r"""Protect what sentence-per-line may change: only whitespace, with structure on lines of its own.

The tests run ``transform_text`` with the real pylatexenc parser and the real
``snapper`` program; one test replaces snapper's process with one that changes
the text, to check the safety net. The corpus test runs over the fixtures in
``tests/fixtures/`` and the samples below and checks the whitespace-only
invariant, idempotence and that nothing is inserted. The exact choice of
sentence boundaries beyond the examples here is snapper's and out of scope.
"""

from __future__ import annotations

import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from latex_toolkit.lib import snapper
from latex_toolkit.sentence_per_line import transform_text

FIXTURES = Path(__file__).parent / "fixtures"

# Samples with the constructs the formatter must handle; with the fixtures they
# are the corpus of the invariant test.
SAMPLES = {
    "theorem": "\\begin{theorem}[Main]\\label{thm:main}\nLet $x$ be real. Then $x^2\\ge 0$.\n\\end{theorem} Some text. More text.",
    "itemize": "\\begin{itemize} \\item First item. It has two sentences.\n\\item Second item.\n\\end{itemize}",
    "indented-items": "\\begin{itemize}\n  \\item First item. Second sentence.\n  \\item Next item.\n\\end{itemize}",
    "sections": "\\section{Intro} Some text here. More text there.\n\\subsection*{Details}\\label{sec:d} Even more. Last.",
    "abbreviations": "Use i.e.\\ this, e.g.\\ that, cf.\\ those. See Fig.~2 and Thm.~\\ref{x}. Smith et al.\\ agree. Done.",
    "comments": "A sentence %comment one\ncontinues here. And another one starts. %c2\nNext.",
    "footnotes": "Done.\\footnote{A note. Another.} Next one. Text\\footnote{Attached.}, then more.",
    "displays": "We compute. Hence\n\\[ x = y. \\]\nThis ends it. Also $$ a. $$ here.",
    "attached-structure": "\\begin{enumerate}[(a)]\\item One. Two.\\item Three.\\end{enumerate}",
    "standalone": "\\maketitle\nFirst words here. Second words.\n\\bibliographystyle{plain}\n\\bibliography{refs}",
    "crlf": "\\begin{proof}\r\nFirst one. Second\r\n  one. \\end{proof}\r\n",
}


def _corpus() -> list[pytest.param]:
    """Return the fixture files and the samples as test parameters."""
    files = [pytest.param(path.read_text(encoding="utf-8"), id=path.name) for path in sorted(FIXTURES.glob("*.tex"))]
    return files + [pytest.param(text, id=name) for name, text in SAMPLES.items()]


@pytest.mark.parametrize("source", _corpus())
def test_only_whitespace_changes_and_a_second_run_changes_nothing(
    source: str, capsys: pytest.CaptureFixture[str]
) -> None:
    """The output has the input's words, whitespace exactly where the input had it, no new character, and is stable.

    Splitting at whitespace gives the same list of words exactly when no
    character changed and no whitespace appeared or vanished between two
    characters; paragraph breaks stay as many as they were.
    """
    once = transform_text(source)

    assert re.split(r"\s+", once) == re.split(r"\s+", source)
    assert once.count("%") == source.count("%")
    assert len(re.findall(r"\n[ \t]*\n", once)) == len(re.findall(r"\n[ \t]*\n", source))
    assert transform_text(once) == once
    assert capsys.readouterr().err == ""


def test_a_tie_after_an_abbreviation_gets_no_space() -> None:
    r"""``Thm.~\ref{x}`` stays exactly as written (it became ``Thm. ~\ref{x}``)."""
    assert transform_text(r"See Thm.~\ref{x} for details. Next one.") == "See Thm.~\\ref{x} for details.\nNext one."
    assert transform_text("See Fig.~2 for details. Next one.") == "See Fig.~2 for details.\nNext one."


def test_a_footnote_after_a_period_gets_no_comment_character() -> None:
    r"""``Done.\footnote{...}`` stays attached (it became ``Done.%`` and a new line)."""
    source = "Done.\\footnote{A note. Another.} Next one."

    assert transform_text(source) == "Done.\\footnote{A note.\nAnother.}\nNext one."


def test_theorem_begin_with_label_and_end_stay_on_their_own_lines() -> None:
    r"""``\begin{theorem}[..]\label{..}`` and ``\end{theorem}`` are lines of their own, the body one sentence per line."""
    assert transform_text(SAMPLES["theorem"]) == (
        "\\begin{theorem}[Main]\\label{thm:main}\n"
        "Let $x$ be real.\n"
        "Then $x^2\\ge 0$.\n"
        "\\end{theorem}\n"
        "Some text.\n"
        "More text."
    )


def test_each_item_starts_a_line_and_its_sentences_are_split() -> None:
    r"""``\begin{itemize} \item First item.`` and the items no longer run together."""
    assert transform_text(SAMPLES["itemize"]) == (
        "\\begin{itemize}\n\\item First item.\nIt has two sentences.\n\\item Second item.\n\\end{itemize}"
    )


def test_a_new_line_inside_an_indented_item_keeps_its_indentation() -> None:
    """A sentence split inside an indented line starts with the same indentation."""
    assert transform_text(SAMPLES["indented-items"]) == (
        "\\begin{itemize}\n  \\item First item.\n  Second sentence.\n  \\item Next item.\n\\end{itemize}"
    )


def test_sectioning_commands_stay_on_their_own_lines() -> None:
    r"""``\section{Intro} Some text.`` puts the text on the next line; a ``\label`` after the title stays with it."""
    assert transform_text(SAMPLES["sections"]) == (
        "\\section{Intro}\nSome text here.\nMore text there.\n\\subsection*{Details}\\label{sec:d}\nEven more.\nLast."
    )


def test_structure_lines_are_not_joined_into_prose() -> None:
    r"""``\label`` lines, ``\maketitle`` and ``\bibliography`` lines stay lines of their own."""
    assert transform_text("Text before.\n\\label{eq:x}\nAfter the label. Done.") == (
        "Text before.\n\\label{eq:x}\nAfter the label.\nDone."
    )
    assert transform_text(SAMPLES["standalone"]) == (
        "\\maketitle\nFirst words here.\nSecond words.\n\\bibliographystyle{plain}\n\\bibliography{refs}"
    )


def test_structure_attached_without_whitespace_stays_attached() -> None:
    """Where the input has no whitespace, none is added, even next to structure."""
    assert transform_text(SAMPLES["attached-structure"]) == (
        "\\begin{enumerate}[(a)]\\item One.\nTwo.\\item Three.\\end{enumerate}"
    )


def test_abbreviations_do_not_end_sentences() -> None:
    """i.e., e.g., cf., Fig.~2, Thm.~ and et al. stay inside their sentences."""
    assert transform_text(SAMPLES["abbreviations"]) == (
        "Use i.e.\\ this, e.g.\\ that, cf.\\ those.\nSee Fig.~2 and Thm.~\\ref{x}.\nSmith et al.\\ agree.\nDone."
    )


def test_a_comment_keeps_its_line_end() -> None:
    """A comment and the line end that closes it stay; the sentences around it are split."""
    assert transform_text(SAMPLES["comments"]) == (
        "A sentence %comment one\ncontinues here.\nAnd another one starts. %c2\nNext."
    )


def test_output_that_is_not_a_whitespace_change_is_refused_with_a_warning(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """If the sentence formatter returns changed text, the input comes back unchanged and stderr says why."""

    def altered(command: list[str], **kwargs: object) -> SimpleNamespace:
        text = kwargs["input"].decode("utf-8").replace("First", "Frist")  # type: ignore[attr-defined]
        return SimpleNamespace(returncode=0, stdout=text.encode("utf-8"), stderr=b"")

    monkeypatch.setattr(snapper.subprocess, "run", altered)
    source = "First sentence. Second sentence."

    assert transform_text(source) == source
    assert "warning: the sentence formatter changed the text; the text is left unchanged" in capsys.readouterr().err


def test_unbalanced_input_is_returned_unchanged_with_a_warning(capsys: pytest.CaptureFixture[str]) -> None:
    """Input that pylatexenc reports as unbalanced is not formatted, whatever the pylatexenc version."""
    source = "First sentence. Second sentence. \\end{itemize}"

    assert transform_text(source) == source
    assert "warning: the LaTeX is incomplete or unbalanced" in capsys.readouterr().err


def test_a_preamble_the_parser_rejects_does_not_stop_the_body() -> None:
    """A document whose preamble defines an unbalanced environment macro still gets its body formatted."""
    source = (
        "\\def\\be{\\begin{equation}}\n\\begin{document}\nFirst sentence. Second sentence.\n\\end{document}\n"
    )

    assert transform_text(source) == (
        "\\def\\be{\\begin{equation}}\n\\begin{document}\nFirst sentence.\nSecond sentence.\n\\end{document}\n"
    )
