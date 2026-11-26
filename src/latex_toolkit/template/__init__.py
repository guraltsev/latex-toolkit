r"""This package provides the template's public LaTeX text transformation."""

from .template import DocumentTransformer, main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = r"example transformation (\emph to \textbf), the starting point for a new command (LaTeX)"

__all__ = ["DocumentTransformer", "main", "transform_text"]
