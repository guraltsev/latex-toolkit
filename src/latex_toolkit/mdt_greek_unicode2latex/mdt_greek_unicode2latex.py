"""Convert recognized Unicode symbols inside MyST Markdown TeX math."""

from collections.abc import Sequence

from latex_toolkit.lib.markdown import greek_unicode_to_latex_text
from latex_toolkit.lib.text_command import run_text_command


def transform_text(source: str) -> str:
    """Convert recognized Unicode symbols only inside Markdown math spans.

    Parameters
    ----------
    source : str
        MyST Markdown source.

    Returns
    -------
    str
        Source with recognized math symbols converted to LaTeX macros.
    """
    return greek_unicode_to_latex_text(source)


def main(argv: Sequence[str] | None = None) -> int:
    """Run Markdown Unicode symbol conversion in a selected input mode."""
    return run_text_command(
        argv,
        transform=transform_text,
        description="Convert recognized Unicode math symbols inside Markdown math.",
        package=__package__,
        file_kind="MyST Markdown",
    )
