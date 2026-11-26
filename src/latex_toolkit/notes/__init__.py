r"""This package takes the author's notes to and from the LLM out of a LaTeX file and puts them back."""

from .notes import apply_notes, main, strip_notes

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = "take \\toLLM/\\fromLLM notes out of a file (for a coauthor) and put them back later"

__all__ = ["apply_notes", "main", "strip_notes"]
