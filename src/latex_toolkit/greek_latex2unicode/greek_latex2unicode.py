r"""Convert recognized LaTeX math macros in math to Unicode symbols.

The ``transform_text(...)`` API supports in-memory conversion and ``main(...)``
supports file, clipboard, and standard-stream workflows. Only recognized macros in
parsed math regions are changed; prose, comments, and document preambles are
preserved.
"""

from __future__ import annotations

from collections.abc import Sequence

from latex_toolkit.greek_unicode2latex.greek_unicode2latex import transform_text as _transform_text
from latex_toolkit.lib.text_command import run_text_command


def transform_text(source: str) -> str:
    r"""Convert recognized LaTeX math macros to Unicode in math mode.

    Parameters
    ----------
    source : str
        LaTeX source in complete-document or fragment form.

    Returns
    -------
    str
        Source with recognized math macros replaced in math mode only.
    """
    return _transform_text(source, reverse=True)


def main(argv: Sequence[str] | None = None) -> int:
    """Run LaTeX math macro to Unicode conversion on a file, the clipboard, or standard streams.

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
        description="Convert recognized LaTeX math macros to Unicode symbols in math mode.",
        package=__package__,
    )
