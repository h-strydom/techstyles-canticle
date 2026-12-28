# 0025: One worth for each Grand Melee, and a save that is one file

Status: superseded by 0026
Date: 2026-12-29

## Context

Rolling a battle is free. A pay that does not follow how hard the battle is would be rolled for. The old Crucible of the owner had three ways to set it: chaos points that buy boons, a pool of points for the maps of a run, and random rewards for each enemy that fell in its Grand Melee. The screen may say only a step and reasons before the battle, and exact amounts after a win.

## Decision

- Each rolled battle has one number, its worth. All rewards follow from it, and from nothing else but the enemies' civilizations and one seeded draw for the item.
- Worth is the difficulty's factor, times the points against you, times 100 / (100 + the points of help). Help makes smaller and never takes away, so no reward goes below nothing.
- A modifier keeps its points in the rolled battle, so that the pay is the one of the estimate.
- A result counts for the battle that was started, not for the one on the screen. Each load into the game draws its own mark, and only the report with that mark counts.
- A loss pays only for enemies that really fell by the player's doing, the first ones less than their share, and under half of a plain won duel while fewer than half fell. Only a win on Moderate or above opens the next step of Potential.
- A modifier is offered up to the highest level that a match showed.
- What the screen gets holds no points.
- One Crucible runs at a time.
- The save is one JSON file with a version. It is written beside the old one and then put in its place. A file that cannot be read is renamed, never written over.
- Every number is in one data file, marked as a guess.

## Consequences

Prices can be settled from played matches without a change of code. A change of the save needs a new version number, and until others have the game, the old progress is then set aside. The battle still has to say how many enemies fell by your doing. A lost duel pays nothing. A Curse without a last level grows only as far as it was seen, so growth without a limit needs matches at high levels. Many weak enemies on Easiest pay a lot, which is left for played matches to settle.
