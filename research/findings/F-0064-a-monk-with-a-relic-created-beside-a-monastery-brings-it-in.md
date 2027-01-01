# F-0064: A Monk with a Relic that a script creates beside a finished Monastery can take it inside, where it pays

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

A planned test match ([record](../../projects/crucible/proofs/relic-20261231.json), `canticle-crucible-relic-outside`). The script created the object 286 with `xsCreateUnit`, checking for collision, on a tile that shares a side with the first finished Monastery. He stood there at once, went in by a right-click, and the Relic paid gold. Later Monasteries got none. In `canticle-crucible-relic-shore` of the same record, with water on one side of the Monastery and a tree on another, he stood on dry land.

## Limits

Seen beside water and a tree, against a wood and against the player's own palisades: five of five good places.

## Rechecks
