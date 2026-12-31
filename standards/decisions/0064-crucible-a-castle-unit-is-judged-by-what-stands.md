# 0064: A castle match judges by what stands, and two units are held back

Status: accepted
Date: 2026-12-31

## Context

This adds to [0063](0063-crucible-a-borrowed-castle-unit-has-a-button-of-its-own.md) and corrects two things it says. In the game, a script's order to train or to research says yes to every player, also to one who has nothing. The Huskarl still did not come on button 9. The data of the game holds, for the Huskarl and the Tarkan, a research without requirements that writes "nowhere" into the place where the unit is trained, for every civilization but their own. So the second place that 0063 names was not the reason.

## Decision

- A castle match judges by the number of units that stand, by whether a unit is available and by the state of a research. The answers of the orders count for nothing.
- The Huskarl and the Tarkan are not given to another civilization until a match shows a way. `crucible.bench castle --held` tries two.

## Consequences

Seen with this judge: the Longbowman, both Rathas and the Konnik come to another civilization and become Elite. A unit without an Elite form is still proven by being available alone, which is not enough.
