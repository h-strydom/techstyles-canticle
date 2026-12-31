# F-0062: A gold rate of Relics that the script multiplies by 1.05 pays that much more

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

A test match written by [`crucible.achievement_match`](../../projects/crucible/src/crucible/achievement_match.py) (`canticle-crucible-gifts`), played on 2026-12-31 and reported by the player. The script multiplied the player attribute 191 by 1.05. With one Relic in his Monastery he got 31.5 gold in a minute, where the game pays 30.

## Limits

One match, one Relic, one civilisation (Britons).

## Rechecks
