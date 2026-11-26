# `mdt-greek-latex2unicode`

Converts recognized LaTeX math macros to Unicode inside explicit MyST Markdown
math spans only, including the aliases supported by `greek-latex2unicode`.

## Usage

```sh
latex-toolkit mdt-greek-latex2unicode paper.md            # in place; the original goes to .backup/
latex-toolkit mdt-greek-latex2unicode paper.md -o out.md  # into another file; paper.md is kept
latex-toolkit mdt-greek-latex2unicode --stdin < paper.md  # a filter: standard input to standard output
latex-toolkit mdt-greek-latex2unicode                     # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit mdt-greek-latex2unicode --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 MyST Markdown from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit mdt-greek-latex2unicode` with the
environment's Python.
