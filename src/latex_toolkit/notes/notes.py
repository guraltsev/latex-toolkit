r"""Take the conversation notes out of a LaTeX file, and put them back into a later version.

The author and the LLM talk in the paper through note macros: ``\toLLM{...}``
(the author to the LLM) and ``\fromLLM{...}`` (the answer). Before a version
goes to a coauthor, ``strip`` removes them: it writes a clean copy of the file
and a notes file, a JSON record of every note with the text around it and the
diff of the removal. When the coauthor's version comes back, ``apply`` puts
each note back where its context is found, and lists the notes it could not
place, for a person or an LLM to place by meaning.

Usage and API
-------------
``latex-toolkit notes strip paper.tex`` writes ``paper.clean.tex`` and
``paper.notes.json`` beside it (``-o`` and ``--notes`` choose other names).
``latex-toolkit notes apply paper.notes.json coauthor.tex`` puts the notes
into ``coauthor.tex`` in place, after a backup in ``.backup/`` (``-o`` writes
elsewhere, ``-B`` skips the backup), and writes the notes it could not place
with certainty to ``paper.notes.review.json``. ``latex-toolkit notes show``
lists the notes of a notes file. The functions ``strip_notes(text)`` and
``apply_notes(record, text)`` do the work on strings.

Implementation Approach
-----------------------
Notes are found by a scanner that skips comments and matches braces, treating
``\{`` and ``\}`` as text. Notes separated only by spaces are one group, so a
question and its answer travel together. A note alone on its line is removed
with the line; an inline note is removed with one of the spaces around it.
Each group is recorded with the clean text before and after it, the clean line
it was on, and its column. ``apply`` finds the place of each group in the new
text by the full context, then by shorter contexts, then by the unchanged line,
then by the most similar line; only the first three count as certain. All
places are found in the unmodified text, and the groups are inserted from the
last to the first, so that one insertion does not move the others.
"""

from __future__ import annotations

import argparse
import datetime
import difflib
import hashlib
import json
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from latex_toolkit.lib.backup import backup_file
from latex_toolkit.lib.streams import configure_utf8_standard_streams

FORMAT = "latex-toolkit-notes/1"
DEFAULT_MACROS = ("toLLM", "fromLLM")
CONTEXT = 160  # characters of clean text kept on each side of a note
SHORTER_CONTEXTS = (80, 40, 20)
FUZZY_THRESHOLD = 0.75
EXIT_REVIEW = 3  # some notes need a person or an LLM


def main(argv: Sequence[str] | None = None) -> int:
    """Run ``latex-toolkit notes`` with ``argv`` and return the exit status.

    Parameters
    ----------
    argv : sequence of str, optional
        Arguments after ``notes``; ``None`` reads ``sys.argv``.

    Returns
    -------
    int
        0 done; 3 ``apply`` left notes to review; 1 an error; 2 a wrong
        command line.
    """
    configure_utf8_standard_streams()
    args = _parser().parse_args(argv)
    try:
        if args.action == "strip":
            return _cmd_strip(args)
        if args.action == "apply":
            return _cmd_apply(args)
        return _cmd_show(args)
    except (OSError, ValueError) as error:
        print(f"latex-toolkit notes: {error}", file=sys.stderr)
        return 1


# ---------------------------------------------------------------------------------------------------------------------
# The two transformations


@dataclass
class _Group:
    start: int  # in the original text
    end: int
    kind: str  # "line" (alone on its lines, removed with them) or "inline"


