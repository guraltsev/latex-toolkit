"""Run a text transformation as a command on a file, the clipboard, or standard streams.

Every toolkit command has the same command line: ``INPUT`` is transformed in
place after a timestamped backup in ``.backup/`` beside it (``-B`` skips the
backup), ``-o OUTPUT`` writes elsewhere and keeps ``INPUT``, ``--stdin`` reads
standard input and writes only the result to standard output, and
``--clipboard`` (also the default without arguments) transforms the system
clipboard. A transformation that fails leaves every destination unchanged and
exits with status 1 and a one-line message on standard error.

Usage and API
-------------
A command module calls ``run_text_command(argv, transform=..., description=...,
package=__package__)`` from its ``main(...)``. The program name in help and
error messages is ``latex-toolkit <command>``, derived from the package name.

Implementation Approach
-----------------------
The parser is built once here, so options, mode validation, backup policy, and
UTF-8 stream handling cannot drift between commands. The complete result is
computed before any destination is opened.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from latex_toolkit.lib.backup import backup_file
from latex_toolkit.lib.streams import configure_utf8_standard_streams


def run_text_command(
    argv: Sequence[str] | None,
    *,
    transform: Callable[[str], str],
    description: str,
    package: str | None,
    file_kind: str = "LaTeX",
    keep_newlines: bool = False,
) -> int:
    """Parse the shared command line and apply ``transform`` in the selected mode.

    Parameters
    ----------
    argv : sequence of str, optional
        Command-line arguments without the program name; ``None`` reads
        ``sys.argv``.
    transform : callable
        Function from the complete source text to the transformed text.
    description : str
        One-paragraph description shown by ``--help``.
    package : str, optional
        The command's package name (``__package__``); its last component, with
        ``_`` replaced by ``-``, is the command name.
    file_kind : str, optional
        What the input is, for the help text (``"LaTeX"``, ``"MyST Markdown"``).
    keep_newlines : bool, optional
        Read and write files without newline translation, so that a transform
        that keeps CRLF line endings sees and writes them exactly.

    Returns
    -------
    int
        0 after a completed transformation, 1 when it failed (the message is
        on standard error).

    Raises
    ------
    SystemExit
        The command line is wrong (exit status 2, from ``argparse``).
    """
    name = (package or "command").rsplit(".", 1)[-1].replace("_", "-")
    prog = f"latex-toolkit {name}"
    parser = _build_parser(prog, description, file_kind)
    args = parser.parse_args(argv)

    # No input and no mode: the clipboard, as the commands always did. Exactly
    # one source must be selected, and only a file can have a separate output.
    if args.input_file is None and not args.clipboard and not args.stdin:
        args.clipboard = True
    if sum((args.input_file is not None, args.clipboard, args.stdin)) != 1:
        parser.error("provide an input file, --clipboard, or --stdin")
    if (args.clipboard or args.stdin) and args.output_file is not None:
        parser.error("--output cannot be used with --clipboard or --stdin")

    # Failures of the transformation or of the files are reported in one line;
    # every result is complete before its destination is written.
    try:
        if args.stdin:
            configure_utf8_standard_streams()
            sys.stdout.write(transform(sys.stdin.read()))
        elif args.clipboard:
            _transform_clipboard(transform)
        else:
            _transform_file(args.input_file, args.output_file, args.no_backup, transform, keep_newlines)
    except (OSError, RuntimeError, UnicodeError) as error:
        print(f"{prog}: {error}", file=sys.stderr)
        return 1
    return 0


def _build_parser(prog: str, description: str, file_kind: str) -> argparse.ArgumentParser:
    """Return the parser of the shared command line."""
    parser = argparse.ArgumentParser(prog=prog, description=description)
    parser.add_argument("input_file", nargs="?", type=Path, metavar="INPUT", help=f"UTF-8 {file_kind} file, changed in place")
    parser.add_argument(
        "-o",
        "--output",
        "--output-file",
        dest="output_file",
        type=Path,
        metavar="OUTPUT",
        help="write the result here instead; INPUT is kept and no backup is made",
    )
    parser.add_argument(
        "-B", "--no-backup", action="store_true", help="overwrite INPUT without a backup in .backup/"
    )
    parser.add_argument(
        "--clipboard",
        action="store_true",
        help="transform the system clipboard (the default without arguments)",
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help=f"read UTF-8 {file_kind} from standard input and write only the result to standard output",
    )
    return parser


def _transform_file(
    input_path: Path,
    output_path: Path | None,
    no_backup: bool,
    transform: Callable[[str], str],
    keep_newlines: bool,
) -> None:
    """Transform one UTF-8 file in place (after a backup) or into ``output_path``."""
    # Read and transform before anything is written, so a failure cannot
    # truncate the input, its backup, or an existing output.
    newline = "" if keep_newlines else None
    with input_path.open("r", encoding="utf-8", newline=newline) as handle:
        source = handle.read()
    transformed = transform(source)

    # In-place writes keep a timestamped copy of the original unless -B.
    if output_path is None and not no_backup:
        backup_file(input_path)
    destination = output_path or input_path
    with destination.open("w", encoding="utf-8", newline=newline) as handle:
        handle.write(transformed)
    print(f"Transformed file written to: {destination}")


def _transform_clipboard(transform: Callable[[str], str]) -> None:
    """Transform nonempty clipboard text and copy the result back only on success."""
    import pyperclip

    source = pyperclip.paste()
    if not source.strip():
        print("Clipboard is empty; nothing was changed.")
        return
    pyperclip.copy(transform(source))
    print("Transformed text written back to the clipboard.")
