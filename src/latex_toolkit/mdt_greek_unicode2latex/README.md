# `mdt-greek-unicode2latex`

Converts recognized Unicode math symbols to LaTeX macros inside explicit MyST
Markdown math spans only, including the common symbols supported by
`greek-unicode2latex`.

## Usage

```sh
latex-toolkit mdt-greek-unicode2latex paper.md            # in place; the original goes to .backup/
latex-toolkit mdt-greek-unicode2latex paper.md -o out.md  # into another file; paper.md is kept
latex-toolkit mdt-greek-unicode2latex --stdin < paper.md  # a filter: standard input to standard output
latex-toolkit mdt-greek-unicode2latex                     # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit mdt-greek-unicode2latex --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 MyST Markdown from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit mdt-greek-unicode2latex` with the
environment's Python.
