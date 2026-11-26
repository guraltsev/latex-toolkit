"""Convert recognized LaTeX math macros to Unicode symbols."""

from .greek_latex2unicode import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = "LaTeX math macros to Unicode symbols, in math only (LaTeX)"

__all__ = ["main", "transform_text"]
