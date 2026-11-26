# `math-dollar2latex`

Convert parsed dollar-delimited math without modifying its contents: inline
`$...$` becomes `\(...\)`, and display `$$...$$` becomes `\[...\]`. Because
the conversion is parser-based, escaped dollar signs, comments, literal text,
and already command-delimited math are not mistaken for targets.

In complete LaTeX documents, only math in top-level `document` bodies changes;
the preamble remains untouched. Input without a `document` environment is
treated as a fragment. See `math-latex2dollar` for the exact reverse conversion.

## Use Cases

- Standardize dollar-delimited math to command-style LaTeX delimiters.
- Convert formulas before tools that distinguish inline and display commands.

## Usage

```sh
latex-toolkit math-dollar2latex paper.tex             # in place; the original goes to .backup/
latex-toolkit math-dollar2latex paper.tex -o out.tex  # into another file; paper.tex is kept
latex-toolkit math-dollar2latex --stdin < paper.tex   # a filter: standard input to standard output
latex-toolkit math-dollar2latex                       # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit math-dollar2latex --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 LaTeX from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit math-dollar2latex` with the
environment's Python.

## Python API

`transform_text(source)` converts document bodies or LaTeX fragments.

## Examples

`$x$` becomes `\(x\)` and `$$y$$` becomes `\[y\]`; their contents are unchanged.

## Behavior Notes

Only parsed math delimiters in document bodies or fragments are changed.
Escaped dollars, comments, and already command-delimited math are preserved.

## Related Commands

`math-latex2dollar` performs the reverse conversion.
