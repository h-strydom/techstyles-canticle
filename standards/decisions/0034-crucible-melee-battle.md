# 0034: How a Grand Melee battle is written and measured

Status: superseded by 0035
Date: 2026-12-29

## Context

The game has to play what the card shows: up to eight players with their sides, three goals and modifiers, and it has to say how far each enemy was broken ([0026](0026-crucible-melee-worth-loss-and-save.md)). Little of this can be tried without the game.

## Decision

- Sides are set in the scenario: the stance of each player towards each other, allied victory, locked teams. A script lets allies see what each other sees.
- Every goal ends through the game's own conquest. For Kill the King and Raze, a trigger takes everything from an enemy who lost his King or his last Town Center. Only the enemies have a King.
- Modifiers reach their players by the script that gives pieces ([0030](0030-crucible-test-bench-and-proofs.md)). What that script cannot give is not offered.
- The report holds every player: team, in the game, defeated, and how much of him player 1 destroyed. The game counts what a player lost, not to whom. So the script gives player 1 the share of each second's losses that his own count of destroyed value grew by.
- A side is lost as soon as all of it is defeated. A win waits for the end of the match and the game's winner.
- The difficulty is chosen in the game, so the report says it, and the pay follows what was played.
- The computer's part is played by the game's own computer player until ours takes its place.

## Consequences

There is one way to win for every goal. Where the enemies also fight each other, losses in the same second as your own blows can count partly as yours. All of this needs a look in the game.
