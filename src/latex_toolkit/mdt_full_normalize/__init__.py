"""Expose complete MyST Markdown normalization."""

from .mdt_full_normalize import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = "all of mdt-syntax-regularizer, mdt-math-latex2dollar, mdt-brace-args, mdt-sentence-per-line (MyST Markdown)"

__all__ = ["main", "transform_text"]
