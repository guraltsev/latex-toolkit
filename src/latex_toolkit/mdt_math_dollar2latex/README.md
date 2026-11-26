# `mdt-math-dollar2latex`

Provides optional explicit-dollar interoperability for MyST Markdown.  It is
never part of `mdt-full-normalize`; see the main command README for scope.

## Usage

```sh
latex-toolkit mdt-math-dollar2latex paper.md            # in place; the original goes to .backup/
latex-toolkit mdt-math-dollar2latex paper.md -o out.md  # into another file; paper.md is kept
latex-toolkit mdt-math-dollar2latex --stdin < paper.md  # a filter: standard input to standard output
latex-toolkit mdt-math-dollar2latex                     # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit mdt-math-dollar2latex --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 MyST Markdown from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit mdt-math-dollar2latex` with the
environment's Python.
