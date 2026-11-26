"""Find the toolkit's commands and run one of them by name.

A command is a package of ``latex_toolkit`` whose ``__init__.py`` assigns a
string to ``SUMMARY`` (the line shown by ``latex-toolkit help``) and exports
``main(argv) -> int``. Its name is the package name with ``_`` replaced by
``-``: the package ``sentence_per_line`` is the command ``sentence-per-line``.
Adding a command is adding such a folder; nothing else lists the commands.

Usage and API
-------------
``python -m latex_toolkit COMMAND [ARGS...]`` runs a command (the root program
``latex-toolkit`` does this in its environment); without a command, or with
``--help``, it lists them. ``commands()`` returns the commands and their
summaries, and ``main(argv)`` runs the command line.

Implementation Approach
-----------------------
The packages are found with ``pkgutil`` and their summaries are read from the
source with ``ast``, so listing the commands imports none of them and needs
only the standard library: the root program lists the commands with any
Python, before the environment with the dependencies exists. Only the command
that runs is imported.
"""

from __future__ import annotations

import ast
import importlib
import pkgutil
import sys
from collections.abc import Sequence
from pathlib import Path


def commands() -> dict[str, str]:
    """Return every command of the package, by name, with its one-line summary.

    Returns
    -------
    dict of str to str
        Command names (``sentence-per-line``) mapped to their ``SUMMARY``, in
        alphabetical order.

    Examples
    --------
    Basic usage:

    >>> "sentence-per-line" in commands()
    True
    """
    package_folder = Path(__file__).resolve().parent
    found: dict[str, str] = {}
    for module in pkgutil.iter_modules([str(package_folder)]):
        # Only packages can be commands; their summary is read, not imported.
        if not module.ispkg:
            continue
        summary = _summary_of(package_folder / module.name / "__init__.py")
        if summary is not None:
            found[module.name.replace("_", "-")] = summary
    return dict(sorted(found.items()))


def run(name: str, argv: Sequence[str]) -> int:
    """Run the command ``name`` with the arguments ``argv`` and return its exit status.

    Parameters
    ----------
    name : str
        A name from ``commands()``.
    argv : sequence of str
        The command's arguments, without its name.

    Returns
    -------
    int
        The command's exit status.

    Raises
    ------
    KeyError
        ``name`` is not a command.
    """
    if name not in commands():
        raise KeyError(name)
    package = importlib.import_module(f"latex_toolkit.{name.replace('-', '_')}")
    return int(package.main(list(argv)))


def main(argv: Sequence[str] | None = None) -> int:
    """Run ``python -m latex_toolkit COMMAND [ARGS...]`` and return the exit status.

    Parameters
    ----------
    argv : sequence of str, optional
        The command name and its arguments; ``None`` reads ``sys.argv``.

    Returns
    -------
    int
        The command's exit status; 0 after listing the commands; 2 for an
        unknown command.
    """
    words = list(sys.argv[1:] if argv is None else argv)
    known = commands()

    # Without a command (or asked for help) list them, as "latex-toolkit help" does.
    if not words or words[0] in ("-h", "--help", "help"):
        print("usage: python -m latex_toolkit COMMAND [ARGS...]\n\ncommands:")
        print(listing(known))
        return 0
    if words[0] not in known:
        print(f"latex-toolkit: unknown command {words[0]!r} (known: {', '.join(known)})", file=sys.stderr)
        return 2
    return run(words[0], words[1:])


def listing(known: dict[str, str]) -> str:
    """Return the commands as help lines: two spaces, the name, its summary.

    Parameters
    ----------
    known : dict of str to str
        Commands and summaries, as ``commands()`` returns them.

    Returns
    -------
    str
        One line per command, names aligned, without a final newline.
    """
    width = max((len(name) for name in known), default=0)
    return "\n".join(f"  {name:<{width}}  {summary}" for name, summary in known.items())


def _summary_of(init_file: Path) -> str | None:
    """Return the string assigned to ``SUMMARY`` in a package's ``__init__.py``, if any."""
    try:
        tree = ast.parse(init_file.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, UnicodeDecodeError):
        return None
    for statement in tree.body:
        if (
            isinstance(statement, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == "SUMMARY" for target in statement.targets)
            and isinstance(statement.value, ast.Constant)
            and isinstance(statement.value.value, str)
        ):
            return statement.value.value
    return None
