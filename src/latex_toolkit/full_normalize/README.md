# `full-normalize`

Apply the toolkit's complete normalization pipeline: dollar-to-command math
delimiter conversion, syntax regularization, parsed macro-argument and
math-script bracing, prose sentence-per-line formatting, then syntax
regularization again, then equation-number label normalization. The first stage converts `$...$` to `\(...\)` and
`$$...$$` to `\[...\]`; the syntax stages remove ordinary indentation, unwrap
eligible inline math, and normalize structural line breaks; the bracing stage
makes parsed mandatory arguments and math scripts explicit; the prose stage
joins wrapped prose and starts each sentence on its own line. The final pass
ensures the sentence formatter's output follows the same syntax-layout rules.

The pipeline preserves protected math, table-like, verbatim-like, and
structural source regions according to its component commands. In complete
documents it changes only top-level `document` bodies; fragments are processed
in full. It requires `snapper-fmt` through the sentence-formatting stage.

## Use Cases

- Apply the toolkit's syntax and prose layout conventions in one pipeline.
- Normalize fragments or complete document bodies before review or publication.

## Usage

```sh
latex-toolkit full-normalize paper.tex             # in place; the original goes to .backup/
latex-toolkit full-normalize paper.tex -o out.tex  # into another file; paper.tex is kept
latex-toolkit full-normalize --stdin < paper.tex   # a filter: standard input to standard output
latex-toolkit full-normalize                       # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit full-normalize --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 LaTeX from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit full-normalize` with the
environment's Python.

## Python API

`transform_text(source)` runs the complete pipeline in memory.

## Examples

Wrapped prose is joined within a sentence, sentence boundaries become physical
line breaks, dollar-delimited math becomes command-delimited math, and parsed
macro arguments and math scripts receive explicit braces.

## Behavior Notes

The pipeline requires `snapper-fmt`; failures leave the destination unopened.
Protected regions follow the contracts of `math-dollar2latex`,
`syntax-regularizer`, `brace-args`, and `sentence-per-line`.

## Related Commands

`math-dollar2latex`, `syntax-regularizer`, `brace-args`, `sentence-per-line`,
and `eqnum-label` are the component commands used by this pipeline.
