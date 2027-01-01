# 0062: The killer of a King is read from the counts, and a free for all rewards him

Status: superseded by 0075
Date: 2026-12-31

## Context

The owner wants the killer of a King in a free for all to be rewarded. The game does not say who killed a unit. It does count for each player how many units of each other one he killed. This adds to how [0048](0048-crucible-each-fallen-enemy-pays.md) pays a fallen enemy.

## Decision

- In a battle for the King the script looks each tick. When a player's King is gone, the one whose count against him rose since the tick before is the killer. None or several name nobody, as does a player who was already out.
- In a free for all the killer, a computer player too, takes all that the fallen player had in stock, and for each King gets a trickle of every resource and more room for population. Everybody reads who took whose King in the middle of the screen. A King that you killed pays one more draw after the battle.
- The numbers stand in `melee/data/pool.json`. The bonus is offered only once a written result shows it, like a goal.
- No player's population limit passes 500, whatever gives him room.

## Consequences

A King who dies in the same tick as another unit of his, killed by someone else, has no killer. Whether the game raises the count in the very tick in which the King is gone was not seen: `python -m crucible.king_match` is the match that shows it. The bonus needs that result before a battle gets it.
