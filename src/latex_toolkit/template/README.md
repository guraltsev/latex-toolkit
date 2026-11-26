# `template`

Provide a small, customizable parser-based LaTeX transformation template. The
included example traverses every node in each top-level `document` body and
renames the `\emph` macro to `\textbf`, including occurrences nested in macro
arguments, groups, math, and environments. The LaTeX is then recomposed from
the modified syntax tree.

Text outside `document` environments, including the preamble, is preserved.
Unlike the other transformation commands, this template operates only on
complete document bodies; it is intended to be edited by extending
`DocumentTransformer` with node-specific visitor methods.

## Use Cases

- Prototype a parser-based document transformation for a project-specific rule.
- Extend `DocumentTransformer` with visitors for selected LaTeX node classes.

## Usage

```sh
latex-toolkit template paper.tex             # in place; the original goes to .backup/
latex-toolkit template paper.tex -o out.tex  # into another file; paper.tex is kept
latex-toolkit template --stdin < paper.tex   # a filter: standard input to standard output
latex-toolkit template                       # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit template --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 LaTeX from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit template` with the
environment's Python.

## Python API

`transform_text(source)` performs the example transformation. Customize
`DocumentTransformer` to define another node transformation.

## Examples

Inside a document body, `\emph{Important}` becomes `\textbf{Important}`.

## Behavior Notes

Only top-level `document` bodies are traversed; the preamble and source outside
those environments are preserved. Extend `DocumentTransformer` with visitor
methods to define another node-specific transformation.

## Related Commands

`brace-args` is another parser-based document transformation with a fixed rule.
