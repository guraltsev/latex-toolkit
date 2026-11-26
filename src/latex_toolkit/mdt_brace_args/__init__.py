"""Expose TeX math bracing for MyST Markdown."""

from .mdt_brace_args import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = "brace-args inside math (MyST Markdown)"

__all__ = ["main", "transform_text"]
