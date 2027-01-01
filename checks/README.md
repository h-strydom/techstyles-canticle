# checks

The command `uv run check` and the commit hooks. It guards the rules in [standards/](../standards/README.md).

- **Belongs here:** a check, the settings that several checks share, and an example that breaks each rule.
- **Does not belong here:** anything that a project or a tool uses.
- **May use:** nothing else from this repository ([LAY-1](../standards/layout.md#lay-1)).

Why it is built this way: [decision 0005](../standards/decisions/0005-checks-are-apart-and-run-with-uv.md) and [decision 0006](../standards/decisions/0006-programs-behind-the-checks.md).

## Use

You need git and [uv](https://docs.astral.sh/uv/). Restart VS Code after you install uv. uv installs Python and Node.js on the first run. When there is TypeScript, or a change touches a package file, the command installs the packages that `package-lock.json` names into `node_modules/`, with `npm ci --ignore-scripts`, so that no package runs a script of its own. Python needs the network once, and so do these packages. The repository holds TypeScript, so every copy needs them, also for a change of Python alone: the checks read all TypeScript, whatever changed. Do not install Node.js yourself.

| Command | What it does |
|---|---|
| `uv run check --setup` | Sets up the commit hooks in this copy. Once for each copy. In the owner's copy it also lets `git take` install ([decision 0020](../standards/decisions/0020-git-take-installs.md)) |
| `uv run check` | Runs everything. This decides |
| `uv run check --staged` | Runs the quick checks on what is staged, as the hook before a commit does |
| `uv run check --recheck` | Lists the findings that were not tested on the current build of the game |
| `uv run ruff format` | Puts Python in our format |
| `uv run check --format` | Puts TypeScript and CSS in our format |
| `uv run catalogue` | Shows every shared part in the browser ([UI-2](../standards/react.md#ui-2)) |
| `uv run pages` | Builds the screens of each program that has them |

The checks on TypeScript do nothing while there is no such file. The quick run has the format, the tokens, the imports and the rules of the linter that need no types.

The check `tests` runs each Python test file in a process of its own, several at once, and adds their coverage up. It leaves out a file that passed before and would read the same again: its modules, the data that it opens, the folders that it lists, and the versions of Python and the packages ([passed.py](src/checks/passed.py), [decision 0079](../standards/decisions/0079-a-test-that-reads-the-same-is-not-run-again.md)). A test that starts another program may read anything, so it is run again after every change and every commit. A library that opens a path in C is not seen: give it the bytes, as our code does for the letters of Pillow and the sounds of miniaudio. The passes are in the folder `canticle-passed` of git, which all worktrees share. Remove it to run everything. So a test file cannot count on what another one left behind. A process gives its memory back when its file is done: keep each file below 1 GB, which the check holds you to on Linux.

Each problem is one line: the place, the rule, and what to do. The exit code is 0 when nothing is wrong, 1 for problems, and 2 when a check could not run.

## Change a check

1. Write the example that must be refused in [tests/breaking/](tests/breaking/).
2. Change the check. Numbers and lists are in [settings.py](src/checks/settings.py), the settings for Python in the [pyproject.toml](../pyproject.toml) at the root, and those for TypeScript in the files that [react.md](../standards/react.md) names.
3. Name the check in the rule, and the rule in [registry.py](src/checks/registry.py). The check `rules` fails when they differ.

## When a published commit breaks a rule

A commit that is not pushed yet is made again. A published one is never rewritten, so its whole hash goes in [accepted_commits.py](src/checks/accepted_commits.py) with a reason. A secret in it is changed first.

## Add a Python package

Add its folder to `members` in the root [pyproject.toml](../pyproject.toml), so that uv installs it. Code goes in `src/` and tests in `tests/`. Its own `pyproject.toml` holds only its dependencies: all settings of the checks are at the root. Put an empty `py.typed` beside its code, so that other packages can use its types. The checks find the package without further settings.

## Add a TypeScript package

A package is a folder with a `package.json`, with its code in `src/` and its tests in `tests/`, named `*.test.ts` or `*.test.tsx`. Add its folder to `workspaces` in the root [package.json](../package.json). Its own `package.json` holds its name, `"private": true`, `exports` and its dependencies, each with one exact version. Then update the lock file, without a system Node:

```
uv run python -m checks.npm install
```

React stands at the root for the examples of the checks. The first package that uses it declares it itself and takes it out of the root.

The linter finds the shared parts in `tools/interface/` and the door of an app in `src/door.ts`. An app is a folder in `projects/`.

## Open a language

Rust and JavaScript are refused until their checks exist. The first package adds the checks that the file with the rules names, puts them in the registry, and moves its file endings to the list of known kinds in [settings.py](src/checks/settings.py). It also changes `locked` to `in place` in those rules. TypeScript was opened this way ([decision 0023](../standards/decisions/0023-typescript-with-react.md)).
