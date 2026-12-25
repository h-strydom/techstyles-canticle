# EXP-20261225-08: In Return of Rome, do soldiers obey a trigger while an AI script of ours runs their town?

- Searched: trigger, order, attack-move, AI script, town, soldiers, turn back, resign, Return of Rome
- Found: [F-0013](../../findings/F-0013-transports-do-not-land-by-order.md) and [F-0014](../../findings/F-0014-attack-move-ignores-walls.md) are about orders that fail, without an AI script or with an immobile one. [F-0018](../../findings/F-0018-the-games-ai-resigns.md) is about the game's own AI. [F-0020](../../findings/F-0020-ai-builds-the-first-age-id.md) says that a script of ours can build. None says who wins when a script and a trigger both have the soldiers.
- Attempt: 1
- Main measure: in how many of three valid runs both orders are obeyed. An order is obeyed when `arrived` and `stayed` are both equal to `at home`
- Pass: three of three, and in all three `trained 1` equals `at home 1` and the town is not defeated
- Fail: in two or three of the three runs, an order has `arrived` or `stayed` below half of `at home`
- Undecided: anything else
- Stop: after 3 valid runs, or after 5 runs in total
- Review: not yet

## Method

The map is [try 1](../../../projects/ror-missions/tries.md) of the missions project. `uv run ror-missions try 1 FOLDER` makes it from the commit of this plan, and prints its SHA-256: `81a774e352e440bfce2b8448ce1e6aa75a281c5e6112d911db39b4085fc3bb1d`. All runs use that file.

- Player 1 is a person who does nothing. He owns a Town Center far from both goals.
- Player 2 is a town with 4 villagers, 600 food and 500 wood. Its script, [town.per](../../../projects/ror-missions/src/ror_missions/scripts/town.per), gathers, builds and trains up to 4 Clubmen, and up to 8 after 5:10. It gives no order to attack or to explore.
- At 5:00 and 8:00, a trigger gives all Clubmen in the home area an attack-move to a goal about 50 tiles away. The two goals are different.

Triggers count, and the lines on the screen show it:

| Number | What it counts | When |
|---|---|---|
| `trained` | Clubmen on the whole map | 5 seconds before the order |
| `at home` | those in the home area | the same moment |
| `arrived` | those within 6 tiles of the goal | 120 seconds after the order |
| `stayed` | the same | 170 seconds after the order |

For the second order, `trained` also counts the first group, so only `trained 1` is compared with `at home 1`.

A run is valid when both numbers `at home` are 3 or more, the town has a House and a Barracks at 11:40, and the game showed no message about the script. The same speed is used in all runs, on the current build, from the start to the message at 12:00. Then a picture of the lines is taken. It stays outside git ([RUN-8](../../../standards/experiments.md#run-8)).

Before the first run that counts, the map may be played to see whether the town works at all. That run counts for nothing. When the script or the map has to change after it, this plan is changed too, before any run that counts.

The answer holds for this script and for Clubmen on open ground. It says nothing about a script that attacks by itself.

## Deviations
