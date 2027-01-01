# Checks and hooks

### CHK-1

One command runs every check: `uv run check`. It gives the same answer on Windows and Linux.

- Source: [Fowler, continuous integration](https://martinfowler.com/articles/continuousIntegration.html)
- Mark: common practice
- Check: reviewer, who looks at the [workflow](../.github/workflows/check.yml): it runs the command on both systems after each push to GitHub. In place (`layout`, `languages`) for what differs per system or what no check reads: links, ignored files and unknown kinds of files.

### CHK-2

The quick checks run before each commit, in about 10 seconds. All checks run before each push, in about 10 minutes, but a test that would read only what it read when it last passed is not run again. GitHub runs every test after each push. Slow checks run at night.

- Source: [Fowler](https://martinfowler.com/articles/continuousIntegration.html) for the 10 minutes and the later stage. The 10 seconds are ours.
- Mark: common practice
- Check: in place (`tests`) for the hooks and their options. A reviewer looks at the times, which the command prints. There are no slow checks yet. The hook before a push looks at the files as they are, so commit first. [Git lets anyone skip a hook](https://git-scm.com/docs/githooks), so the full run on GitHub decides.

### CHK-3

Prototypes follow the same rules as finished code.

- Source: none
- Mark: our own judgement
- Check: in place (`size`). No check has an exception for prototypes.

### CHK-4

An exception stands next to the code it covers, names one rule and gives a reason. An exception that is no longer needed is removed. The forms are:

| For | Form |
|---|---|
| A long file, or a third copy | `# check: allow SIZ-1: the reason` |
| An invented address or path in an example | `# check: allow COM-7/details: the reason` |
| Ruff | `# noqa: C901 the reason` |
| Basedpyright | `# pyright: ignore[reportAny] the reason` |
| Oxlint | `// oxlint-disable-next-line no-debugger -- the reason` |
| TypeScript | `// @ts-expect-error TS2322: the reason` |

Nothing else has an exception. A failing test, a secret or a private link is always repaired, and so is a border: the raw controls, the door of a screen, `any`, a circle of imports and a test that is switched off. The list is in [settings.py](../checks/src/checks/settings.py).

An exception stands on the line itself. For a long file it stands in the first ten lines, and for a copy anywhere in it.

- Source: [ruff](https://docs.astral.sh/ruff/linter/) can report unused exceptions
- Mark: our own judgement
- Check: in place (`exceptions`, `languages`) for the forms and for settings beside the ones at the root, and in place (`python-style`, `python-types`, `typescript`, `ts-lint`) for exceptions that are no longer needed

### CHK-5

Every check has an example that breaks its rule, and a test that shows the example is refused.

- Source: none
- Mark: our own judgement
- Check: in place (`tests`). An example may cover several rules that one check refuses in the same way, and then it names them.

### CHK-6

The owner reviews the rules after the first mission port. A rule that caught nothing and cost time is removed.

- Source: none
- Mark: our own judgement
- Check: reviewer
