# F-0037: Eight archers that a script steps back between shots kill more and lose fewer against five men-at-arms in the open than archers that stand

- Status: proposed
- Confidence: moderate
- Game: aoe2-de 101.103.57257

## Evidence

In [EXP-20261225-07](../experiments/EXP-20261225-07-stepping-back/results.md) men-at-arms killed minus archers lost was 4.36 higher at speed 2, with a 95% range from 3.93 to 4.78 over eight matches. Standing archers won 203 of 320 fights, and those that stepped back 313. At speed 8 the difference was 2.61 (2.15 to 3.07).

[F-0022](F-0022-stepping-back-does-not-help-archers.md) saw no gain with one AI script at speed 8. That test had other enemies and could only have seen a large gain, so the two do not have to disagree.

## Limits

Franks on both sides without upgrades, a flat map, and 50 tiles or more to walk back. The men-at-arms chase the closest archer. The script gave its orders inside the game, about every 34 game milliseconds. An AI that is slower, sees less or has other work will gain less. Fast enemies, enemy archers and other numbers of soldiers were not tested.

## Rechecks
