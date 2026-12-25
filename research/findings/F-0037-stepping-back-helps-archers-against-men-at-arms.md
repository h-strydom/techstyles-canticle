# F-0037: Eight archers that a script steps back between shots lose fewer against five men-at-arms in the open than archers that stand, and at speed 2 they also kill more

- Status: current
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

In [EXP-20261225-07](../experiments/EXP-20261225-07-stepping-back/results.md) men-at-arms killed minus archers lost was 4.36 higher at speed 2, with a 95% range from 3.93 to 4.78 over eight matches. Standing archers won 203 of 320 fights, and those that stepped back 313. At speed 8 the difference was 2.61 (2.15 to 3.07).

| Stepping back minus standing | Speed 2 | Speed 8 |
|---|---|---|
| More men-at-arms killed | 0.52 (0.40 to 0.64) | 0.11 (-0.05 to 0.26) |
| More archers saved | 3.83 (3.49 to 4.18) | 2.50 (2.19 to 2.82) |

[F-0022](F-0022-stepping-back-does-not-help-archers.md) also tested men-at-arms, 8 of them and not 5, with one AI script at speed 8. It saw 0.0 archers saved. Here nearly the whole gain at speed 8 is archers saved, so the two differ in just that. We do not know why: the number of enemies and the script were different, and perhaps the choice of target.

## Limits

Franks on both sides without upgrades, a flat map, and 50 tiles or more to walk back. The men-at-arms chase the closest archer. The script gave its orders inside the game, about every 34 game milliseconds. The two ways also chose their targets differently: standing archers keep one until it is dead, and those that step back choose the closest enemy again at each shot. The gain covers both, and we cannot say how much belongs to the steps alone. An AI that is slower, sees less or has other work will gain less. Fast enemies, enemy archers and other numbers of soldiers were not tested.

## Rechecks

- 101.103.57257: [the computer players also gave orders in these fights](../experiments/EXP-20261225-07-stepping-back/plan.md#deviations)
