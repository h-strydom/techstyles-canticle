# 0056: The player chooses the version that stands, and a wider list counts as growth

Status: superseded by 0059
Date: 2026-12-31

## Context

This supersedes [0055](0055-crucible-complexity-of-higher-versions.md). There a raised version stood by itself in every civilization that had the piece, so it filled a room with no way back. Its extra cost followed only the largest number, not how many it reaches.

## Decision

All of 0055 that is not named here holds.

- A civilization keeps for each place the version that the player chose, of the versions that he has. A piece that comes into a place comes in Normal. Improving buys a version, which stands at once only if the room takes it.
- The extra cost follows both the numbers of a kind of effect and their reach, the units and technologies that it names (`growth.py`). Each doubling of the reach adds half the cost. The plain ratio was tried and gave extras of several hundred, as a list names far more units than one civilization has.
- Finer Pieces takes a quarter off the extra cost, then half, rounded up and never below 5.
- A civilization with more swaps than the upgrades open stays as it is and can be played. Your Civs says so.

## Consequences

The weight of the reach is a guess that no battle has tried. A save from before has no choice in it, so all stands in Normal. A change of the lists in `groups.json` can change costs.
