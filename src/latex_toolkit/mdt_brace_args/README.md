# `mdt-brace-args`

Applies the toolkit's TeX bracing rules only inside explicit MyST Markdown math
spans.  See [`mdt-full-normalize`](../mdt_full_normalize/README.md) for its
preservation contract.

## Usage

```sh
latex-toolkit mdt-brace-args paper.md            # in place; the original goes to .backup/
latex-toolkit mdt-brace-args paper.md -o out.md  # into another file; paper.md is kept
latex-toolkit mdt-brace-args --stdin < paper.md  # a filter: standard input to standard output
latex-toolkit mdt-brace-args                     # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit mdt-brace-args --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 MyST Markdown from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit mdt-brace-args` with the
environment's Python.
