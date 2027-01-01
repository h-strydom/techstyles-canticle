# 0080: The player chooses Potential and Chaos

Status: accepted
Date: 2027-01-01

## Context

Potential went up by itself with a win and could not be turned down, and nothing set how uncertain a battle is. The owner asked for the rules of the old Crucible: a win opens more, every five Potential open one Chaos, which of both to play is the player's choice, and the ally gets stronger too.

## Decision

- A win at the highest open Potential opens 1 on Moderate, 2 on Hard, 3 on Hardest and 4 on Extreme, as the old Crucible had it.
- Every 5 open Potential open one step of Chaos. Both are chosen beside the table, where the card of your civilization was. That one is now chosen on its own place at the table.
- Potential is what each computer player can spend. The ally gets half as much again as one enemy, from the same list. What it gets does not lower the pay.
- Chaos lets one more Global and one more Boon come with each step, and moves the points of each computer player by up to 15 in a hundred a step, at most 75, as often up as down. It pays nothing by itself.
- Another choice keeps the seed: the same map, players and goal.
- One step of Potential is worth half the points it was, as a win on Hard opens two.
- While the rules still change often, a new version asks once whether to recalculate a save: what was bought is given back, and what was earned is paid by the rules of today.

## Consequences

The numbers are in `melee/data/prices.json` and are guesses until they were played. A battle rolled before this keeps what it had until it is rolled again. Recalculating can be taken out again without touching a save.
