r"""This package provides public LaTeX syntax regularization workflows."""

from .syntax_regularizer import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = "regularize source layout: spacing, line breaks, environments (LaTeX)"

__all__ = ["main", "transform_text"]
