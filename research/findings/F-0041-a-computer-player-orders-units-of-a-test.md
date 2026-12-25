# F-0041: A computer player gives attack orders of its own to units that a script made, when they fight, though its AI file holds one empty rule

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

Found by a reviewer on 2026-12-25, and counted again from the recordings. An action of kind 10 names units and a target. [A public reader of recordings](https://github.com/happyleavesaoc/aoc-mgz/blob/master/mgz/fast/enums.py) calls that kind `AI_ORDER`. Our AI has one rule, which only switches itself off.

| Matches | Actions of kind 10 in a recording |
|---|---|
| [EXP-20261225-05](../experiments/EXP-20261225-05-orders-from-outside-the-game/results.md), six, nobody fights | 0 in each |
| [EXP-20261225-06](../experiments/EXP-20261225-06-an-army-at-a-palisade/results.md), four | 0, 113, 63, 0 |
| [EXP-20261225-07](../experiments/EXP-20261225-07-stepping-back/results.md), sixteen | 770 to 899 |

**They are not orders of our script.** In each of the 1,280 fights of EXP-20261225-07, exactly one of them sends all five men-at-arms at one archer, close to the moment of the first damage. The script gives each man an order of his own. And orders of a script are not recorded in the three matches where we can tell: 300 to move in one of EXP-20261225-05, and 10 squads sent to attack a piece of the palisade in each of two of EXP-20261225-06 ([F-0040](F-0040-move-orders-of-a-script-are-not-recorded.md)).

**In a fight** of EXP-20261225-07, orders for one unit, as the average over 320 fights at speed 2 and as many at speed 8:

| | Archers stand | Archers step back |
|---|---|---|
| For each man-at-arms | 1.64 and 1.66 | 1.23 and 1.29 |
| For each archer | 1.00 and 1.09 | 0.82 and 0.83 |

An order that names several units counts once for each of them, and the one for all five men is included. A unit belongs to the fight in which it was made, by its number.

**Some orders lead into another fight:** 850 times a man-at-arms and 8 times an archer was sent at an enemy in another lane. That touched units of 520 of the 1,280 fights. The lanes are 17 tiles wide, and the [public reference of the settings of an AI](https://airef.github.io/strategic-numbers/sn-index.html) says that units within 25 tiles answer an attack. How far such a man walked before the script gave him his next order was not looked at.

**In EXP-20261225-06** they all lie in three rooms, and in each of them the first came 12 to 24 seconds after a soldier was inside. So they did not touch what was counted there.

## Limits

The name `AI_ORDER` in the public reader is the only direct sign of where these actions come from. The rest is that our scripts do not explain them.

Not planned, one AI file, difficulty Extreme, Franks, a flat map. How much these orders change a fight is not known. Nor is how to stop them.

## Rechecks
