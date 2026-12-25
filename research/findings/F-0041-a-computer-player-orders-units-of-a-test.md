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

**They are not orders of our script.** In each of the 1,280 fights of EXP-20261225-07, exactly one of them sends all five men-at-arms at one archer, close to the moment of the first damage. The script gives each man an order of his own. And the 300 orders of the script in a match of EXP-20261225-05 are not recorded at all ([F-0040](F-0040-move-orders-of-a-script-are-not-recorded.md)).

**In a fight** of EXP-20261225-07 each archer got about one of them, standing or stepping back, and each man-at-arms 1.2 to 1.5.

**In EXP-20261225-06** they all lie in three rooms, and in each of them the first came 12 to 24 seconds after a soldier was inside. So they did not touch what was counted there.

## Limits

Not planned, one AI file, difficulty Extreme, Franks, a flat map. How much these orders change a fight is not known. Nor is how to stop them.

## Rechecks
