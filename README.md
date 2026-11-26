# LaTeX Toolkit

Preservation-focused transformations of LaTeX and MyST Markdown source: math
delimiters, Greek letters, macro bracing, source layout, and one sentence per
line. Everything runs through one program, `latex-toolkit`, whose subcommands
are the commands below.

## Install

From the top of the checkout (Python 3.11 or later):

```sh
./latex-toolkit install            # Linux, macOS
latex-toolkit.cmd install          # Windows
```

`install` makes a virtual environment with the dependencies (pylatexenc,
snapper-fmt, myst-parser, pyperclip) and an editable install of this checkout
(at `${XDG_DATA_HOME:-~/.local/share}/latex-toolkit/venv`, on Windows
`%LOCALAPPDATA%\latex-toolkit\venv`), then puts `latex-toolkit` into
`~/.local/bin` (`--bin DIR` for another folder): a link to the root program,
or small shims on Windows. Only `latex-toolkit` goes on PATH. The code runs
from the checkout, so updating the checkout updates the commands; run
`install` again when `pyproject.toml` changes. `latex-toolkit status` shows the
install, `latex-toolkit uninstall` removes it, and `latex-toolkit help install`
lists the options (`--python`, `--reinstall`, `--dry-run`, `--force`,
`--shim`). PATH itself is never changed: you are told when `~/.local/bin` is
not on it.

## Use

```sh
latex-toolkit help                                  # the commands, one line each
latex-toolkit sentence-per-line paper.tex           # in place; the original goes to .backup/
latex-toolkit full-normalize paper.tex -o out.tex   # into another file; paper.tex is kept
latex-toolkit sentence-per-line --stdin < a.tex     # a filter: standard input to standard output
latex-toolkit math-dollar2latex                     # the clipboard (also: --clipboard)
latex-toolkit help sentence-per-line                # the options of a command
```

Every command has the same options: `INPUT` is changed in place after a
timestamped backup in `.backup/` beside it, `-o OUTPUT` writes elsewhere and
keeps `INPUT`, `-B` skips the backup, `--stdin` reads UTF-8 text from
standard input and writes only the result to standard output, and
`--clipboard` (the default without arguments) transforms the clipboard. Exit
status: 0 done, 1 a problem (the message is on standard error, nothing is
written), 2 a wrong command line.

## Commands

LaTeX:

| Command | What it does |
| --- | --- |
| [`brace-args`](src/latex_toolkit/brace_args/README.md) | brace parsed macro arguments and math scripts |
| [`eqnum-label`](src/latex_toolkit/eqnum_label/README.md) | move display-math labels (with or without `\eqnum`) to one fixed place |
| [`full-normalize`](src/latex_toolkit/full_normalize/README.md) | all of math-dollar2latex, syntax-regularizer, brace-args, sentence-per-line, eqnum-label |
| [`greek-latex2unicode`](src/latex_toolkit/greek_latex2unicode/README.md) | LaTeX math macros to Unicode symbols, in math only |
| [`greek-unicode2latex`](src/latex_toolkit/greek_unicode2latex/README.md) | Unicode math symbols to LaTeX macros, in math only |
| [`math-dollar2latex`](src/latex_toolkit/math_dollar2latex/README.md) | `$...$` to `\(...\)` and `$$...$$` to `\[...\]` |
| [`math-latex2dollar`](src/latex_toolkit/math_latex2dollar/README.md) | `\(...\)` to `$...$` and `\[...\]` to `$$...$$` |
| [`notes`](src/latex_toolkit/notes/README.md) | take `\toLLM`/`\fromLLM` notes out of a file for a coauthor, and put them back into the version that comes back |
| [`sentence-per-line`](src/latex_toolkit/sentence_per_line/README.md) | one prose sentence per line, changing only whitespace |
| [`syntax-regularizer`](src/latex_toolkit/syntax_regularizer/README.md) | regularize source layout: spacing, line breaks, environments |
| [`template`](src/latex_toolkit/template/README.md) | example transformation (`\emph` to `\textbf`), the starting point for a new command |

MyST Markdown:

