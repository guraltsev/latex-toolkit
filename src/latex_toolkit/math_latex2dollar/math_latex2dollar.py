r"""This module converts command-style LaTeX math delimiters to dollar delimiters."""

from __future__ import annotations

from collections.abc import Sequence

from latex_toolkit.lib.text_command import run_text_command
from latex_toolkit.math_dollar2latex.math_dollar2latex import transform_text as _transform_text


def transform_text(source: str) -> str:
    r"""Convert ``\(...\)`` to ``$...$`` and ``\[...\]`` to ``$$...$$``.

    Complete documents are transformed only inside top-level ``document``
    environments. Inputs without a document environment are treated as LaTeX
    fragments, and math contents are preserved exactly.

    Parameters
    ----------
    source : str
        LaTeX source in complete-document or fragment form.

    Returns
    -------
    str
        Source with command-style math delimiters replaced.

    Examples
    --------
    Basic usage:

    >>> transform_text(r"Inline \(x\) and display \[y\].")
    'Inline $x$ and display $$y$$.'
    """
    return _transform_text(source, reverse=True)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the conversion on a file, the clipboard, or standard streams.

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
        description=r"Convert \(...\) and \[...\] to $...$ and $$...$$.",
        package=__package__,
    )
