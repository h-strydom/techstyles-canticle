# 0020: git take installs what it brings

Status: accepted
Date: 2026-12-27

## Context

The owner took an update with `git take`, and then installed it with a double-click. He asked for one step. The alias is a setting of his copy, so a commit cannot change it.

## Decision

- The alias ends with `sh after-take.sh`, a tracked script at the root. What happens after an update changes in the script, and the alias stays.
- `uv run check --setup` sets the alias, only in a copy with the remote `agents`. An alias that the owner changed is left alone.
- The script never fails: the update is done by then. It says what was not installed.
- It runs after every take, so it has to be quick. A mod records a sum of all that it was built from, and is built again only when that sum or one of its files differs.

## Consequences

- Code that an agent wrote now runs on the owner's PC when he takes it, without a further step.
- A change of any code, data, borrowed file, used file of the game or library version builds the campaigns again, also when the mod would be the same.
- A new project that wants to install something adds it to the script.
