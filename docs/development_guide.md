# Development Guide

This guide records the layout of the repository and the rules that are broader
than ordinary Python style (`python_rules.md`), docstrings
(`docstring_schema.md`) and tests (`tests.md`).

## Layout

```text
latex-toolkit            the one program: install, uninstall, status, help, and the commands
latex-toolkit.cmd        its Windows shim (CRLF; runs the program with the python on PATH)
pyproject.toml           the package, its dependencies, the dev extra, ruff, mypy, pytest
src/latex_toolkit/
  __main__.py, cli.py    the dispatcher: python -m latex_toolkit COMMAND [ARGS...]
  lib/                   shared code (below)
  <command>/             one folder per command: __init__.py, <command>.py, __main__.py, README.md
tests/                   the tests; tests/fixtures/ holds sample LaTeX
docs/                    these documents
```

Only `latex-toolkit` and its shim are programs at the top of the checkout.

## The root program

`latex-toolkit` is standard-library Python (3.11 or later) and finds its
checkout from its own path, so it runs from a link or a shim as well as from
the checkout. It does two things:

- The machine commands. `install` makes a virtual environment at
  `${XDG_DATA_HOME:-~/.local/share}/latex-toolkit/venv` (`%LOCALAPPDATA%` on
  Windows) with an editable install of the checkout (uv when it is on PATH,
  else venv and pip; older installed Pythons when a dependency has no build
  for the running one), records the checkout and the digest of
  `pyproject.toml` in `latex-toolkit-install.json` inside it (the environment
  is rebuilt only when these change, or with `--reinstall` / `--python`), and
  puts only `latex-toolkit` into `--bin` (default `~/.local/bin`): a symbolic
  link to the root program, or on Windows (or with `--shim`) a sh and a `.cmd`
  shim with a marker line. A file of that name that is not its own is kept
  (exit status 1) unless `--force`; PATH is never edited. `uninstall` removes
  only its link or shims and the environment; `status` reports each with
  `ok`, `-`, `problem` or `note`. The code shape follows the root program of
  agenttools.
- The commands for text. Any first word that is a command name is passed with
  all its arguments to `python -m latex_toolkit` in the environment's Python;
  standard input, output and the exit status are the command's own. Before
  `install` it says to run `latex-toolkit install` (exit status 1).

Output lines are `word text` with the words `ok`, `-`, `added`, `updated`,
`removed`, `would`, `kept`, `problem`, `note`; errors go to standard error as
`latex-toolkit: message`. Exit status: 0 done, 1 a problem, 2 a wrong command
line or an unknown command.

## Commands and the dispatcher

A command is a package `src/latex_toolkit/<name>/` whose `__init__.py`

- assigns a string literal to `SUMMARY`: the one line `latex-toolkit help`
  shows, and the mark that the package is a command;
- exports `main(argv=None) -> int`, the command line.

The command's name is the folder name with `_` replaced by `-`
(`sentence_per_line` is `latex-toolkit sentence-per-line`; MyST Markdown
commands keep their `mdt_` prefix). `latex_toolkit.cli` finds the commands
with `pkgutil` and reads `SUMMARY` with `ast`, without importing them, so the
root program can list them with any Python before the environment exists.
There is no list of commands anywhere else: no console scripts, no wrapper
files.

### Adding a command

1. Copy `src/latex_toolkit/template/` to `src/latex_toolkit/<name>/` (a valid
   Python identifier) and rename `template.py` to `<name>.py`.
2. Write `transform_text(source) -> str` in `<name>.py`, and a `main` that
   calls the shared command line:

   ```python
   def main(argv: Sequence[str] | None = None) -> int:
       return run_text_command(argv, transform=transform_text, description="...", package=__package__)
   ```

   (`file_kind="MyST Markdown"` for a Markdown command, `keep_newlines=True`
   when the transform keeps CRLF itself.)
3. In `__init__.py`, export `main` and `transform_text` and set `SUMMARY`.
4. Write its `README.md` (`command_documentation_guide.md`), add it to the
   command table of the top-level `README.md`, and add tests of its behavior.

`latex-toolkit help` lists it at once; `latex-toolkit <name> --stdin` runs it.

## The shared command line

`lib/text_command.run_text_command(...)` is the command line of every
command: `INPUT` is transformed in place after a timestamped backup in
`.backup/` beside it, `-o`/`--output` writes elsewhere and keeps `INPUT`
(no backup), `-B`/`--no-backup` skips the backup, `--stdin` reads the whole of
standard input as UTF-8 and writes only the result to standard output, and
`--clipboard` (also the default without arguments) transforms the system
clipboard. Two sources, or `-o` without a file, are a wrong command line
(exit status 2). The result is complete before anything is written; a failure
(a file that cannot be read, a missing or failing `snapper`) is one line on
standard error, `latex-toolkit <command>: message`, and exit status 1.

Editors use `--stdin` as a filter (the Emacs filter tools replace a region
with standard output on exit status 0), so standard output carries the text
only: warnings go to standard error.

## Library boundary

`src/latex_toolkit/lib/` is for meaningful shared code: reusable across
command families, shared infrastructure, or an intentional public building
block. Do not move command-specific behavior into `lib` to shorten a command
file or ease testing; behavior of one command family stays with that family.

The shared modules are:

- `text_command`: the command line of every command (above).
- `backup`: the timestamped backup before a file is overwritten.
- `streams`: UTF-8 standard streams, whatever the console's code page.
- `snapper`: sentence boundaries from the `snapper` formatter (snapper-fmt),
  used by `sentence-per-line` and `mdt-sentence-per-line`. It is an oracle:
  it returns where sentences end between given words, and the caller writes
  line breaks into its own source.
- `markdown`: the MyST Markdown classification and transforms behind the
  `mdt-*` commands.

## Command packages

Command package folders use underscores, so that commands can import each
other and ordinary Python tooling can inspect them. Package `__init__.py`
files re-export only intentional public APIs (`main`, `transform_text`, and
public transformation objects such as `DocumentTransformer`) and set
`SUMMARY`; helpers are private (leading underscore).

Direct and reverse commands of one family may import each other (a reverse
command calls the direct command's `transform_text` with a forced direction)
rather than moving family code into `lib`.

## Parsing LaTeX

Commands parse with pylatexenc 3 (`LatexWalker`; `pyproject.toml` allows
`>=3.0a33,<4`; 3.0a33 and 3.0b2 are tested). `sentence-per-line` parses with
`tolerant_parsing=False`, which reports unbalanced or incomplete input as an
error in every 3.x release, and then leaves the text unchanged; tolerant
parsing represents such input differently between releases, so a safeguard
must not depend on it.

## Tests and checks

Make a development environment with uv and run the tests, ruff and mypy:

```sh
uv venv .venv && uv pip install --python .venv -e ".[dev]"
.venv/bin/python -m pytest tests -q
.venv/bin/ruff check src tests latex-toolkit
.venv/bin/mypy && .venv/bin/mypy latex-toolkit
```

(System Python too new for a dependency: `uv venv --python 3.14 .venv`.) On
Windows the programs are in `.venv\Scripts\`. The tests need no network: the
root program's tests prepare its environment folder by hand; to try a real
install without touching your own, use a scratch folder:
`XDG_DATA_HOME=/tmp/lt/data ./latex-toolkit install --bin /tmp/lt/bin`.
