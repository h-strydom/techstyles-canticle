# 0043: One command for the whole repository, in cli/

Status: accepted
Date: 2026-12-30

## Context

The owner wants one command at the root, `uv run canticle`, that installs, removes and clears, with a menu for who does not type words. It calls `projects/ror-missions` and `tools/userfolder`, and later other projects.

Where could it stand?

- In `tools/`: tools never use projects ([LAY-1](../layout.md#lay-1)).
- In `projects/`: projects never use each other ([LAY-2](../layout.md#lay-2)).
- Inside `ror-missions`: clearing is not about one project, and another project could not join.
- Parts that announce themselves through entry points: a plugin system, and the check of imports cannot see it.
- A package at the root: its `src/` would be a new top folder too.

## Decision

- A new top folder, `cli/`, holds the package `canticle`. It may use `tools/` and `projects/`. Nothing imports from it.
- It is a thin layer. It calls the commands that do the work, and copies none of them.
- A part that installs and removes is one entry in `cli/src/canticle/registry.py`.
- `canticle.cmd` at the root replaces the two `.cmd` files.
- One outside library, [questionary](https://github.com/tmbo/questionary), draws the menu. It has arrows, Space and typed Python, and stands on prompt_toolkit, which works in cmd, PowerShell and Windows Terminal. InquirerPy has had no release since 2022. A table needs no library.
- The commands for development stay their own. `canticle dev` only lists them.

## Consequences

- The one place that may join projects is above them, so they stay independent.
- `uv run canticle` installs the whole workspace on its first run, as `uv run check` does. `git take` still installs only `ror-missions`.
- A new campaign needs nothing here. A new project that is installed adds its part.
