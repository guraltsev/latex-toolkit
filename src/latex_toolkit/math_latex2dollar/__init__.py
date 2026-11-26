r"""This package provides LaTeX-delimiter to dollar-math transformation workflows."""

from .math_latex2dollar import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = r"math delimiters \(...\) to $...$ and \[...\] to $$...$$ (LaTeX)"

__all__ = ["main", "transform_text"]
