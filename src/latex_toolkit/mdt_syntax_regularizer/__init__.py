"""Expose canonical MyST Markdown whitespace regularization."""

from .mdt_syntax_regularizer import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = "join soft-wrapped paragraph lines (MyST Markdown)"

__all__ = ["main", "transform_text"]