| Command | What it does |
| --- | --- |
| [`mdt-brace-args`](src/latex_toolkit/mdt_brace_args/README.md) | brace-args inside math |
| [`mdt-full-normalize`](src/latex_toolkit/mdt_full_normalize/README.md) | all of mdt-syntax-regularizer, mdt-math-latex2dollar, mdt-brace-args, mdt-sentence-per-line |
| [`mdt-greek-latex2unicode`](src/latex_toolkit/mdt_greek_latex2unicode/README.md) | greek-latex2unicode inside math |
| [`mdt-greek-unicode2latex`](src/latex_toolkit/mdt_greek_unicode2latex/README.md) | greek-unicode2latex inside math |
| [`mdt-math-dollar2latex`](src/latex_toolkit/mdt_math_dollar2latex/README.md) | `$...$` to `\(...\)`, `$$` display lines to `\[` `\]` |
| [`mdt-math-latex2dollar`](src/latex_toolkit/mdt_math_latex2dollar/README.md) | `\(...\)` to `$...$`, `\[` `\]` display lines to `$$` |
| [`mdt-sentence-per-line`](src/latex_toolkit/mdt_sentence_per_line/README.md) | one prose sentence per line in paragraphs |
| [`mdt-syntax-regularizer`](src/latex_toolkit/mdt_syntax_regularizer/README.md) | join soft-wrapped paragraph lines |

## Old command names

Before version 0.2 every command was a program of its own (`src/lt_*.cmd`,
`src/mdt_*.cmd`, `src/*.py`, console scripts without prefix, `setup.cmd`). They
are now subcommands; `--stdin` and the other options behave as before, so a
caller such as an editor filter changes only the program name and adds the
subcommand:

| Old | New |
| --- | --- |
| `setup.cmd` | `latex-toolkit.cmd install` (Windows), `./latex-toolkit install` |
| `lt_brace_args`, `brace_args` | `latex-toolkit brace-args` |
| `lt_eqnum_label`, `eqnum_label` | `latex-toolkit eqnum-label` |
| `lt_full_normalize`, `full_normalize` | `latex-toolkit full-normalize` |
| `lt_greek_latex2unicode`, `greek_latex2unicode` | `latex-toolkit greek-latex2unicode` |
| `lt_greek_unicode2latex`, `greek_unicode2latex` | `latex-toolkit greek-unicode2latex` |
| `lt_math_dollar2latex`, `math_dollar2latex` | `latex-toolkit math-dollar2latex` |
| `lt_math_latex2dollar`, `math_latex2dollar` | `latex-toolkit math-latex2dollar` |
| `lt_sentence_per_line`, `sentence_per_line` | `latex-toolkit sentence-per-line` |
| `lt_syntax_regularizer`, `syntax_regularizer` | `latex-toolkit syntax-regularizer` |
| `lt_template`, `template` | `latex-toolkit template` |
| `mdt_brace_args` | `latex-toolkit mdt-brace-args` |
| `mdt_full_normalize` | `latex-toolkit mdt-full-normalize` |
| `mdt_greek_latex2unicode` | `latex-toolkit mdt-greek-latex2unicode` |
| `mdt_greek_unicode2latex` | `latex-toolkit mdt-greek-unicode2latex` |
| `mdt_math_dollar2latex` | `latex-toolkit mdt-math-dollar2latex` |
| `mdt_math_latex2dollar` | `latex-toolkit mdt-math-latex2dollar` |
| `mdt_sentence_per_line` | `latex-toolkit mdt-sentence-per-line` |
| `mdt_syntax_regularizer` | `latex-toolkit mdt-syntax-regularizer` |
| `python -m latex_toolkit.sentence_per_line` | still works; also `python -m latex_toolkit sentence-per-line` |

For example, the Emacs filter that ran `lt_sentence_per_line --stdin` on a
region runs `latex-toolkit sentence-per-line --stdin`.

## Documentation

- Each command's README (linked above): what it changes and what it keeps.
- [`docs/README.md`](docs/README.md): the index of the development documents,
  among them [`docs/development_guide.md`](docs/development_guide.md) (layout,
  how to add a command, tests).
