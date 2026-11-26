# `notes`

Takes the conversation notes, `\toLLM{...}` (the author to the LLM) and `\fromLLM{...}` (its answer), out of a LaTeX
file, so that a version without them can go to a coauthor, and puts them back into the version that comes back.

## Use Cases

- Send a coauthor a clean version of a paper you discuss with an LLM inside the source.
- Bring your notes back into the coauthor's edited version, without retyping them.

## Usage

```sh
latex-toolkit notes strip paper.tex                    # writes paper.clean.tex and paper.notes.json; paper.tex is unchanged
latex-toolkit notes strip paper.tex -o send/paper.tex --notes paper.notes.json
latex-toolkit notes apply paper.notes.json back.tex    # puts the notes into back.tex (the original goes to .backup/)
latex-toolkit notes apply paper.notes.json back.tex -o merged.tex
latex-toolkit notes show paper.notes.json              # the notes, with their lines
```

## Options

| Option | Action | Does |
| --- | --- | --- |
| `-o FILE` | strip, apply | the clean copy (strip; default `NAME.clean.tex`), or the result (apply; `TARGET` stays unchanged) |
| `--notes FILE` | strip | the notes file (default `NAME.notes.json`) |
| `--macro NAME` | strip | a note macro, without backslash; repeat for several (default `toLLM`, `fromLLM`) |
| `-B` | apply | no backup of `TARGET` |
| `--json` | apply | the report as JSON on standard output |

Exit status: 0 done; 3 `apply` left places to review; 1 an error; 2 a wrong command line.

## Examples

`strip` on

```latex
Let $x$ be real \toLLM{is it?} \fromLLM{yes}. Then done.
\toLLM{say more here}
Next sentence.
```

writes the clean copy

```latex
Let $x$ be real. Then done.
Next sentence.
```

and a notes file with two places: the inline pair (question and answer stay together) and the note on its own line.
`apply` on the coauthor's version (here with a new first line and the last sentence changed) gives back:

```latex
Intro added.
Let $x$ be real \toLLM{is it?} \fromLLM{yes}. Then done.
\toLLM{say more here}
Next sentence, edited.
```

## Behavior Notes

- **What is a note:** a call of a note macro with its braced argument, outside comments; braces inside it are matched,
  and `\{`, `\}` are text. Notes separated only by spaces and line breaks are one place.
- **What is removed:** a note alone on its lines is removed with them; an inline note with the space before it, so no
  double space or space before punctuation remains.
- **The notes file** (JSON, format `latex-toolkit-notes/1`) records, for each place, the exact removed text, the clean
  text before and after it, the clean line and column, and the notes; and the unified diff of the removal.
- **How `apply` places a note**, in this order: the text before and after it (`exact`), shorter parts of both
  (`context`), the text on one side alone, when unique (`context`), the line it was on, unchanged (`line`), the most
  similar line, if similar enough (`similar`, at its end). `similar` and `unplaced` places are not certain: `apply`
  writes them to `NAME.notes.review.json` (with their notes and context) and exits 3. The style-kit skill
  `msty-reapply-notes` lets an LLM place or check them by meaning.
- `apply` finds every place in the unchanged text first and inserts from the end, so notes do not move each other.
- On the clean copy itself, `apply` gives back the original file exactly.

## Python API

`strip_notes(text, macros=("toLLM", "fromLLM"))` returns the clean text and the records of the places;
`apply_notes(record, text)` returns the text with the notes and one report per place.
