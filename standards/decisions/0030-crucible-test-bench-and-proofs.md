# 0030: One way to give a piece, how the test bench proves it, and how long a proof holds

Status: accepted
Date: 2026-12-29

## Context

This replaces [decision 0029](0029-crucible-test-bench.md). Only what a test match showed may be offered to a player. A review showed that a proof under 0029 outlived a new version of the game and a changed delivery, and that a reading below nought could prove a piece that was never given.

## Decision

- `crucible/give` turns effects into XS. The battle and the bench both put this text into their scenario, so there is no second way. An effect that it cannot give is refused with the reason.
- `crucible/bench` says from the effect itself what has to be read, apart from how `give` does it.
- A match of the bench holds up to seven players with pieces and one player of the same civilization without. Two versions share a player only when they read nothing in common.
- The script reads before the pieces are given, and then in each of the four ages, which it researches for everybody. What shows only over time is read in matches of its own after a minute.
- What a result showed is kept in the repository as numbers, and proofs are written from them into data files of their own. The files of the pieces are not rewritten.
- A proof holds the digest of the effects, of the script that gave them for one player, and of the numbers that the targets stood for, and the version of the game. It offers nothing once one of these is another.
- The version that counts is the one value in `civs/data/game.json`, raised by hand. It is never read from a player's machine while he plays.
- A reading below nought for attack or armour of the player without the piece proves nothing, until a match has shown what a unit without that class reads as.

## Consequences

- A change of `give` changes what both a battle and a match do, and takes the proofs away from every version whose script it changes.
- Raising the game version takes all proofs away until the matches are played again. The test that asks every proof to hold is then red.
- A player whose game is newer than `game.json` is not handled. That is left to the battle.
- The version of the game of a match is told to `read` by whoever played it. The script has no way to read it that we know.
- Nothing of the XS is checked before the game loads it. One wrong name keeps the whole script from running, and then no file comes, which proves nothing.
