r"""This module transforms LaTeX document bodies through a small syntax-tree visitor.

The ``transform_text(...)`` API supports Python callers, and ``main(...)`` supports
clipboard, and standard-stream workflows. The included example changes
``\emph`` to ``\textbf`` inside the ``document`` environment while leaving the
preamble unchanged.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any

from latex_toolkit.lib.text_command import run_text_command

if TYPE_CHECKING:
    from pylatexenc.latexnodes.nodes import LatexMacroNode


class DocumentTransformer:
    r"""Apply customizable edits within a parsed document environment.

    Add methods named after pylatexenc node classes, such as
    ``visit_LatexEnvironmentNode``, to define other transformations. Traversal
    begins at a document environment's children, so this class does not need to
    distinguish body nodes from preamble nodes.

    Methods
    -------
    transform
        Traverse parsed nodes and apply matching visitor methods.
    visit_LatexMacroNode
        Replace ``\emph`` macro names with ``\textbf``.
    """

    def transform(self, nodes: Any) -> None:
        """Apply visitor methods recursively to a parsed LaTeX node list.

        Parameters
        ----------
        nodes : pylatexenc.latexnodes.nodes.LatexNodeList
            Parsed nodes belonging to a LaTeX document body.
        """
        for node in nodes:
            self._visit_node(node)

    def visit_LatexMacroNode(self, node: LatexMacroNode) -> None:
        r"""Replace an ``\emph`` macro name with ``\textbf``."""
        # This branch is the example transformation. Replace it with the macro
        # rule needed by the derived command, or add other visitor methods.
        if node.macroname == "emph":
            node.macroname = "textbf"

    def _visit_node(self, node: Any) -> None:
        """Apply a matching visitor method and descend into child nodes."""
        # A node class maps directly to its optional visitor method.
        visitor = getattr(self, f"visit_{type(node).__name__}", None)
        if visitor is not None:
            visitor(node)

        # Macro and environment arguments are separate from body node lists.
        parsed_arguments = getattr(node, "nodeargd", None)
        for argument in getattr(parsed_arguments, "argnlist", ()) or ():
            if argument is not None:
                self._visit_node(argument)

        # Groups, math nodes, and environments expose nested content here.
        for child in getattr(node, "nodelist", ()) or ():
            if child is not None:
                self._visit_node(child)


# Auxiliary implementation
# ------------------------


def transform_text(source: str) -> str:
    r"""Apply the example node transformation to a LaTeX document body.

    Text outside a ``document`` environment is preserved. To customize the
    transformation, edit or extend :class:`DocumentTransformer`.

    Parameters
    ----------
    source : str
        LaTeX source to parse and transform.

    Returns
    -------
    str
        Rendered LaTeX with matching nodes transformed in each top-level
        ``document`` environment.

    Examples
    --------
    Basic usage:

    >>> source = r"\begin{document}\emph{Important}\end{document}"
    >>> transform_text(source)
    '\\begin{document}\\textbf{Important}\\end{document}'
    """

    from pylatexenc.latexnodes import LatexNodesLatexRecomposer
    from pylatexenc.latexnodes.nodes import LatexEnvironmentNode
    from pylatexenc.latexnodes.parsers import LatexGeneralNodesParser
    from pylatexenc.latexwalker import LatexWalker

    # Parse the complete source so the renderer can preserve the preamble and
    # every document delimiter alongside the transformed body.
    nodes, _ = LatexWalker(source).parse_content(LatexGeneralNodesParser())

    # Enter only top-level document environments. Starting traversal at their
    # children keeps package setup and command definitions unchanged.
    transformer = DocumentTransformer()
    for node in nodes:
        if (
            isinstance(node, LatexEnvironmentNode)
            and node.environmentname == "document"
        ):
            transformer.transform(node.nodelist)

    return LatexNodesLatexRecomposer().latex_recompose(nodes)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the template transformation on a file, the clipboard, or standard streams.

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
        description='Transform LaTeX inside \\begin{document} ... \\end{document}.',
        package=__package__,
    )


def _process_clipboard() -> None:
    """Transform nonempty clipboard text and copy the result back."""
    # Delay clipboard installation and import until the user selects that
    # boundary; ordinary text and file transformations do not need it.
    import pyperclip

    source = pyperclip.paste()
    if not source.strip():
        print("Clipboard is empty; nothing was changed.")
        return

    transformed = transform_text(source)
    pyperclip.copy(transformed)
    print("Transformed LaTeX written back to the clipboard.")


if __name__ == "__main__":
    raise SystemExit(main())
