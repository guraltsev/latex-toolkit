r"""Put each LaTeX prose sentence on its own source line, changing only whitespace.

The output differs from the input only in whitespace: a space or a line break
between two words may become the other, and wrapped lines of one sentence are
joined; no character is added or removed, and no whitespace appears where the
input had none. Paragraph breaks, comments (and the line end that closes
them), math, verbatim-like content, displays, and structural environments keep
their exact spelling. Structure stays on lines of its own: ``\begin{...}``
(with its optional argument and a ``\label`` after it), ``\end{...}``,
``\item`` (each item starts a line, its text follows on that line),
sectioning commands, ``\label`` lines, ``\maketitle``, ``\bibliography...``
and displays. Captions and footnotes are formatted inside. The result is
idempotent, so it also serves as a normalizer for sentence-level diffs.

Usage and API
-------------
Call ``transform_text(...)`` on a complete document (only the ``document``
body changes) or a fragment. The command line, ``latex-toolkit
sentence-per-line``, delegates to ``main(...)`` for file, clipboard and
standard-stream use.

Implementation Approach
-----------------------
The source is parsed strictly with pylatexenc; input it reports as unbalanced
or incomplete is returned unchanged with a warning. The parse divides each
scope into exact parts (blocks, structure, comments, math, footnotes) and
prose words with whitespace runs between them. Rules decide the whitespace
next to the exact parts; the whitespace between prose words is decided by the
``snapper`` sentence formatter, which sees the prose with the exact parts
replaced by placeholder words and is used only as an oracle: its output is
aligned with its input character by character, and only where it put a line
break is a line break written into the original source. A final check
compares the output with the input; if anything but whitespace differs, the
input is returned unchanged with a warning on standard error.
"""

from __future__ import annotations

import re
import sys
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Any

from latex_toolkit.lib.snapper import sentence_breaks
from latex_toolkit.lib.text_command import run_text_command

# These environments own source layout or non-prose structure: they are kept
# exactly. Captions nested in them are still found and formatted first.
_VERBATIM_ENVIRONMENTS = frozenset({"verbatim", "verbatim*", "Verbatim", "lstlisting", "minted", "comment"})
# These environments are display math: kept exactly, with the layout around them.
_DISPLAY_ENVIRONMENTS = frozenset(
    {
        "displaymath",
        "equation",
        "equation*",
        "align",
        "align*",
        "alignat",
        "alignat*",
        "gather",
        "gather*",
        "multline",
        "multline*",
        "flalign",
        "flalign*",
        "eqnarray",
        "eqnarray*",
        "dmath",
        "dmath*",
        "split",
    }
)
# These environments contain structure whose line layout is the author's.
_STRUCTURAL_ENVIRONMENTS = frozenset(
    {
        "tabular",
        "tabular*",
        "tabularx",
        "longtable",
        "array",
        "table",
        "table*",
        "figure",
        "figure*",
        "tikzpicture",
        "picture",
        "algorithmic",
        "thebibliography",
    }
)
# Sectioning commands: a structure line with their arguments (and a \label after them).
_SECTIONING_MACROS = frozenset(
    {"part", "chapter", "section", "subsection", "subsubsection", "paragraph", "subparagraph"}
)
# Commands that stand on a line of their own.
_STANDALONE_MACROS = frozenset(
    {
        "maketitle",
        "tableofcontents",
        "listoffigures",
        "listoftables",
        "appendix",
        "frontmatter",
        "mainmatter",
        "backmatter",
        "bibliography",
        "bibliographystyle",
        "printbibliography",
        "newpage",
        "clearpage",
        "cleardoublepage",
    }
)


class _Unsafe(Exception):
    """The source cannot be formatted safely; the caller leaves it unchanged."""


@dataclass(frozen=True)
class _TextMacro:
    """A caption or footnote: its span, the span of its text argument, and that argument's parse."""

    start: int
    end: int
    content_start: int
    content_end: int
    kind: str
    nodes: Any


