# `math-latex2dollar`

Convert parsed command-delimited math without modifying its contents: inline
`\(...\)` becomes `$...$`, and display `\[...\]` becomes `$$...$$`. The
conversion changes delimiters only, so unrelated text and non-target math
syntax remain as written.

In complete LaTeX documents, only math in top-level `document` bodies changes;
the preamble remains untouched. Input without a `document` environment is
treated as a fragment. This is the exact reverse of `math-dollar2latex` for
supported math delimiters.

## Use Cases

- Convert command-style math delimiters to dollar syntax for a downstream tool.
- Reverse a `math-dollar2latex` conversion.

## Usage

```sh
latex-toolkit math-latex2dollar paper.tex             # in place; the original goes to .backup/
latex-toolkit math-latex2dollar paper.tex -o out.tex  # into another file; paper.tex is kept
latex-toolkit math-latex2dollar --stdin < paper.tex   # a filter: standard input to standard output
latex-toolkit math-latex2dollar                       # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit math-latex2dollar --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 LaTeX from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit math-latex2dollar` with the
environment's Python.

## Python API

`transform_text(source)` converts document bodies or LaTeX fragments.

## Examples

`\(x\)` becomes `$x$` and `\[y\]` becomes `$$y$$`; their contents are unchanged.

## Behavior Notes

Only parsed command-style math delimiters in document bodies or fragments are
changed. Unmatched or unrelated source is preserved.

## Related Commands

`math-dollar2latex` performs the reverse conversion.
