# F-0035: When ten men-at-arms stand at a closed palisade, the order to attack its closest piece, and an attack-move when it falls, gets them inside within a minute

- Status: current
- Confidence: moderate
- Game: aoe2-de 101.103.57257

## Evidence

In [EXP-20261225-06](../experiments/EXP-20261225-06-an-army-at-a-palisade/results.md) this order was given in 38 rooms, 18 at speed 2 and 20 at speed 8. In each of them one order was enough, and a soldier was inside 27 to 58 game seconds after the start of the march.

## Limits

The order has to be given. Our rule waits for 5 seconds in which no soldier moves by a tile, and in 2 of 40 rooms that never came, because the soldiers kept moving at the palisade. All ten stood there without a target for two minutes. So the check for a stuck army needs its own fix and its own test before our AI uses this rule. Nobody defended it. Stone walls, gates and other units were not tested.

## Rechecks
