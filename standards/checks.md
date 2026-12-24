# Checks and hooks

### CHK-1

One command runs every check: `uv run check`. It gives the same answer on Windows and Linux.

- Source: [Fowler, continuous integration](https://martinfowler.com/articles/continuousIntegration.html)
- Mark: common practice
- Check: reviewer, until the [workflow](../.github/workflows/check.yml) has passed on both systems. In place (`layout`) for symbolic links and submodules, and in place (`languages`) for programs without rules, because both differ per system.

### CHK-2

The quick checks run before each commit, in about 10 seconds. All checks run before work reaches the owner's copy, in about 10 minutes. Slow checks run at night.

- Source: [Fowler](https://martinfowler.com/articles/continuousIntegration.html) for the 10 minutes and the later stage. The 10 seconds are ours.
- Mark: common practice
- Check: in place (`tests`) for the hooks and their options. A reviewer looks at the times, which the command prints. There are no slow checks yet. [Git lets anyone skip a commit hook](https://git-scm.com/docs/githooks), so the full run decides.

### CHK-3

Prototypes follow the same rules as finished code.

- Source: none
- Mark: our own judgement
- Check: in place (`size`). No check has an exception for prototypes, and the test for that uses this one.

### CHK-4

An exception stands next to the code it covers, names one rule and gives a reason. An exception that is no longer needed is removed. The forms are:

| For | Form |
|---|---|
| Our own checks | `# check: allow SIZ-1: the reason` |
| Ruff | `# noqa: C901 the reason` |
| Basedpyright | `# pyright: ignore[reportAny] the reason` |

It stands on the line itself. For a long file it stands in the first ten lines, and for a copy anywhere in it.

- Source: [ruff](https://docs.astral.sh/ruff/linter/) can report unused exceptions
- Mark: our own judgement
- Check: in place (`exceptions`), and in place (`python-style`, `python-types`) for exceptions that are no longer needed

### CHK-5

Every check has an example that breaks its rule, and a test that shows the example is refused.

- Source: none
- Mark: our own judgement
- Check: in place (`tests`)

### CHK-6

The owner reviews the rules after the first mission port. A rule that caught nothing and cost time is removed.

- Source: none
- Mark: our own judgement
- Check: reviewer
