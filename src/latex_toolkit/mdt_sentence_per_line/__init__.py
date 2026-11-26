"""Expose MyST Markdown sentence-per-line formatting."""

from .mdt_sentence_per_line import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = "one prose sentence per line in paragraphs (MyST Markdown)"

__all__ = ["main", "transform_text"]
