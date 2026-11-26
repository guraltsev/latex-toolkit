# `brace-args`

Make implicit single-token arguments explicit without changing their contents.
The command uses the LaTeX parser to add braces around unbraced mandatory macro
arguments and ungrouped math-script operands: for example, `\mathcal A`
becomes `\mathcal{A}`, `\frac12` becomes `\frac{1}{2}`, and `x_1^2` becomes
`x_{1}^{2}`. It preserves arguments that are already grouped, plus optional and
star arguments. The project shorthand commands `\FT`, `\mb`, `\mbb`, `\mbf`,
`\mc`, `\mf`, and `\ms` are recognized as one-mandatory-argument macros.

In a complete document, only top-level `document` bodies are changed; the
preamble is retained verbatim. Input without a `document` environment is
treated as a LaTeX fragment.

## Use Cases

- Normalize implicit macro arguments and math scripts before downstream tooling.
- Keep complete-document preambles unchanged while formatting document bodies.

## Usage

```sh
latex-toolkit brace-args paper.tex             # in place; the original goes to .backup/
latex-toolkit brace-args paper.tex -o out.tex  # into another file; paper.tex is kept
latex-toolkit brace-args --stdin < paper.tex   # a filter: standard input to standard output
latex-toolkit brace-args                       # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit brace-args --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 LaTeX from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit brace-args` with the
environment's Python.

## Python API

`transform_text(source)` returns braced LaTeX source.

## Examples

`\mathcal A + x_1` becomes `\mathcal{A} + x_{1}`; already grouped arguments,
optional arguments, and star arguments remain unchanged.

## Behavior Notes

Complete documents keep their preambles unchanged. Invalid input-mode
combinations are rejected before transformation.

## Related Commands

`syntax-regularizer` is a neighboring source-layout transform; `template`
provides a customizable parser-based transformation skeleton.
