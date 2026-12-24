# Python

### PY-1

Ruff formats and checks all Python. We list the rule groups we use, and never select `ALL`.

- Source: [ruff linter](https://docs.astral.sh/ruff/linter/): `ALL` turns on new rules with each upgrade
- Mark: common practice
- Check: in place (`python-style`). Locked (`languages`) for notebooks.

### PY-2

All Python has types, checked by basedpyright in its `recommended` mode. Warnings fail.

- Source: [basedpyright configuration](https://docs.basedpyright.com/latest/configuration/config-files/)
- Mark: our own judgement
- Check: in place (`python-types`)

### PY-3

Public functions and classes in `tools/` have a docstring in Google style. Elsewhere it is optional.

- Source: [Google Python style guide](https://google.github.io/styleguide/pyguide.html)
- Mark: common practice
- Check: in place (`python-style`)

### PY-4

Catch only the errors you expect, and let the rest through. When you turn one error into another, use `raise ... from`.

- Source: [Python tutorial, errors](https://docs.python.org/3/tutorial/errors.html)
- Mark: common practice
- Check: in place (`python-style`) for catching everything and for a missing `from`. A reviewer judges the rest.

### PY-5

All Python packages share one uv workspace. Package code sits under `src/`, and its tests under `tests/`.

- Source: [src layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/), [uv workspaces](https://docs.astral.sh/uv/concepts/projects/workspaces/)
- Mark: common practice
- Check: in place (`dependencies`): Python stands in a package, in `src/` or `tests/`. A reviewer looks at the workspace.
