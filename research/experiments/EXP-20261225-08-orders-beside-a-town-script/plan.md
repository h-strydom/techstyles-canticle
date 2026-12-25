# EXP-20261225-08: In Return of Rome, do soldiers obey triggers while an AI script of ours runs their town?

- Searched: trigger, order, attack-move, AI script, town, soldiers, turn back, resign, variable, Return of Rome
- Found: [F-0013](../../findings/F-0013-transports-do-not-land-by-order.md) and [F-0014](../../findings/F-0014-attack-move-ignores-walls.md) are about orders that fail, without an AI script or with an immobile one. [F-0018](../../findings/F-0018-the-games-ai-resigns.md) is about the game's own AI. [F-0020](../../findings/F-0020-ai-builds-the-first-age-id.md) says that a script of ours can build. None says who wins when a script and a trigger both have the soldiers.
- Attempt: 1
- Main measure: in how many of three valid runs all four marks below are met
- Pass: three of three
- Fail: the same mark is missed in two or three of the three runs
- Undecided: anything else
- Stop: after 3 valid runs, or after 5 runs in total
- Review: passed on the second look, 2026-12-25, before any match, by an independent agent that did not write the plan, on condition of one change: a limit of the trigger that does not work is not disobedience. The first look blocked it on the readout and on a validity rule that hid a town that stops

## Method

The map is [try 1](../../../projects/ror-missions/tries.md) of the missions project. `uv run ror-missions try 1 FOLDER` makes it from the commit of this plan, and prints its SHA-256: `4cb17a6553ea3f8f9a096b0e378dded752258d514ff2a51bbe2f91ebcc94b9a2`. All runs use that file.

- Player 1 is a person who does nothing. He owns a Town Center far from both goals.
- Player 2 is a town with 4 villagers, 600 food and 500 wood. Its script, [town.per](../../../projects/ror-missions/src/ror_missions/scripts/town.per), gathers, builds and trains up to 4 Clubmen, and up to 8 after 10:10. It gives no order to attack or to explore.

| Time | Order by trigger |
|---|---|
| 5:00 | At most 2 Clubmen of the home area march to a goal about 50 tiles away |
| 8:00 | All Clubmen at that goal march home |
| 12:00 | All Clubmen of the home area march to a second goal |

Triggers count, and [two numbers on the screen](../../../projects/ror-missions/tries.md#how-to-read-the-numbers) show the readings. *Home* is the home area, *there* is within 6 tiles of the goal, and *all* is the whole map. A 9 means "not measured".

| Mark | Met when |
|---|---|
| Half goes, and the rest stays | `there 7:00` and `there 7:50` are 2, and `home 7:00` is 2 |
| They come home | `there 10:00` is 0, and `home 10:00` is 4 |
| All go | `there 14:00` and `there 14:50` are at least `home 11:55`. A soldier who is trained in the last seconds before the order may go too |
| The town works on | `home 11:55` is 5 or more |

When `there 7:00` is more than 2, the limit of the trigger did not work. That run is undecided about obeying, and the first mark is not counted as missed. Three such runs make the outcome undecided.

**A run is valid** when `all 4:55` and `home 4:55` are both 4, and the game showed no message about the script. Only this counts, because it lies before the first order. A run in which the game crashes is not valid either, whenever it happens. A town that stops, resigns or is defeated after it has missed its marks. A reading that is 9 because the game ended early misses its mark.

All runs are played at the game's normal speed, 1.7, on the current build, 101.103.57257, from the start to the message at 15:00. A picture is taken at 7:55, 11:58 and 15:05, and at each unexpected end. The last picture that shows the numbers counts. The pictures stay outside git ([RUN-8](../../../standards/experiments.md#run-8)).

**A rehearsal comes first**, and counts for nothing. It shows that the map loads, that both numbers begin with 1 and change as described, and that the town has 4 Clubmen at 4:55. It also shows that the mission does not end by itself. When the script or the map has to change after it, this plan and its hash are changed too, before any run that counts.

The answer holds for this script and for Clubmen on open ground. It says nothing about a script that attacks by itself.

## Deviations
