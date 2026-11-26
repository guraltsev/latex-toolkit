# `greek-latex2unicode`

Convert conventional LaTeX Greek macros and selected common math macros to
Unicode symbols only in parsed math mode. This is the reverse of
`greek-unicode2latex` and preserves prose, comments, and complete-document
preambles.

## Use Cases

- Convert recognized Greek control words for Unicode-aware editing or analysis.
- Convert canonical and alias spellings such as `\emptyset`/`\varnothing`,
  `\setminus`/`\smallsetminus`, `\leq`/`\le`, `\wedge`/`\land`, and
  `\to`/`\rightarrow`.
- Reverse a `greek-unicode2latex` conversion.

## Usage

```sh
latex-toolkit greek-latex2unicode paper.tex             # in place; the original goes to .backup/
latex-toolkit greek-latex2unicode paper.tex -o out.tex  # into another file; paper.tex is kept
latex-toolkit greek-latex2unicode --stdin < paper.tex   # a filter: standard input to standard output
latex-toolkit greek-latex2unicode                       # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit greek-latex2unicode --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 LaTeX from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit greek-latex2unicode` with the
environment's Python.

## Python API

Call `transform_text(source)` for in-memory conversion.

## Examples

`$\alpha + \Omega$` becomes `$α + Ω$`, while the same macros in prose remain unchanged.

## Behavior Notes

Only parsed math delimiters and supported math environments are changed.
Complete-document preambles, prose, comments, and unsupported macros are preserved.

## Related Commands

`greek-unicode2latex` performs the opposite direction.
