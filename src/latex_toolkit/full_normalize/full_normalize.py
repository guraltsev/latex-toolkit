r"""This module fully normalizes LaTeX syntax and prose sentence layout.

The ``transform_text(...)`` API converts dollar-delimited math, regularizes
syntax, braces parsed macro arguments and math scripts, formats prose one
sentence per line, then regularizes syntax again. The command-line interface
provides file, clipboard, and standard-stream workflows.
"""

from __future__ import annotations

from collections.abc import Sequence

from latex_toolkit.lib.text_command import run_text_command

from ..brace_args import transform_text as brace_arguments
from ..eqnum_label import transform_text as normalize_eqnum_labels
from ..math_dollar2latex import transform_text as convert_math_delimiters
from ..sentence_per_line import (
    transform_text as transform_sentences,
)
from ..syntax_regularizer import transform_text as regularize_syntax


def transform_text(source: str) -> str:
    r"""Fully normalize LaTeX syntax and prose sentence layout.

    Parameters
    ----------
    source : str
        LaTeX source in complete-document or fragment form.

    Returns
    -------
    str
        Source after dollar-to-command math conversion, syntax regularization,
        macro-argument and math-script bracing, sentence-per-line formatting,
        final syntax regularization, and equation-number label normalization.

    Raises
    ------
    RuntimeError
        The sentence formatter is unavailable or exits unsuccessfully.

    Examples
    --------
    Basic usage:

    >>> transform_text("  First with $1+\\n1=2$. Second.")
    'First with \\(1+1=2\\).\nSecond.'
    """
    # Standardize math delimiters before layout processing so display formulas
    # and inline formulas both follow the command-style source convention.
    command_delimited = convert_math_delimiters(source)

    # Establish a regular source layout and explicit parsed argument boundaries
    # before the prose formatter reads the document structure.
    regularized = regularize_syntax(command_delimited)
    braced = brace_arguments(regularized)
    sentences = transform_sentences(braced)

    # Reapply source-layout rules after the sentence formatter has rewritten
    # prose line boundaries, then place unambiguous equation labels first.
    return normalize_eqnum_labels(regularize_syntax(sentences))


def main(argv: Sequence[str] | None = None) -> int:
    """Run complete normalization on a file, the clipboard, or standard streams.

    Parameters
    ----------
    argv : sequence of str, optional
        Command-line arguments without the program name.

    Returns
    -------
    int
        Process exit status; zero indicates success.
    """
    return run_text_command(
        argv,
        transform=transform_text,
        description='Convert dollar-delimited math, regularize LaTeX syntax, brace parsed macro arguments and math scripts, put each prose sentence on its own line, then regularize syntax again.',
        package=__package__,
    )


if __name__ == "__main__":
    raise SystemExit(main())
