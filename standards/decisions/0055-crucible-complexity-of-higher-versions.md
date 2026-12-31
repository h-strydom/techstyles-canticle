# 0055: A civilization has a room for its changes, and a higher version takes what it adds

Status: superseded by 0056
Date: 2026-12-31

## Context

This supersedes [0054](0054-crucible-complexity.md), in which Improved took a flat 10 more and Perfect 20. That was far too little for versions that give a number several times over.

Your Civs limited changes by their number, so a small bonus and the strongest one counted the same. The owner decided on complexity: each piece of another civilization takes some of a room that depends on how thin the tree is. His older Crucible had such rules with costs from 1 to 4. He asked for numbers ten times as large, to tune them finer.

## Decision

- `crucible/complexity` holds the rules. Costs and rooms are whole numbers in data files, written from a rule that stands in `work_out.py`, with corrections by hand in a list of their own that gives a reason for each. A test refuses a piece without a cost, and data that the rule does not give.
- A bonus or technology costs a third of its price in shards in the older Crucible. That price was taken over once into `shards.json`, by the key that each piece has today. A unique unit has no such price and takes 30.
- A room is 40 to 70, by how many common units and technologies the civilization goes without, read from the technology tree. Grand Design adds 20 a level.
- Own pieces cost nothing and taking one out pays nothing back. A piece added beside the own ones costs as one swapped in, and a bonus that counts twice takes its price again. A higher version takes more, also of an own piece: the cost of the piece once for each time its number grows beyond that of Normal, at least 10 for Improved and 20 for Perfect. A wider list of targets and a thing that becomes free or unlimited are no number, so the big ones are set by hand, each with a reason.
- A borrowed piece now comes at the version that the player raised it to. Before, Finer Pieces opened that. Now it lowers what the higher version takes.
- What the levels of the upgrades open stands only in `allowed.py`. All levels are 0.
- A change that goes further over the room is refused with the numbers. A kept civilization that is over, after a change of costs, stays as it is, can be played, and says so. The own piece can always go back.

## Consequences

The costs are guesses that no battle has tried. A new piece needs a cost, so `python -m crucible.complexity costs` is part of adding one. A new version of the game can change the rooms, which are written anew from its tree. Raising a piece makes every civilization that borrows it dearer. Added pieces, a second count and a swap of the team bonus exist as rules only: the save cannot hold the first two and the game cannot be given them yet. The picks of a Crucible run are not held against the room.
