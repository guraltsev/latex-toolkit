# Command Documentation Guide

Each command package under `src/latex_toolkit/` must have a local
`README.md` that explains:
- what the command does
- how to run the command

The root `README.md` is a short summary of the toolkit with links to per-command `README.md`

## README Shape

Use this structure unless a command has a strong reason to differ:

````markdown
# `<command-name>`

One short paragraph stating the command purpose, source syntax, and target
syntax.

## Use Cases

- Common case where this command is the right tool.
- Any important reverse or pipeline relationship.

## Usage

```sh
latex-toolkit <command-name> paper.tex             # in place; the original goes to .backup/
latex-toolkit <command-name> paper.tex -o out.tex  # into another file
latex-toolkit <command-name> --stdin < paper.tex   # a filter: standard input to standard output
latex-toolkit <command-name>                       # the clipboard (also: --clipboard)
```

The shared options (`-o`, `-B`, `--stdin`, `--clipboard`) are those of every
command (`docs/development_guide.md`); describe them in one sentence. Add an
`## Options` table only for options of this command alone.

## Examples

Show small before-and-after examples for mutating transforms, stdout examples
for reporting commands, and input/output clipboard examples for clipboard-only
pipelines.

## Behavior Notes

- What is deliberately converted.
- What is deliberately preserved.
- How comments, escaped syntax, nested environments, include paths, duplicate
  results, unmatched delimiters, or invalid options behave.
- Any external tool or configuration file requirements.

## Python API

Mention public callable entrypoints when useful, usually the command module's
`transform_text(...)`. For pipeline commands, mention whether the Python
API accepts configuration such as `macros_file`.

Reverse-alias commands explicitly say which command they call and which
direction is forced. For example, `proof2proofstar` is the reverse-direction
alias for `proofstar2proof`; it does not expose an independent `--reverse`
flag.

## Related Commands

List reverse commands, pipeline neighbors, or command-family siblings.

Commands with configuration files include the minimal valid file shape, path
requirements, replacement-vs-extension semantics, and failure behavior before
input or clipboard contents are changed.

## Naming

Use the command name as the README title, for example `sentence-per-line`: the
package folder name with `_` replaced by `-`. Python module paths keep the
package name (`latex_toolkit.sentence_per_line`).
