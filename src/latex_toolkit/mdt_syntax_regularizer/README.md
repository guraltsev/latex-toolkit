# `mdt-syntax-regularizer`

Canonicalizes soft wrapping and whitespace in supported MyST Markdown prose.
See [`mdt-full-normalize`](../mdt_full_normalize/README.md) for the dialect and
the constructs this command preserves byte-for-byte.

## Usage

```sh
latex-toolkit mdt-syntax-regularizer paper.md            # in place; the original goes to .backup/
latex-toolkit mdt-syntax-regularizer paper.md -o out.md  # into another file; paper.md is kept
latex-toolkit mdt-syntax-regularizer --stdin < paper.md  # a filter: standard input to standard output
latex-toolkit mdt-syntax-regularizer                     # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit mdt-syntax-regularizer --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 MyST Markdown from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit mdt-syntax-regularizer` with the
environment's Python.
