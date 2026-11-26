# Documentation Index

Long-lived repository guidance lives in this directory. How to install and use
the toolkit is in the top-level `README.md`; each command's behavior is in its
`src/latex_toolkit/<command>/README.md`.

- `development_guide.md`: the layout (the root program `latex-toolkit`, the
  dispatcher, one folder per command), how to add a command, the shared
  library, and how to run the tests, ruff and mypy.
- `command_documentation_guide.md`: what each command's `README.md` contains.
- `python_rules.md`: Python implementation style, including code organization
  and block comments.
- `docstring_schema.md`: public and private Python docstring style.
- `tests.md`: testing policy and what belongs in the test suite.
- `issues/`: open issues and design reports.

`AGENTS.md` is only a pointer to these files. Put human-facing rationale and style rules here.
