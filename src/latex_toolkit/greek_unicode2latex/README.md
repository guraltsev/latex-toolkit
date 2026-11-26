# `greek-unicode2latex`

Convert Unicode Greek and selected common math symbols to conventional LaTeX
macros only in parsed math mode. Inline/display delimiters and common math
environments are supported; prose, comments, and complete-document preambles
are preserved.

## Use Cases

- Convert Unicode Greek symbols into conventional LaTeX math notation.
- Canonicalize `∅`, `∖`, `≤`, `∧`, and `→` as `\emptyset`, `\setminus`,
  `\leq`, `\wedge`, and `\to`.
- Prepare formulas for workflows that expect LaTeX control words.

## Usage

```sh
latex-toolkit greek-unicode2latex paper.tex             # in place; the original goes to .backup/
latex-toolkit greek-unicode2latex paper.tex -o out.tex  # into another file; paper.tex is kept
latex-toolkit greek-unicode2latex --stdin < paper.tex   # a filter: standard input to standard output
latex-toolkit greek-unicode2latex                       # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit greek-unicode2latex --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 LaTeX from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit greek-unicode2latex` with the
environment's Python.

## Python API

Call `transform_text(source)` for in-memory conversion.

## Examples

`$α + Ω$` becomes `$\alpha + \Omega$`, while Unicode letters in prose remain unchanged.

## Behavior Notes

Only parsed math delimiters and supported math environments are changed.
Complete-document preambles, prose, comments, and unsupported symbols are preserved.

## Related Commands

`greek-latex2unicode` performs the opposite direction.
