r"""This package exposes the complete LaTeX normalization transformation pipeline."""

from .full_normalize import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = "all of math-dollar2latex, syntax-regularizer, brace-args, sentence-per-line, eqnum-label (LaTeX)"

__all__ = ["main", "transform_text"]