def strip_notes(text: str, macros: Sequence[str] = DEFAULT_MACROS) -> tuple[str, list[dict]]:
    r"""Remove the note macros from ``text``.

    Parameters
    ----------
    text : str
        LaTeX source.
    macros : sequence of str, optional
        Names of the note macros, without backslash.

    Returns
    -------
    tuple of (str, list of dict)
        The clean text and one record per group of notes, in order: ``removed``
        (the exact text taken out), ``kind``, ``line`` (1-based, in the clean
        text), ``column``, ``before``, ``after``, ``clean_line``, ``notes``
        (the macro calls of the group).

    Examples
    --------
    Basic usage:

    >>> clean, records = strip_notes("We have $x>0$ \\toLLM{why?}.\n")
    >>> clean
    'We have $x>0$.\n'
    >>> records[0]["removed"]
    ' \\toLLM{why?}'
    """
    # Find the notes and join those that only spaces separate, then widen each
    # group to what its removal takes away (its lines, or one space).
    groups = [_widen(text, group) for group in _group(text, _find_notes(text, macros))]

    # Build the clean text and, for each group, the place where it was: the
    # offset in the clean text where its removed text would go back.
    pieces: list[str] = []
    places: list[int] = []
    position = 0
    clean_length = 0
    for group in groups:
        pieces.append(text[position : group.start])
        clean_length += group.start - position
        places.append(clean_length)
        position = group.end
    pieces.append(text[position:])
    clean = "".join(pieces)

    # Describe each group by its context in the clean text, which is what the
    # later version shares with this one.
    records = []
    for group, place in zip(groups, places, strict=True):
        removed = text[group.start : group.end]
        line_start = clean.rfind("\n", 0, place) + 1
        line_end = clean.find("\n", place)
        line_end = len(clean) if line_end == -1 else line_end
        records.append(
            {
                "removed": removed,
                "kind": group.kind,
                "line": clean.count("\n", 0, place) + 1,
                "column": place - line_start,
                "before": clean[max(0, place - CONTEXT) : place],
                "after": clean[place : place + CONTEXT],
                "clean_line": clean[line_start:line_end],
                "notes": [removed[s:e] for s, e in _find_notes(removed, macros)],
            }
        )
    return clean, records


def apply_notes(record: dict, text: str) -> tuple[str, list[dict]]:
    r"""Put the notes of ``record`` back into ``text``, a later version of the clean file.

    Parameters
    ----------
    record : dict
        A notes record, as ``strip`` writes it (``notes``: the groups).
    text : str
        The new version of the file, without the notes.

    Returns
    -------
    tuple of (str, list of dict)
        The text with the notes, and one report per group: its index ``id``,
        how it was placed (``exact``, ``context``, ``line``, ``similar`` or
        ``unplaced``), the ``line`` where it went (1-based, in the returned
        text), and, for ``similar``, the ``ratio`` of the line it went to.

    Examples
    --------
    Basic usage:

    >>> clean, groups = strip_notes("A. B \\toLLM{q}.\n")
    >>> apply_notes({"notes": groups}, "Before. A. B.\n")[0]
    'Before. A. B \\toLLM{q}.\n'
    """
    # Find every place in the unmodified text first, so that inserting one
    # group cannot move the place of another.
    found = []
    for index, group in enumerate(record["notes"]):
        place, how, ratio = _locate(text, group)
        found.append((place, index, how, ratio, group))

    # Insert from the end of the text to its start, at the found places.
    result = text
    for place, _index, how, _ratio, group in sorted(
        found, key=lambda item: (-1, 0) if item[0] is None else (item[0], item[1]), reverse=True
    ):
        if place is not None:
            result = result[:place] + group["removed"] + result[place:]

    # Report each group with the line it ended on, counted in the final text:
    # every group inserted before it shifts it by its own length.
    reports = []
    for place, index, how, ratio, group in found:
        report: dict = {"id": index + 1, "how": how, "notes": group["notes"]}
        if place is not None:
            shift = sum(len(g["removed"]) for p, i, _h, _r, g in found if p is not None and (p, i) < (place, index))
            report["line"] = result.count("\n", 0, place + shift) + 1
        if ratio is not None:
            report["ratio"] = round(ratio, 3)
        reports.append(report)
    return result, reports


# ---------------------------------------------------------------------------------------------------------------------
# Finding notes


def _find_notes(text: str, macros: Sequence[str]) -> list[tuple[int, int]]:
    """Return the (start, end) of every call of a note macro outside comments."""
    spans = []
    index = 0
    length = len(text)
    while index < length:
        character = text[index]
        # A comment runs to the end of its line; notes in it are not notes.
        if character == "%":
            newline = text.find("\n", index)
            index = length if newline == -1 else newline
            continue
        if character == "\\":
            name_end = index + 1
            while name_end < length and text[name_end].isalpha():
                name_end += 1
            name = text[index + 1 : name_end]
            # An escaped character (\%, \{, \\) is text; skip it whole.
            if name_end == index + 1:
                index += 2
                continue
            if name in macros:
                brace = name_end
                while brace < length and text[brace] in " \t":
                    brace += 1
                if brace < length and text[brace] == "{":
                    end = _matching_brace(text, brace)
                    if end is not None:
                        spans.append((index, end + 1))
                        index = end + 1
                        continue
            index = name_end
            continue
        index += 1
    return spans


