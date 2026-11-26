# `mdt-math-latex2dollar`

Converts safe MyST Markdown `\\(...\\)` math to `$...$` and line-oriented
`\\[...\\]` displays to `$$...$$`.  Protected Markdown source remains unchanged;
the exact scope is documented in [`mdt-full-normalize`](../mdt_full_normalize/README.md).

## Usage

```sh
latex-toolkit mdt-math-latex2dollar paper.md            # in place; the original goes to .backup/
latex-toolkit mdt-math-latex2dollar paper.md -o out.md  # into another file; paper.md is kept
latex-toolkit mdt-math-latex2dollar --stdin < paper.md  # a filter: standard input to standard output
latex-toolkit mdt-math-latex2dollar                     # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit mdt-math-latex2dollar --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 MyST Markdown from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit mdt-math-latex2dollar` with the
environment's Python.
