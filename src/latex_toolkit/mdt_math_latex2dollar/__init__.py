"""Expose command-style to dollar Markdown math conversion."""

from .mdt_math_latex2dollar import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = r"math delimiters \(...\) to $...$, \[ \] display lines to $$ (MyST Markdown)"

__all__ = ["main", "transform_text"]
