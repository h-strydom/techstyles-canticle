# 0041: The player's folder is a tool

Status: accepted
Date: 2026-12-30

## Context

The owner wants to clear scenarios, campaigns, data mods and campaign banks out of the game. It knows no project. It needs what `ror-missions` had for itself: the player's folder, whether the game runs, and the list of campaigns that somebody took out. Projects do not use each other ([LAY-2](../layout.md#lay-2)).

## Decision

- A new package, `tools/userfolder`, with the clearing command. It needs no outside library.
- Those three parts move there from `ror-missions`, with the mark of our local mods, which both read.
- Clearing moves into a dated folder in the player's folder. It deletes nothing.
- The campaign bank is a list inside `profile/Player.nfp`. Only that list is rewritten, and a copy of the file is kept first.

## Consequences

- `ror-missions` depends on `userfolder`.
- `crucible` still finds the player's folder in its own way. A third user of one of the two ways moves it here.
- The tool writes a file that the game owns, so it refuses while the game runs.
