# `mdt-sentence-per-line`

Formats sentences in ordinary MyST Markdown paragraphs.  See
[`mdt-full-normalize`](../mdt_full_normalize/README.md) for the supported
dialect, preservation matrix, and sentence-boundary limitations.

## Usage

```sh
latex-toolkit mdt-sentence-per-line paper.md            # in place; the original goes to .backup/
latex-toolkit mdt-sentence-per-line paper.md -o out.md  # into another file; paper.md is kept
latex-toolkit mdt-sentence-per-line --stdin < paper.md  # a filter: standard input to standard output
latex-toolkit mdt-sentence-per-line                     # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit mdt-sentence-per-line --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 MyST Markdown from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit mdt-sentence-per-line` with the
environment's Python.
