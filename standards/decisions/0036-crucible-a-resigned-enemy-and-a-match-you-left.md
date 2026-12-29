# 0036: A resigned enemy gives a win, and a match you left is your own to judge

Status: superseded by 0037
Date: 2026-12-29

## Context

This supersedes [0035](0035-crucible-battle-pays-for-what-was-done.md), which let only defeats decide. In the game, a match that the player leaves, and a resignation in a duel, end with nobody defeated ([F-0053](../../research/findings/F-0053-resigning-a-duel-and-quitting-defeat-nobody.md)). The computer player resigns when it loses ([F-0018](../../research/findings/F-0018-the-games-ai-resigns.md)), so a duel that was won could give nothing.

## Decision

All of 0035 holds, except that the game's winner now decides one case, and with these additions.

- A match that was seen running, has ended, names you as winner, leaves you undefeated and has at most one undefeated enemy is won. That the game names you after a computer player resigned is inferred, not seen.
- Any other end without a defeat that decides it has no result. The player loads the battle again, or takes it as a loss, paid like every loss.
- After a player is out by a goal he is measured no further, and what is cleared away counts for nobody. The clearing waits until the script has seen him out.
- An enemy counts as fallen for the pay of a loss when he is defeated and you broke at least half of him yourself.

## Consequences

An enemy whom you beat by his King or his Town Center usually does not count as fallen, as the report does not say who beat him. One duel in the game has to show the resigned computer player, and a quit with an ally or with several enemies was never seen.
