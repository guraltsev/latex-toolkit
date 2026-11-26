"""Convert recognized Unicode symbols in LaTeX math to LaTeX macros."""

from .greek_unicode2latex import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = "Unicode math symbols to LaTeX macros, in math only (LaTeX)"

__all__ = ["main", "transform_text"]
