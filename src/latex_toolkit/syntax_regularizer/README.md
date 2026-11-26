# `syntax-regularizer`

Regularize physical-line layout without changing LaTeX content. It removes
leading indentation from ordinary prose, unwraps uncommented inline math, and
places display-math delimiters, environment delimiters, list items, and
sectioning commands on their intended lines. Sectioning commands receive one
following blank line; structural delimiters are isolated without adding blank
lines.

Math containing a real comment is preserved byte-for-byte. The internal layout
of display math, table-like environments, and verbatim-like environments is
also preserved. In complete documents, regularization is limited to top-level
`document` bodies; a fragment is regularized in full. Source that cannot be
parsed safely is returned unchanged.

## Use Cases

- Apply consistent physical-line layout to LaTeX source before formatting review.
- Regularize prose and delimiters while protecting math and structural regions.

## Usage

```sh
latex-toolkit syntax-regularizer paper.tex             # in place; the original goes to .backup/
latex-toolkit syntax-regularizer paper.tex -o out.tex  # into another file; paper.tex is kept
latex-toolkit syntax-regularizer --stdin < paper.tex   # a filter: standard input to standard output
latex-toolkit syntax-regularizer                       # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit syntax-regularizer --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 LaTeX from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit syntax-regularizer` with the
environment's Python.

## Python API

`transform_text(source)` regularizes complete document bodies or fragments.

## Examples

Indented prose is left-aligned, while eligible inline math is unwrapped and
display delimiters are isolated on their own lines.

## Behavior Notes

Math containing comments, display math contents, tables, and verbatim-like
environments retain their protected layout. Unsafe incomplete input is unchanged.

## Related Commands

`full-normalize` applies this command around `brace-args` and
`sentence-per-line`, after `math-dollar2latex` standardizes math delimiters.
