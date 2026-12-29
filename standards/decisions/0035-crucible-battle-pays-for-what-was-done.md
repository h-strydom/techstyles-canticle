# 0035: A Grand Melee battle pays for what was done, and a goal wins it

Status: superseded by 0036
Date: 2026-12-29

## Context

This supersedes [0034](0034-crucible-melee-battle.md), which let a win wait for the game's winner, and measured a broken enemy in a way that paid for what an ally did or for things that only vanished. The game may name as winner who leads by score.

## Decision

- Sides are set in the scenario: the stance of each player towards each other, allied victory, locked teams. A script lets allies see what each other sees.
- Every goal has its own trigger. For Kill the King and Raze it marks an enemy who lost his King or his last Town Center as defeated, and takes everything of his away again and again, as units step out of a building that falls. Only the enemies have a King.
- A side has won as soon as every enemy is defeated and it is not. It has lost as soon as all of it is defeated. The game's winner does not decide a win.
- Modifiers reach their players by the script that gives pieces ([0030](0030-crucible-test-bench-and-proofs.md)). What that script cannot give is not offered, nor a factor on what is nothing until something is added.
- The report holds every player: team, in the game, defeated, and how much of him player 1 destroyed by his own doing, against the most that the enemy ever had. The game counts what a player lost, not to whom. So the script gives player 1 the share of each second's losses that his own count of destroyed value grew by.
- The difficulty is chosen in the game, so the report says it, and the pay follows what was played. A lower pay is explained.
- The computer's part is played by the game's own computer player until ours takes its place.

## Consequences

Where the enemies also fight each other, losses in the same second as your own blows can count partly as yours. All of this needs a look in the game.
