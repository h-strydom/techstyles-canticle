# 0029: One way to give a piece, and how the test bench proves it

Status: superseded by 0030
Date: 2026-12-29

## Context

Only what a test match showed may be offered to a player. There are over a thousand versions of pieces, and a match costs minutes. Nothing gave a piece to a player yet.

## Decision

- `crucible/give` turns effects into XS. The battle and the bench both put this text into their scenario, so there is no second way. An effect that it cannot give is refused with the reason.
- `crucible/bench` says from the effect itself what has to be read, apart from how `give` does it.
- A match of the bench holds up to seven players with pieces and one player of the same civilization without. A change by script is for one player, so players do not disturb each other. Two versions share a player only when they read nothing in common.
- The script reads before the pieces are given, and then in each of the four ages, which it researches for everybody. So an effect that starts in an age is also seen not to hold before it.
- What shows only over time is read in matches of its own after a minute.
- What a result showed is kept in the repository as numbers, and proofs are written from them into data files of their own. The files of the pieces are not rewritten.

## Consequences

- A change of `give` changes what both a battle and a match do. A proof names the effects, not the script, so a change of `give` calls for new matches, and nothing enforces that yet.
- The version of the game is told to `read` by whoever played the match. The script has no way to read it that we know.
- Nothing of the XS is checked before the game loads it. One wrong name keeps the whole script from running, and then no file comes, which proves nothing.