@dataclass
class _Part:
    """One piece of a scope: ``ws`` (decided), ``word`` (prose), or an exact kind.

    The exact kinds are ``block`` (kept, divides sentences), ``structure``
    (kept, on a line of its own) and ``inline`` (kept, a word of its sentence);
    ``detail`` says which (``comment``, ``math``, ``footnote``, ``item``, ...).
    """

    kind: str
    text: str
    detail: str = ""
    decision: str = "exact"  # for ws: exact, space or newline


def transform_text(source: str) -> str:
    r"""Put each prose sentence on its own line, changing only whitespace.

    Complete documents are formatted only inside top-level ``document``
    environments; input without one is a fragment. Input that is not safe to
    format (unbalanced or incomplete LaTeX, or a result that would differ in
    more than whitespace) is returned unchanged, with a warning on standard
    error.

    Parameters
    ----------
    source : str
        LaTeX source, a complete document or a fragment.

    Returns
    -------
    str
        The source with line breaks at sentence boundaries and around
        structure, and wrapped sentences joined.

    Raises
    ------
    RuntimeError
        The ``snapper`` program is missing or fails.

    Examples
    --------
    Basic usage:

    >>> transform_text("First sentence. Second sentence.")
    'First sentence.\nSecond sentence.'

    Abbreviations and ties stay:

    >>> transform_text(r"See Thm.~\ref{a}, e.g. here. Done.")
    'See Thm.~\\ref{a}, e.g. here.\nDone.'
    """
    if not source.strip():
        return source
    newline = "\r\n" if "\r\n" in source else "\n"
    try:
        result = _format_source(source, newline)
    except _Unsafe as unsafe:
        _warn(f"{unsafe}; the text is left unchanged")
        return source

    # The safety net: whatever happened above, never return more than a
    # whitespace change.
    problem = _whitespace_only_problem(source, result)
    if problem is not None:
        _warn(f"{problem}; the text is left unchanged")
        return source
    return result


