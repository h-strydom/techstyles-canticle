# F-0060: A trigger that puts a bare Relic into a Monastery with "create garrisoned object" closes the game

- Status: proposed
- Confidence: very-low
- Game: aoe2-de 101.103.57257

## Evidence

Two test matches on 2026-12-31, played by a person and reported by him. Both were written by [`crucible.achievement_match`](../../projects/crucible/src/crucible/achievement_match.py) as it stood at commit 38b4dc1a. In each the player had one trigger: when his first Monastery stood finished, the effect "create garrisoned object" (effect 49) created one object inside it, at most one building. The two differ in that object alone.

With the bare Relic (object 285) the Monastery was finished at 1:43, the clock of the match stopped, and a few seconds later the game closed with its crash window.

With the Monk who carries a Relic (object 286) the game went on to 5:32. When the Monastery was finished at 1:24 the Monk was inside it and it gave no gold. Let out and sent in again by a right-click, he left the Relic there, the flag flew and it paid 30.5 gold in 67 seconds.

## Limits

Each seen once. Not tried: the bare Relic in another building, or by another effect. The same effect put Villagers into a Town Center in `crucible.king_match`; nothing is claimed here about that.

## Rechecks
