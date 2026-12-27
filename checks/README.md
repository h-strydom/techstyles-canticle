# checks

The command `uv run check` and the commit hooks. It guards the rules in [standards/](../standards/README.md).

- **Belongs here:** a check, the settings that several checks share, and an example that breaks each rule.
- **Does not belong here:** anything that a project or a tool uses.
- **May use:** nothing else from this repository ([LAY-1](../standards/layout.md#lay-1)).

Why it is built this way: [decision 0005](../standards/decisions/0005-checks-are-apart-and-run-with-uv.md) and [decision 0006](../standards/decisions/0006-programs-behind-the-checks.md).

## Use

You need git and [uv](https://docs.astral.sh/uv/). Restart VS Code after you install uv. uv installs Python and everything else on the first run.

| Command | What it does |
|---|---|
| `uv run check --setup` | Sets up the commit hooks in this copy. Once for each copy. In the owner's copy it also lets `git take` install ([decision 0020](../standards/decisions/0020-git-take-installs.md)) |
| `uv run check` | Runs everything. This decides |
| `uv run check --staged` | Runs the quick checks on what is staged, as the hook before a commit does |
| `uv run check --recheck` | Lists the findings that were not tested on the current build of the game |
| `uv run ruff format` | Puts Python in our format |

The check `tests` runs each test file in a process of its own, several at once, and adds their coverage up. So a test file cannot count on what another one left behind. A process gives its memory back when its file is done: keep each file below 1 GB, which the check holds you to on Linux.

Each problem is one line: the place, the rule, and what to do. The exit code is 0 when nothing is wrong, 1 for problems, and 2 when a check could not run.

## Change a check

1. Write the example that must be refused in [tests/breaking/](tests/breaking/).
2. Change the check. Numbers and lists are in [settings.py](src/checks/settings.py), and the settings for Python in the [pyproject.toml](../pyproject.toml) at the root.
3. Name the check in the rule, and the rule in [registry.py](src/checks/registry.py). The check `rules` fails when they differ.

## When a published commit breaks a rule

A commit that is not pushed yet is made again. A published one is never rewritten, so its whole hash goes in [accepted_commits.py](src/checks/accepted_commits.py) with a reason. A secret in it is changed first.

## Add a Python package

Add its folder to `members` in the root [pyproject.toml](../pyproject.toml), so that uv installs it. Code goes in `src/` and tests in `tests/`. Its own `pyproject.toml` holds only its dependencies: all settings of the checks are at the root. Put an empty `py.typed` beside its code, so that other packages can use its types. The checks find the package without further settings.

## Open a language

Rust, TypeScript and interface files are refused until their checks exist. The first package adds the checks that the file with the rules names, puts them in the registry, and moves its file endings to the list of known kinds in [settings.py](src/checks/settings.py). It also changes `locked` to `in place` in those rules.