def _matching_brace(text: str, open_index: int) -> int | None:
    """Return the index of the brace that closes the one at ``open_index``, or None."""
    depth = 0
    index = open_index
    while index < len(text):
        character = text[index]
        if character == "\\":
            index += 2
            continue
        if character == "{":
            depth += 1
        elif character == "}":
            depth -= 1
            if depth == 0:
                return index
        index += 1
    return None


def _group(text: str, spans: list[tuple[int, int]]) -> list[_Group]:
    """Join notes that only spaces and line breaks separate into groups."""
    groups: list[_Group] = []
    for start, end in spans:
        if groups and text[groups[-1].end : start].strip() == "":
            groups[-1].end = end
        else:
            groups.append(_Group(start, end, "inline"))
    return groups


def _widen(text: str, group: _Group) -> _Group:
    """Extend ``group`` to what its removal takes away: its whole lines, or one space."""
    line_start = text.rfind("\n", 0, group.start) + 1
    line_end = text.find("\n", group.end)
    line_end = len(text) if line_end == -1 else line_end
    # A group alone on its lines goes with them, line break included.
    if text[line_start : group.start].strip() == "" and text[group.end : line_end].strip() == "":
        return _Group(line_start, min(line_end + 1, len(text)), "line")
    # An inline group takes the space before it, so that no double space or
    # space before punctuation is left behind.
    start = group.start
    if start > line_start and text[start - 1] in " \t":
        start -= 1
    return _Group(start, group.end, "inline")


# ---------------------------------------------------------------------------------------------------------------------
# Placing notes


def _locate(text: str, group: dict) -> tuple[int | None, str, float | None]:
    """Find where ``group`` goes in ``text``: (offset or None, how, ratio)."""
    before, after = group["before"], group["after"]

    # The full context, then shorter ones: a unique match is a certain place.
    for size, how in [(CONTEXT, "exact"), *((n, "context") for n in SHORTER_CONTEXTS)]:
        left, right = before[-size:], after[:size]
        if not left and not right:
            continue
        needle = left + right
        if text.count(needle) == 1:
            return text.index(needle) + len(left), how, None

    # One side alone, when it is long enough to mean something and unique:
    # the coauthor changed the text on the other side.
    for size in (CONTEXT, *SHORTER_CONTEXTS):
        left = before[-size:]
        if len(left.strip()) >= SHORTER_CONTEXTS[-1] and text.count(left) == 1:
            return text.index(left) + len(left), "context", None
        right = after[:size]
        if len(right.strip()) >= SHORTER_CONTEXTS[-1] and text.count(right) == 1:
            return text.index(right), "context", None

    # The line it was on, unchanged and unique: the same column on it.
    lines = text.split("\n")
    starts = _line_starts(lines)
    target = group["clean_line"]
    if target.strip():
        matches = [i for i, line in enumerate(lines) if line == target]
        if len(matches) == 1:
            offset = 0 if group["kind"] == "line" else group["column"]
            return starts[matches[0]] + offset, "line", None

    # The most similar line, if similar enough: a likely place, to be checked.
    best, best_ratio = None, 0.0
    for i, line in enumerate(lines):
        if not line.strip() or not target.strip():
            continue
        ratio = difflib.SequenceMatcher(None, target, line).ratio()
        if ratio > best_ratio:
            best, best_ratio = i, ratio
    if best is not None and best_ratio >= FUZZY_THRESHOLD:
        if group["kind"] == "line":
            return starts[best], "similar", best_ratio
        return starts[best] + len(lines[best]), "similar", best_ratio
    return None, "unplaced", None


def _line_starts(lines: list[str]) -> list[int]:
    """Return the offset of the start of each line."""
    starts, offset = [], 0
    for line in lines:
        starts.append(offset)
        offset += len(line) + 1
    return starts


