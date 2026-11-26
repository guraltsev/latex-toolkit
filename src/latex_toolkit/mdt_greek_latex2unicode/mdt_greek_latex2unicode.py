"""Convert recognized LaTeX math macros inside MyST Markdown math."""

from collections.abc import Sequence

from latex_toolkit.lib.markdown import greek_latex_to_unicode_text
from latex_toolkit.lib.text_command import run_text_command


def transform_text(source: str) -> str:
    """Convert recognized LaTeX math macros only inside Markdown math spans.

    Parameters
    ----------
    source : str
        MyST Markdown source.

    Returns
    -------
    str
        Source with recognized math macros converted to Unicode symbols.
    """
    return greek_latex_to_unicode_text(source)


def main(argv: Sequence[str] | None = None) -> int:
    """Run Markdown LaTeX macro conversion in a selected input mode."""
    return run_text_command(
        argv,
        transform=transform_text,
        description="Convert recognized LaTeX math macros inside Markdown math.",
        package=__package__,
        file_kind="MyST Markdown",
    )
