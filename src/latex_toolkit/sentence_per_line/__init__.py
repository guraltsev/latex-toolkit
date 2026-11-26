r"""This package exposes sentence-per-line LaTeX formatting."""

from .sentence_per_line import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = "one prose sentence per line, changing only whitespace (LaTeX)"

__all__ = ["main", "transform_text"]
