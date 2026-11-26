"""Preservation-focused transformations of LaTeX and MyST Markdown source, one package per command.

The commands run as ``latex-toolkit COMMAND`` (the root program of the
checkout) or ``python -m latex_toolkit COMMAND``; ``latex_toolkit.cli`` finds
them. Each command package also exposes ``transform_text(...)`` for Python
callers.
"""
