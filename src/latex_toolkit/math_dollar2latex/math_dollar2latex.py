r"""This module converts dollar-delimited LaTeX math to command-style delimiters.

The ``transform_text(...)`` API accepts fragments or complete documents. Inline
``$...$`` becomes ``\(...\)``, and display ``$$...$$`` becomes ``\[...\]``.
For complete documents, only document bodies are transformed.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from latex_toolkit.lib.text_command import run_text_command


def transform_text(source: str, *, reverse: bool = False) -> str:
    r"""Convert math delimiters while preserving math contents exactly.

    Complete documents are transformed only inside top-level ``document``
    environments. Inputs without a document environment are treated as LaTeX
    fragments. Set ``reverse`` to convert command-style delimiters to dollar
    delimiters for the reverse command in this command family.

    Parameters
    ----------
    source : str
        LaTeX source in complete-document or fragment form.
    reverse : bool, optional
        Convert ``\(...\)`` and ``\[...\]`` to dollar delimiters when true.

    Returns
    -------
    str
        Source with recognized target math delimiters replaced.

    Examples
    --------
    Basic usage:

    >>> transform_text("Inline $x$ and display $$y$$.")
    'Inline \\(x\\) and display \\[y\\].'

    Reverse conversion:

    >>> transform_text(r"Inline \(x\) and display \[y\].", reverse=True)
    'Inline $x$ and display $$y$$.'
    """
    if not source:
        return source

    nodes = _parse(source)
    if nodes is None:
        return source

    # Preserve complete-document preambles, while treating standalone input as
    # a fragment whose full contents belong to the transformation scope.
    document_bodies = [
        node.nodelist
        for node in nodes
        if type(node).__name__ == "LatexEnvironmentNode"
        and node.environmentname == "document"
    ]
    scopes = document_bodies or [nodes]

    # Derive edits from parsed math nodes so escaped dollars and literal text
    # cannot be mistaken for delimiters. Edits affect delimiters only.
    edits: list[tuple[int, int, str]] = []
    for scope in scopes:
        _collect_delimiter_edits(source, scope, reverse, edits)

    transformed = source
    for start, end, replacement in sorted(set(edits), reverse=True):
        transformed = transformed[:start] + replacement + transformed[end:]
    return transformed


def main(argv: Sequence[str] | None = None) -> int:
    """Run the conversion on a file, the clipboard, or standard streams.

    Parameters
    ----------
    argv : sequence of str, optional
        Command-line arguments without the program name.

    Returns
    -------
    int
        Process exit status; zero indicates success.
    """
    return run_text_command(
        argv,
        transform=transform_text,
        description=r"Convert $...$ and $$...$$ to \(...\) and \[...\].",
        package=__package__,
    )


# Parsing and source transformation


def _parse(source: str) -> Any | None:
    """Parse source, returning ``None`` when node spans are incomplete."""
    from pylatexenc.latexnodes.parsers import LatexGeneralNodesParser
    from pylatexenc.latexwalker import LatexWalker

    nodes, _ = LatexWalker(source).parse_content(LatexGeneralNodesParser())
    if nodes is None:
        return None

    # Tolerant parsing may produce incomplete nodes whose source boundaries are
    # unsafe to edit. Leave such input unchanged.
    pending = list(nodes)
    visited: set[int] = set()
    while pending:
        node = pending.pop()
        if id(node) in visited:
            continue
        visited.add(id(node))
        if getattr(node, "pos", None) is None or getattr(node, "pos_end", None) is None:
            return None
        children = getattr(node, "nodelist", None)
        if children is not None:
            pending.extend(children)
        arguments = getattr(getattr(node, "nodeargd", None), "argnlist", ()) or ()
        pending.extend(argument for argument in arguments if argument is not None)
    return nodes


def _collect_delimiter_edits(
    source: str,
    nodes: Any,
    reverse: bool,
    edits: list[tuple[int, int, str]],
) -> None:
    """Collect delimiter-only edits from parsed math nodes in one scope."""
    for node in nodes:
        if type(node).__name__ == "LatexMathNode":
            math_source = source[node.pos : node.pos_end]
            inline = getattr(node, "displaytype", None) == "inline"
            if reverse:
                delimiters = (
                    (r"\(", r"\)", "$", "$") if inline else (r"\[", r"\]", "$$", "$$")
                )
            else:
                delimiters = (
                    ("$", "$", r"\(", r"\)") if inline else ("$$", "$$", r"\[", r"\]")
                )
            opening, closing, new_opening, new_closing = delimiters
            if math_source.startswith(opening) and math_source.endswith(closing):
                edits.append((node.pos, node.pos + len(opening), new_opening))
                edits.append((node.pos_end - len(closing), node.pos_end, new_closing))
            continue

        children = getattr(node, "nodelist", ()) or ()
        _collect_delimiter_edits(source, children, reverse, edits)
        arguments = getattr(getattr(node, "nodeargd", None), "argnlist", ()) or ()
        for argument in arguments:
            if argument is not None:
                _collect_delimiter_edits(source, (argument,), reverse, edits)
