# 0037: A battle is never lost by leaving it

Status: accepted
Date: 2026-12-29

## Context

This supersedes [0036](0036-crucible-a-resigned-enemy-and-a-match-you-left.md), which took a defeat as a loss by itself. In the game, a quit among players who fight on reads as defeated, and a player who left an ally behind is out without being defeated ([F-0053](../../research/findings/F-0053-resigning-a-duel-and-quitting-defeat-nobody.md)). The owner's rule is that closing or restarting the game never loses a battle.

## Decision

All of [0035](0035-crucible-battle-pays-for-what-was-done.md) holds except how a battle is lost and that the game's winner decides one case.

- A win is a win in every case: every enemy defeated and your side not. A match that was seen running, has ended, names you, leaves you undefeated and has one undefeated enemy is won too.
- The report also holds what you still had, read only while you are in the game.
- A battle is lost by itself only when you are defeated, had nothing left and no ally fights on. With an ally who fights on it stays open.
- In every other end that concerns you, the player loads the battle again or takes it as a loss, paid like every loss.
- After a player is out by a goal he is measured no further, and what is cleared away counts for nobody.
- An enemy counts as fallen for the pay of a loss when he is defeated and you broke at least half of him yourself.
- A report without what you had (version 4) is still read, and never counts as a loss by itself.

## Consequences

A real defeat that leaves anything standing asks the player too, who can then load it again. It takes a match in the game to show what the script reads of your own things.
