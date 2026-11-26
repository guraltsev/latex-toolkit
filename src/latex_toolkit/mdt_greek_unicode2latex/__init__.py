"""Expose Unicode symbol to LaTeX conversion for MyST math."""

from .mdt_greek_unicode2latex import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = "greek-unicode2latex inside math (MyST Markdown)"

__all__ = ["main", "transform_text"]
