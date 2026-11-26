# `eqnum-label`

Normalize display-math label placement, with or without `\eqnum`. The command
always writes one space in an adjacent `\eqnum\label{...}` pair. In `\[...]`,
`equation`, and `equation*` displays, one label moves to the first content
line. In `align`, `alignat`, and `flalign` variants, a label before a row
terminator moves to its own line immediately after that `\\`.

## Usage

```sh
latex-toolkit eqnum-label paper.tex             # in place; the original goes to .backup/
latex-toolkit eqnum-label paper.tex -o out.tex  # into another file; paper.tex is kept
latex-toolkit eqnum-label --stdin < paper.tex   # a filter: standard input to standard output
latex-toolkit eqnum-label                       # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit eqnum-label --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 LaTeX from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit eqnum-label` with the
environment's Python.

## Python API

`transform_text(source)` returns the normalized fragment or document.
