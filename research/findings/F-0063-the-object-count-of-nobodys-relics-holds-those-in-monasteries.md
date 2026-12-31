# F-0063: The count of nobody's Relic objects holds those that lie and those in Monasteries, not those a Monk carries

- Status: proposed
- Confidence: moderate
- Game: aoe2-de 101.103.57257

## Evidence

A planned test match ([record](../../projects/crucible/proofs/relic-20261231.json), `canticle-crucible-relic-count`). With two Relics lying and two carried by Monks, `xsGetObjectCount(0, 285)` gave 2. After one of the Monks had brought his into the player's Monastery it gave 3, and the player attribute 7 gave 1.

## Limits

One match, on Arabia. Only the player's own Monastery, and only the Monk of object 286.

## Rechecks
