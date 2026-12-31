# 0048: Each fallen enemy pays one draw

Status: accepted
Date: 2026-12-31

## Context

This supersedes how [0035](0035-crucible-battle-pays-for-what-was-done.md) pays a battle, and the points of [0037](0037-crucible-never-lost-by-leaving.md) on a fallen enemy. A loss paid for how far you broke each enemy, which the script measured. The owner chose the pay of their original Crucible instead.

## Decision

- Every enemy who fell pays one draw: Glory, shards of his civilization or an item. A lost battle too.
- A win pays two draws more, and one of them is surely shards or an item. The original had a Crown there, and Crowns now come from finished runs only.
- An enemy counts when he fell while you still stood, whoever brought him down. The report holds the second at which each player was first seen defeated (version 6).
- The script measures no more how much of an enemy you broke.
- Giving up at once still pays nothing, because nobody has fallen.

## Consequences

An ally, or enemies who fight each other, can earn you a draw that you did not fight for, also in a battle that you then give up. Reports of older scenarios hold no seconds, so every fallen enemy counts in them. That the game gives the script what it asks for has to be seen in a match.
