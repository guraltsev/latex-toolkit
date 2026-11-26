r"""Provide public workflows for normalizing ``\\eqnum`` equation labels."""

from .eqnum_label import main, transform_text

# The one line that "latex-toolkit help" shows for this command; its presence makes the package a command.
SUMMARY = r"move display-math labels (with or without \eqnum) to one fixed place (LaTeX)"

__all__ = ["main", "transform_text"]