# ---------------------------------------------------------------------------------------------------------------------
# Command line


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="latex-toolkit notes",
        description=(
            "Take the conversation notes (\\toLLM, \\fromLLM) out of a LaTeX file, for a version that goes to a "
            "coauthor, and put them back into the version that comes back."
        ),
        epilog=(
            "examples:\n"
            "  latex-toolkit notes strip paper.tex                 # paper.clean.tex and paper.notes.json\n"
            "  latex-toolkit notes apply paper.notes.json back.tex # notes into back.tex (backup in .backup/)\n"
            "  latex-toolkit notes show paper.notes.json\n\n"
            "Exit status: 0 done; 3 apply left notes to review (listed in NOTES.review.json); 1 error; 2 wrong "
            "command line."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    actions = parser.add_subparsers(dest="action", required=True, metavar="ACTION")

    strip = actions.add_parser("strip", help="write a clean copy and the notes file")
    strip.add_argument("input", type=Path, help="the LaTeX file with notes (left unchanged)")
    strip.add_argument("-o", "--output", type=Path, help="the clean copy (default: NAME.clean.tex)")
    strip.add_argument("--notes", type=Path, help="the notes file (default: NAME.notes.json)")
    strip.add_argument(
        "--macro", action="append", metavar="NAME", help="a note macro, without backslash (default: toLLM, fromLLM)"
    )

    apply = actions.add_parser("apply", help="put the notes back into a later version")
    apply.add_argument("notes", type=Path, help="the notes file that strip wrote")
    apply.add_argument("target", type=Path, help="the later version (changed in place unless -o)")
    apply.add_argument("-o", "--output", type=Path, help="write the result here and leave TARGET unchanged")
    apply.add_argument("-B", "--no-backup", action="store_true", help="no backup of TARGET in .backup/")
    apply.add_argument("--json", action="store_true", help="print the report as JSON")

    show = actions.add_parser("show", help="list the notes of a notes file")
    show.add_argument("notes", type=Path, help="a notes file")
    return parser


def _cmd_strip(args: argparse.Namespace) -> int:
    source = args.input
    text = source.read_text(encoding="utf-8")
    clean, groups = strip_notes(text, args.macro or DEFAULT_MACROS)
    output = args.output or source.with_name(source.stem + ".clean" + source.suffix)
    notes_file = args.notes or source.with_name(source.stem + ".notes.json")

    # The record carries what apply and a reader need: the groups, the clean
    # text's digest (to tell whether a target is unchanged), and the diff.
    record = {
        "format": FORMAT,
        "source": source.name,
        "created": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "clean_sha256": hashlib.sha256(clean.encode("utf-8")).hexdigest(),
        "notes": groups,
        "diff": "".join(
            difflib.unified_diff(
                text.splitlines(keepends=True), clean.splitlines(keepends=True), source.name, output.name
            )
        ),
    }
    output.write_text(clean, encoding="utf-8")
    notes_file.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    count = sum(len(g["notes"]) for g in groups)
    print(f"{count} note(s) in {len(groups)} place(s): clean copy {output}, notes {notes_file}")
    return 0


def _cmd_apply(args: argparse.Namespace) -> int:
    record = json.loads(args.notes.read_text(encoding="utf-8"))
    if record.get("format") != FORMAT:
        raise ValueError(f"{args.notes} is not a notes file of latex-toolkit ({FORMAT})")
    text = args.target.read_text(encoding="utf-8")
    result, reports = apply_notes(record, text)

    # Write the result: to -o, or in place after a backup.
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        if not args.no_backup:
            backup_file(args.target)
        args.target.write_text(result, encoding="utf-8")

    # The groups that are not certain go to a review file, for a person or an
    # LLM (the style-kit skill msty-reapply-notes) to place or check.
    review = [r for r in reports if r["how"] in ("similar", "unplaced")]
    review_file = args.notes.with_name(args.notes.name.removesuffix(".json") + ".review.json")
    if review:
        review_record = {
            "format": FORMAT + "-review",
            "notes_file": args.notes.name,
            "target": str(args.output or args.target),
            "groups": [
                {
                    **r,
                    "removed": record["notes"][r["id"] - 1]["removed"],
                    "before": record["notes"][r["id"] - 1]["before"],
                    "after": record["notes"][r["id"] - 1]["after"],
                }
                for r in review
            ],
        }
        review_file.write_text(json.dumps(review_record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    elif review_file.exists():
        review_file.unlink()

    # Report.
    if args.json:
        print(
            json.dumps(
                {"reports": reports, "review_file": str(review_file) if review else None}, indent=2, ensure_ascii=False
            )
        )
    else:
        for report in reports:
            where = f"line {report['line']}" if "line" in report else "not placed"
            extra = f" (similarity {report['ratio']})" if "ratio" in report else ""
            print(f"{report['how']:<9} {where}{extra}: {' '.join(report['notes'])[:100]}")
        if review:
            print(f"{len(review)} place(s) to review: {review_file}")
    return EXIT_REVIEW if review else 0


def _cmd_show(args: argparse.Namespace) -> int:
    record = json.loads(args.notes.read_text(encoding="utf-8"))
    for index, group in enumerate(record.get("notes", []), start=1):
        print(f"{index:>3}. line {group['line']}: {' '.join(group['notes'])}")
    return 0
