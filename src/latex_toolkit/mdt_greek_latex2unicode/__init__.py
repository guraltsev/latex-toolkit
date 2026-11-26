"""Expose LaTeX math macro to Unicode conversion for MyST math."""

from .mdt_greek_latex2unicode import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = "greek-latex2unicode inside math (MyST Markdown)"

__all__ = ["main", "transform_text"]
