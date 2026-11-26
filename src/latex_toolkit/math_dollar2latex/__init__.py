r"""This package provides dollar-math to LaTeX-delimiter transformation workflows."""

from .math_dollar2latex import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = r"math delimiters $...$ to \(...\) and $$...$$ to \[...\] (LaTeX)"

__all__ = ["main", "transform_text"]
