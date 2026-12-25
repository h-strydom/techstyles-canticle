# EXP-20261225-08: In Return of Rome, do soldiers obey triggers while an AI script of ours runs their town?

- Searched: trigger, order, attack-move, AI script, town, soldiers, turn back, resign, variable, Return of Rome
- Found: [F-0013](../../findings/F-0013-transports-do-not-land-by-order.md) and [F-0014](../../findings/F-0014-attack-move-ignores-walls.md) are about orders that fail, without an AI script or with an immobile one. [F-0018](../../findings/F-0018-the-games-ai-resigns.md) is about the game's own AI. [F-0020](../../findings/F-0020-ai-builds-the-first-age-id.md) says that a script of ours can build. None says who wins when a script and a trigger both have the soldiers.
- Attempt: 1
- Main measure: in how many of three valid runs the line `orders beside a town` says good
- Pass: three of three
- Fail: it says FAILED with the same words in two or three of the three runs
- Undecided: anything else
- Stop: after 3 valid runs, or after 5 runs in total
- Review: a first look at this form on 2026-12-25 asked that somebody is seen at home, that "all" is not said of 5, and that a wrong number of soldiers makes a run void. All of it is changed. A second look on the same day passed it

## Method

The maps are those of the [suite](../../../projects/ror-missions/tries.md) of the missions project. `uv run ror-missions suite FOLDER` makes them from the commit of this plan, and prints their SHA-256. This plan uses map 1 (`dad716fe660447e75abbaec4390aa6ad0676df82337fda11b03082910cba9a2c`).

- The cell has 50 by 48 tiles. The town has 4 villagers, 600 food and 500 wood. Its script, [town.per](../../../projects/ror-missions/src/ror_missions/scripts/town.per), gathers, builds and trains up to 4 Clubmen, and up to 8 after 10:10. It gives no order to attack or to explore.
- *Home* is the corner of 25 by 25 tiles with the town. The two goals are about 30 tiles away. *There* is within 6 tiles of a goal.

| Time | Order by trigger |
|---|---|
| 5:00 | At most 2 Clubmen of the home area march to the first goal |
| 8:00 | All Clubmen at that goal march home |
| 12:00 | All Clubmen of the home area march to the second goal |

| Mark, in the words of the line | Met when |
|---|---|
| 4 soldiers at 4:55 (otherwise not measured) | at least 4 Clubmen are at home between 4:50 and 4:55 |
| more than 2 went (then not measured) | 3 or more are at the first goal at 7:00 |
| half go and stay there | 2 are there at 7:00 |
| the others stay at home | at least 2 are at home at 7:00 |
| they leave the goal | nobody is at the first goal at 10:00 |
| they come home | 4 are at home at 10:00. The town replaces the dead, but it trains no fifth before 10:10 |
| the town trains 5 or more | at least 5 are at home before 11:55 |
| 5 go, they stay there | at least 5 are at the second goal at 14:00 and at 14:50. Those who are trained after 12:00 may stay at home |

When more than 2 go at 5:00, the limit of the trigger did not work. That says nothing about obeying, so the line then says "not measured, more than 2 went".

**A run is valid** when the two lines that must fail, `wall, no order` and `soldier who stands`, say FAILED on map 1 of the same evening, and the game showed no message about a script. A line that says "not measured" makes the run void for that test only, and so do two results of one test on the same picture. A run in which the game crashes is not valid. A line that still says "not measured yet" because the map ended by itself counts as failed, and the results say what ended it.

All runs are played at the game's normal speed, 1.7, on the current build, 101.103.57257, from the start to the message "All tests are over". Pictures of all lines are taken then, and at each unexpected end. The pictures stay outside git ([RUN-8](../../../standards/experiments.md#run-8)).

**A rehearsal comes first**, and counts for nothing. It shows that the maps load, that the lines change, that all of them can be read in the objectives window, and that the two tests that must fail do. When a script or a map has to change after it, this plan and its hash are changed too, before any run that counts.

A test that fails is built alone once more (`--test NAME`). When it is good there, a neighbour spoils it. Then the suite is repaired, and the runs start again under a new plan.

The answer holds for this script and for Clubmen on open ground. It says nothing about a script that attacks by itself.

## Deviations
