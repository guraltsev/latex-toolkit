# `mdt-full-normalize`

`mdt-full-normalize` canonically formats a deliberately small MyST Markdown
dialect.  It composes prose whitespace regularization, `\\(...\\)` to `$...$`
conversion, line-oriented `\\[...\\]` to `$$...$$` conversion, TeX math
bracing, and conservative sentence-per-line prose formatting.

It uses MyST (`myst-parser`) on a CommonMark base.  TeX math is the selected
extension; GFM tables, task lists, and strikethrough are intentionally opaque
until a canonical renderer policy is added.

Only ordinary paragraphs and atx headings receive layout changes.  YAML/TOML
front matter, fences and indented code, inline code, HTML, links and image
destinations/titles, reference definitions, tables, thematic breaks, lists,
block quotes, setext headings, hard breaks, and all existing math content are
preserved exactly.  The delimiter command changes only the delimiters, and it
converts display delimiters only when `\\[` and `\\]` appear on otherwise
blank lines.  Unsupported or malformed source is left opaque.

Sentence boundaries come from `snapper`, as for the LaTeX `sentence-per-line`,
so abbreviations (`i.e.`, `Fig. 2`, `et al.`, `Dr.`), initials and decimals do
not end a sentence. Display math (`$$`, `\\[`) that starts its own line keeps
its lines, also inside a paragraph.

## Usage

```sh
latex-toolkit mdt-full-normalize paper.md            # in place; the original goes to .backup/
latex-toolkit mdt-full-normalize paper.md -o out.md  # into another file; paper.md is kept
latex-toolkit mdt-full-normalize --stdin < paper.md  # a filter: standard input to standard output
latex-toolkit mdt-full-normalize                     # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit mdt-full-normalize --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 MyST Markdown from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit mdt-full-normalize` with the
environment's Python.