def main(argv: Sequence[str] | None = None) -> int:
    """Run the formatter on a file, the clipboard, or standard streams.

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
        description=(
            "Put each LaTeX prose sentence on its own source line. Only whitespace changes; structure "
            r"(\begin, \end, \item, \section, \label lines, displays) stays on lines of its own."
        ),
        package=__package__,
        keep_newlines=True,
    )


# Scopes: the document body or the fragment, and the captions and footnotes inside


def _format_source(source: str, newline: str) -> str:
    """Format the document bodies of ``source``, or all of it when it is a fragment."""
    try:
        nodes = _parse(source)
    except _Unsafe:
        # A preamble the parser rejects (macro definitions with unbalanced
        # environments) need not stop the body: format the body if it parses.
        body = _document_body_by_search(source)
        if body is None:
            raise
        start, end = body
        text = source[start:end]
        return source[:start] + _format_nodes(text, _parse(text), 0, len(text), newline) + source[end:]

    bodies = [
        node.nodelist
        for node in nodes
        if type(node).__name__ == "LatexEnvironmentNode" and node.environmentname == "document"
    ]
    if not bodies:
        return _format_nodes(source, nodes, 0, len(source), newline)
    for body in reversed(bodies):
        formatted = _format_nodes(source, body, body.pos, body.pos_end, newline)
        source = source[: body.pos] + formatted + source[body.pos_end :]
    return source


def _document_body_by_search(source: str) -> tuple[int, int] | None:
    r"""Return the span between the first ``\begin{document}`` and the last ``\end{document}``, if both exist."""
    begin = re.search(r"\\begin\s*\{document\}", source)
    ends = list(re.finditer(r"\\end\s*\{document\}", source))
    if begin is None or not ends or ends[-1].start() < begin.end():
        return None
    return begin.end(), ends[-1].start()


def _format_nodes(source: str, nodes: Iterable[Any], start: int, end: int, newline: str) -> str:
    """Return ``source[start:end]``, whose parse is ``nodes``, formatted one sentence per line."""
    parts = _parts_of(source, nodes, start, end, newline)
    _decide_by_rules(parts)
    _decide_by_snapper(parts)
    return _assemble(parts, newline)


def _text_macro(source: str, node: Any) -> _TextMacro | None:
    """Return the caption or footnote that ``node`` is, with the span of its text argument, or ``None``."""
    if type(node).__name__ != "LatexMacroNode" or node.macroname not in {"caption", "footnote"}:
        return None
    arguments = [argument for argument in (getattr(node.nodeargd, "argnlist", ()) or ()) if argument is not None]
    mandatory = next(
        (argument for argument in reversed(arguments) if source[argument.pos : argument.pos + 1] == "{"), None
    )
    if mandatory is None:
        return None
    return _TextMacro(
        start=node.pos,
        end=_trimmed_end(source, node.pos, node.pos_end),
        content_start=mandatory.pos + 1,
        content_end=mandatory.pos_end - 1,
        kind=node.macroname,
        nodes=mandatory.nodelist,
    )


def _formatted_macro(source: str, macro: _TextMacro, newline: str) -> str:
    """Return a caption or footnote invocation with its text formatted (and the notes inside it)."""
    content = _format_nodes(source, macro.nodes, macro.content_start, macro.content_end, newline)
    return source[macro.start : macro.content_start] + content + source[macro.content_end : macro.end]


def _with_formatted_macros(source: str, node: Any, start: int, end: int, newline: str) -> str:
    """Return ``source[start:end]`` (an exact block) with the captions and footnotes inside it formatted."""
    found: list[_TextMacro] = []

    def visit(child: Any) -> None:
        """Collect the outermost text macros below one node, outside verbatim."""
        if type(child).__name__ == "LatexEnvironmentNode" and child.environmentname in _VERBATIM_ENVIRONMENTS:
            return
        macro = _text_macro(source, child)
        if macro is not None:
            found.append(macro)
            return
        for grandchild in getattr(child, "nodelist", ()) or ():
            if grandchild is not None:
                visit(grandchild)
        for argument in getattr(getattr(child, "nodeargd", None), "argnlist", ()) or ():
            if argument is not None:
                visit(argument)

    visit(node)
    text = source[start:end]
    for macro in sorted(found, key=lambda item: item.start, reverse=True):
        text = (
            text[: macro.start - start]
            + _formatted_macro(source, macro, newline)
            + text[macro.end - start :]
        )
    return text


# One scope: parts, whitespace decisions, assembly


def _parts_of(source: str, nodes: Iterable[Any], start: int, end: int, newline: str) -> list[_Part]:
    """Return ``source[start:end]`` as parts: exact ranges from the parse, and the words and whitespace between."""
    # Each range: start, end, kind, detail, and the text it is written as.
    ranges: list[tuple[int, int, str, str, str | None]] = []

    def block_around_display(node: Any) -> None:
        """Add display math with the layout whitespace around it (within the scope)."""
        left, right = _expand_display_whitespace(source, node.pos, node.pos_end)
        ranges.append((max(left, start), min(right, end), "block", "display", None))

    def visit(node: Any) -> None:
        """Collect the exact ranges of one parser node and its children."""
        node_type = type(node).__name__
        macro = _text_macro(source, node)
        if macro is not None:
            ranges.append((macro.start, macro.end, "inline", macro.kind, _formatted_macro(source, macro, newline)))
            return
        if node_type == "LatexCommentNode":
            ranges.append((node.pos, node.pos_end, "inline", "comment", None))
            return
        if node_type == "LatexMathNode":
            if getattr(node, "displaytype", None) == "display":
                block_around_display(node)
            else:
                ranges.append((node.pos, node.pos_end, "inline", "math", None))
            return
        if node_type == "LatexEnvironmentNode":
            name = node.environmentname
            if name in _DISPLAY_ENVIRONMENTS:
                block_around_display(node)
                return
            if name in _STRUCTURAL_ENVIRONMENTS or name in _VERBATIM_ENVIRONMENTS:
                text = None if name in _VERBATIM_ENVIRONMENTS else _with_formatted_macros(
                    source, node, node.pos, node.pos_end, newline
                )
                ranges.append((node.pos, node.pos_end, "block", "environment", text))
                return
            if name == "math":
                ranges.append((node.pos, node.pos_end, "inline", "math", None))
                return
            # Any other environment: its \begin and \end lines are structure,
            # its body is prose of this scope.
            begin = re.match(
                r"\\begin\s*\{[^{}]*\}(?:\[[^\[\]]*\]|\{[^{}]*\})*(?:[ \t]*\\label\{[^{}]*\})?", source[node.pos :]
            )
            closing = re.search(r"\\end\s*\{[^{}]*\}$", source[node.pos : node.pos_end])
            if begin is not None:
                ranges.append((node.pos, node.pos + begin.end(), "structure", "begin", None))
            if closing is not None:
                ranges.append((node.pos + closing.start(), node.pos_end, "structure", "end", None))
        if node_type == "LatexMacroNode":
            name = node.macroname
            macro_end = _trimmed_end(source, node.pos, node.pos_end)
            if name in {"verb", "Verb"}:
                ranges.append((node.pos, macro_end, "inline", "verb", None))
                return
            if name == "par":
                ranges.append((node.pos, macro_end, "block", "par", None))
                return
            if name == "item":
                ranges.append((node.pos, macro_end, "structure", "item", None))
                return
            if name in _SECTIONING_MACROS or name in _STANDALONE_MACROS:
                label = re.match(r"[ \t]*\\label\{[^{}]*\}", source[macro_end:end])
                unit_end = macro_end + (label.end() if label else 0)
                text = _with_formatted_macros(source, node, node.pos, unit_end, newline)
                ranges.append((node.pos, unit_end, "structure", name, text))
                return
            if name == "label" and _alone_on_its_line(source, node.pos, macro_end):
                ranges.append((node.pos, macro_end, "structure", "label", None))
                return
        for child in getattr(node, "nodelist", ()) or ():
            if child is not None:
                visit(child)
        for argument in getattr(getattr(node, "nodeargd", None), "argnlist", ()) or ():
            if argument is not None:
                visit(argument)

    for node in nodes:
        visit(node)

    # Blank lines are paragraph breaks: kept exactly, with the spaces around them.
    blank_lines = re.compile(r"[ \t]*(?:\r?\n[ \t]*){2,}")
    ranges.extend((m.start(), m.end(), "block", "paragraph", None) for m in blank_lines.finditer(source, start, end))

    # Keep the outermost of nested ranges; ranges that cross each other become
    # one block, kept exactly as it is.
    exact: list[list[Any]] = []
    for range_start, range_end, kind, detail, text in sorted(ranges, key=lambda item: (item[0], -item[1])):
        if range_start >= range_end:
            continue
        if exact and range_start < exact[-1][1]:
            if range_end > exact[-1][1]:
                exact[-1][1:] = [range_end, "block", "merged", None]
            continue
        exact.append([range_start, range_end, kind, detail, text])

    # The text between exact ranges is words and the whitespace between them.
    parts: list[_Part] = []
    cursor = start
    for range_start, range_end, kind, detail, text in exact:
        parts += _words_and_whitespace(source[cursor:range_start])
        parts.append(_Part(kind, source[range_start:range_end] if text is None else text, detail))
        cursor = range_end
    parts += _words_and_whitespace(source[cursor:end])
    return parts


def _words_and_whitespace(text: str) -> list[_Part]:
    """Split prose text into ``word`` and ``ws`` parts."""
    return [_Part("ws" if piece[0].isspace() else "word", piece) for piece in re.findall(r"\s+|\S+", text)]


def _decide_by_rules(parts: list[_Part]) -> None:
    """Decide the whitespace next to exact parts; leave the rest (``undecided``) to the sentence formatter."""
    for index, part in enumerate(parts):
        if part.kind != "ws":
            continue
        before = parts[index - 1] if index > 0 else None
        after = parts[index + 1] if index + 1 < len(parts) else None
        has_newline = "\n" in part.text
        if before is None or after is None or "block" in (before.kind, after.kind):
            part.decision = "exact"  # the edges of a scope, and the layout around blocks
        elif before.detail == "comment" or after.detail == "comment":
            part.decision = "exact"  # a comment keeps its line, and the line end that closes it
        elif before.detail == "item":
            part.decision = "exact"  # the text of an item follows \item on its line
        elif "structure" in (before.kind, after.kind):
            part.decision = "newline"
        elif "footnote" in (before.detail, after.detail):
            part.decision = "exact" if has_newline else "newline"
        elif "caption" in (before.detail, after.detail) and has_newline:
            part.decision = "exact"
        else:
            part.decision = "undecided"


def _decide_by_snapper(parts: list[_Part]) -> None:
    """Decide the remaining whitespace from the sentence boundaries that ``snapper`` finds."""
    # Each run of prose between blocks and structure is one paragraph of
    # words. Exact parts become placeholder words and ties (~) letters, so that
    # only the prose decides; adjacent parts without whitespace form one word.
    placeholder = {"math": "SPLTMATH", "comment": "SPLTCOMMENT", "verb": "SPLTVERB"}
    paragraphs: list[list[str]] = [[]]
    gaps: list[list[int]] = [[]]  # the index of the ws part of each gap
    for index, part in enumerate(parts):
        if part.kind in ("block", "structure"):
            paragraphs.append([])
            gaps.append([])
            continue
        if part.kind == "ws":
            if paragraphs[-1] and index + 1 < len(parts) and parts[index + 1].kind not in ("block", "structure"):
                gaps[-1].append(index)
                paragraphs[-1].append("")
            continue
        text = placeholder.get(part.detail, "SPLTNOTE") if part.kind == "inline" else part.text
        if not paragraphs[-1]:
            paragraphs[-1].append("")
        paragraphs[-1][-1] += re.sub(r"(?<!\\)~", "SPLTTIE", text)

    # Only paragraphs with an undecided gap are sent.
    wanted = [number for number, indexes in enumerate(gaps) if any(parts[i].decision == "undecided" for i in indexes)]
    if wanted:
        try:
            breaks = sentence_breaks([paragraphs[number] for number in wanted], file_format="latex")
        except ValueError as problem:
            raise _Unsafe(str(problem)) from None
        for number, found in zip(wanted, breaks, strict=True):
            for index, is_break in zip(gaps[number], found, strict=True):
                if parts[index].decision == "undecided":
                    parts[index].decision = "newline" if is_break else "space"
    for part in parts:
        if part.decision == "undecided":
            part.decision = "space"


def _assemble(parts: list[_Part], newline: str) -> str:
    """Write the parts out with their decided whitespace."""
    output: list[str] = []
    line_start = ""  # the start of the line being written, up to its first word
    for part in parts:
        indentation = re.match(r"[ \t]*", line_start).group(0)  # type: ignore[union-attr]
        if part.kind != "ws" or part.decision == "exact":
            text = part.text
        elif part.decision == "space":
            text = " "
        elif "\n" in part.text:
            # A line break that was there keeps the indentation after it.
            text = newline + re.findall(r"[ \t]*$", part.text)[0]
        else:
            # A new line break takes the indentation of the line it breaks.
            text = newline + indentation
        output.append(text)
        if "\n" in text:
            line_start = text.rsplit("\n", 1)[1]
        elif not line_start.strip():
            line_start += text
    return "".join(output)


# The safety check


def _whitespace_only_problem(source: str, result: str) -> str | None:
    """Return what makes ``result`` more than a whitespace change of ``source``, or ``None``.

    The words (maximal non-whitespace runs) must be identical, so no character
    changed and no whitespace appeared or vanished between two characters; a
    paragraph break must stay one and none may appear; and a line that ends in
    a comment must still end there.
    """
    if re.split(r"\s+", source) != re.split(r"\s+", result):
        return "the result would differ in more than whitespace"
    source_runs = list(re.finditer(r"\s+", source))
    result_runs = list(re.finditer(r"\s+", result))
    for before, after in zip(source_runs, result_runs, strict=True):
        if _is_paragraph_break(before.group(0)) != _is_paragraph_break(after.group(0)):
            return "the result would add or remove a paragraph break"
        line = source[source.rfind("\n", 0, before.start()) + 1 : before.start()]
        if "\n" in before.group(0) and re.search(r"(?<!\\)(?:\\\\)*%", line) and "\n" not in after.group(0):
            return "the result would join a comment to the next line"
    return None


def _is_paragraph_break(whitespace: str) -> bool:
    return whitespace.count("\n") >= 2


def _warn(message: str) -> None:
    """Print a warning of this command on standard error."""
    print(f"latex-toolkit sentence-per-line: warning: {message}", file=sys.stderr)


# Parsing helpers


def _parse(source: str) -> Any:
    """Parse ``source`` strictly; raise ``_Unsafe`` when pylatexenc reports unbalanced or incomplete input."""
    from pylatexenc.latexnodes.parsers import LatexGeneralNodesParser
    from pylatexenc.latexwalker import LatexWalker, LatexWalkerError, get_default_latex_context_db
    from pylatexenc.macrospec import MacroSpec

    # Copy the default database before adding macro specs; changing the
    # process-wide default would leak into programs that embed this module.
    default_context = get_default_latex_context_db()
    context = default_context.filtered_context(keep_categories=default_context.category_list)
    context.add_context_category(
        "sentence-per-line",
        macros=[MacroSpec("caption", "[{"), MacroSpec("footnote", "[{")],
        prepend=True,
    )

    # Strict parsing reports an unmatched \end, a missing }, an open $ and the
    # like as an error in every pylatexenc 3 release, where tolerant parsing
    # changed between them.
    walker = LatexWalker(source, latex_context=context, tolerant_parsing=False)
    try:
        nodes, _ = walker.parse_content(LatexGeneralNodesParser())
    except LatexWalkerError as problem:
        first_line = str(problem).strip().splitlines()[0] if str(problem).strip() else type(problem).__name__
        raise _Unsafe(f"the LaTeX is incomplete or unbalanced ({first_line})") from None
    return nodes if nodes is not None else []


def _trimmed_end(source: str, start: int, end: int) -> int:
    """Return ``end`` moved back over whitespace that the parser counted into a macro."""
    while end > start and source[end - 1].isspace():
        end -= 1
    return end


def _alone_on_its_line(source: str, start: int, end: int) -> bool:
    """Return whether ``source[start:end]`` is the only text on its line."""
    line_start = source.rfind("\n", 0, start) + 1
    line_end = source.find("\n", end)
    return not source[line_start:start].strip() and not source[end : line_end if line_end >= 0 else None].strip()


def _expand_display_whitespace(source: str, start: int, end: int) -> tuple[int, int]:
    """Include the layout whitespace around display math (not a blank line) in its range."""
    left = start
    while left > 0 and source[left - 1] in " \t":
        left -= 1
    if left > 0 and source[left - 1] == "\n":
        candidate = left - 1
        previous = source.rfind("\n", 0, candidate)
        if source[previous + 1 : candidate].strip():
            candidate = left
        left = candidate

    right = end
    while right < len(source) and source[right] in " \t":
        right += 1
    if source.startswith("\r\n", right):
        right += 2
        while right < len(source) and source[right] in " \t":
            right += 1
    elif right < len(source) and source[right] == "\n":
        right += 1
        while right < len(source) and source[right] in " \t":
            right += 1
    return left, right
