r"""This package provides LaTeX argument and math-script bracing."""

from .brace_args import ArgumentBracer, main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = "brace parsed macro arguments and math scripts (LaTeX)"

__all__ = ["ArgumentBracer", "main", "transform_text"]
