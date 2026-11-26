# `sentence-per-line`

Put each LaTeX prose sentence on its own source line, changing only
whitespace. Wrapped lines of one sentence are joined, a sentence boundary
becomes a line break, and nothing else changes: no character is added or
removed, and no whitespace appears where the input had none. Because it is
idempotent, it serves both to reformat papers and as a normalizer before
sentence-level diffs.

In a complete document only the top-level `document` body is formatted; input
without one is a fragment.

## Use Cases

- Keep prose source readable in reviews and diffs: one sentence per line.
- Normalize two versions of a text before comparing them sentence by sentence.
- Filter a region in an editor (`--stdin`), as the Emacs filter tools do.

## Usage

```sh
latex-toolkit sentence-per-line paper.tex             # in place; the original goes to .backup/
latex-toolkit sentence-per-line paper.tex -o out.tex  # into another file; paper.tex is kept
latex-toolkit sentence-per-line --stdin < paper.tex   # a filter: standard input to standard output
latex-toolkit sentence-per-line                       # the clipboard (also: --clipboard)
```

The options are those of every command (`latex-toolkit sentence-per-line --help`):
`-o`, `--output` writes elsewhere and makes no backup; `-B`, `--no-backup` overwrites
without a backup; `--stdin` reads UTF-8 LaTeX from standard input and writes
only the result to standard output; `--clipboard` transforms the clipboard.
Without `latex-toolkit` on PATH, run `python -m latex_toolkit sentence-per-line` with the
environment's Python.

## Examples

```latex
\begin{theorem}[Main]\label{thm:main}
Let $x$ be real. Then $x^2\ge 0$, see Thm.~\ref{a}.
\end{theorem} Some text. More text.\footnote{A note. Another.} Last.
```

becomes

```latex
\begin{theorem}[Main]\label{thm:main}
Let $x$ be real.
Then $x^2\ge 0$, see Thm.~\ref{a}.
\end{theorem}
Some text.
More text.\footnote{A note.
Another.}
Last.
```

## Behavior Notes

- Only whitespace changes. A final check compares the result with the input;
  if they differ in anything but whitespace (or a paragraph break or the line
  end after a comment would change), the input is returned unchanged with a
  warning on standard error.
- Structure stays on lines of its own: `\begin{...}` with its optional argument
  and a `\label` right after it, `\end{...}`, `\item` (each item starts a line,
  its text follows on that line and its sentences are split), sectioning
  commands `\part` to `\subparagraph` (also starred, with a following
  `\label`), `\label` lines, `\maketitle`, `\tableofcontents`, `\appendix`,
  `\bibliography`, `\bibliographystyle`, `\printbibliography`, page breaks,
  and displays. Where the input has no whitespace next to them, none is added.
- Kept exactly: paragraph breaks, comments and the line end that closes them,
  inline math, `\verb`, display math (`\[...\]`, `$$...$$`, `equation`,
  `align` and the other display environments) with the layout around it,
  verbatim-like environments, and tables, figures, `tikzpicture` and
  `thebibliography`.
- Captions and footnotes are formatted inside. A footnote separated from its
  word by a space goes on a line of its own; an attached one stays attached.
- Sentence boundaries come from `snapper` (installed with `snapper-fmt`):
  abbreviations such as `i.e.`, `e.g.`, `cf.`, `Fig.~2`, `et al.` and
  `Thm.~\ref{..}` do not end a sentence. A tie `~` is kept exactly.
- A new line break takes the indentation of the line it breaks; an existing
  one keeps its indentation.
- Input that pylatexenc reports as unbalanced or incomplete is returned
  unchanged with a warning; when only the preamble is the problem, the
  `document` body is still formatted.
- A missing or failing `snapper` is an error (exit status 1); nothing is
  written.

## Python API

`transform_text(source)` formats complete documents or fragments.

## Related Commands

`full-normalize` composes this formatter with `math-dollar2latex`,
`syntax-regularizer`, `brace-args` and `eqnum-label`.
`mdt-sentence-per-line` is the MyST Markdown counterpart.
