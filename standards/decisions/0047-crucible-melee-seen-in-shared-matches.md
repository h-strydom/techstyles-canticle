# 0047: Crucible: many enemies and modifiers are seen at once, and judged by rules written down before

Status: proposed
Date: 2026-12-31

## Context

The Grand Melee offers only what a match has shown. A match for each enemy with each modifier and goal would be hundreds of matches. The bench of [decision 0030](0030-crucible-test-bench-and-proofs.md) reads numbers of passive players, and says nothing about how the computer player plays.

## Decision

- One match holds seven computer players of different civilizations, each against each. Each gets every curse at its last level and every rule for everyone that a Grand Melee can roll. You are their ally, get every Boon, and do nothing.
- A computer player played with a civilization when, by the game's own report: the Castle Age by minute 22, 30 civilians and 10 soldiers at one time, five units or buildings killed or razed by minute 25, and not out at minute 15.
- A modifier's numbers are read before and after the script gives them. All of its numbers are read for one player, and only that reading proves the modifier. For the others a sample of common units shows that they played with it. A whole number may be one off.
- After minute 25, triggers take the King from two computer players. A goal works when exactly they are put out.
- Then two others get a second Town Center. Their first one falls, and they have to stay in. Then every one of theirs falls, by the first one's object number and by all four ids, and they have to be out. Only a player for whom a count of Town Centers went up is judged.
- A match is played on Hard. The report says the difficulty, and another one is refused.
- A later match that refutes a modifier or a goal takes its proof away.
- Two traps have to say no: a modifier that is expected for you and not given, and your own play. Unless both fail, the match proves nothing.
- `crucible.melee.seen` writes the match and the proofs. A test refuses a proof that its record under `proofs/` does not bear out.

## Consequences

- Fourteen enemies take two matches, and all fifty-six take eight.
- A civilization is seen playing with all curses together and with more stores and people than in most battles. It was not seen playing without them.
- A civilization that says no may have been unlucky against six others. It can be played again.
- A match is never won or lost by conquest, so that every minute is read. That a goal ends a battle with your win is not shown by it.
- A record holds every number that was read, also of a match that proves nothing, so a changed rule can judge it again without playing it.
