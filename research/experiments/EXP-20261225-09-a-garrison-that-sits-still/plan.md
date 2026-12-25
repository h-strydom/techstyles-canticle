# EXP-20261225-09: In Return of Rome, does a garrison without villagers stay at its posts, fight back and count as a player?

- Searched: garrison, sit still, idle, explore, defeated, victory, last enemy, Priest, variable, Return of Rome
- Found: [F-0016](../../findings/F-0016-houses-and-walls-do-not-keep-a-player.md) says what does not keep a player alive, and not what does. [F-0002](../../findings/F-0002-header-byte-ends-a-ror-mission.md) says that a mission can go on after the last enemy, from one converter, and does not fit well with the first. [F-0017](../../findings/F-0017-empty-player-gets-a-town.md) is about a player without any object.
- Attempt: 1
- Main measure: in how many of three valid runs each of the three lines `garrison, no AI`, `garrison, empty script` and `garrison, guard script` says good
- Pass: at least one of the three lines says good in three of three. The results recommend the first of them in the order guard script, empty script, no AI
- Fail: each of the three lines says FAILED in two or three of the three runs
- Undecided: anything else
- Stop: after 3 valid runs, or after 5 runs in total
- Review: a first look at this form on 2026-12-25 passed it, when one test can no longer show two results. That is repaired, and the line that shows that a defeat can be seen was added. A second look on the same day passed it

## Method

The maps are those of the [suite](../../../projects/ror-missions/tries.md) of the missions project. `uv run ror-missions suite FOLDER` makes them from the commit of this plan, and prints their SHA-256. This plan uses map 1 (`dad716fe660447e75abbaec4390aa6ad0676df82337fda11b03082910cba9a2c`) and map 4 (`0afca9339a76941135b50660303998d75cff20ce6f5c0d9730748e83fa7d90a2`).

Three garrisons that differ only in who plays them: nobody (AI "None"), [a script with one rule that does nothing](../../../projects/ror-missions/src/ror_missions/scripts/empty.per), and [our guard script](../../../projects/ror-missions/src/ror_missions/scripts/still.per), which switches off exploring, attacking and wandering. The owner expects that a garrison only works when the AI is off.

Each has two posts with 2 Clubmen each, about 13 tiles apart, a Barracks and a Sentry Tower, and no villager. At 5:00 a trigger sends one Clubman of the person to post 1. At 8:20 a trigger sends the soldiers of post 2 to another place.

| Mark, in the words of the line | Met when |
|---|---|
| post 1 stays, post 2 stays | exactly 2 are within 3 tiles of each post at 2:00 and at 4:55 |
| the attacker dies | before 7:00. One Clubman loses against two that fight |
| post 2 does not run to help | exactly 2 are there at 7:00 |
| post 1 is back at its place | at least 1 is there between 7:20 and 8:00 |
| post 2 goes where a trigger sends it | 2 are within 3 tiles of the goal before 9:30 |
| the player is defeated | never before 10:00 |

Map 4 adds one Priest alone with our guard script (line `one Priest`): he must not be defeated within 10 minutes. It is written down beside the main measure, and decides nothing here. **The control for "never defeated"** is the line `one who resigns` on the same map: it must not say "not measured, he is out". Otherwise a trigger does not see a defeat, and the run is void.

The results name the words of every line that failed, because each has its own way out in [tries.md](../../../projects/ror-missions/tries.md).

**A run is valid** when the two lines that must fail, `wall, no order` and `soldier who stands`, say FAILED on map 1 of the same evening, and the game showed no message about a script. A line that says "not measured" makes the run void for that test only, and so do two results of one test on the same picture. A run in which the game crashes is not valid. A line that still says "not measured yet" because the map ended by itself counts as failed, and the results say what ended it.

All runs are played at the game's normal speed, 1.7, on the current build, 101.103.57257, from the start to the message "All tests are over". Pictures of all lines are taken then, and at each unexpected end. The pictures stay outside git ([RUN-8](../../../standards/experiments.md#run-8)).

**A rehearsal comes first**, and counts for nothing. It shows that the maps load, that the lines change, that all of them can be read in the objectives window, and that the two tests that must fail do. When a script or a map has to change after it, this plan and its hash are changed too, before any run that counts.

A test that fails is built alone once more (`--test NAME`). When it is good there, a neighbour spoils it. Then the suite is repaired, and the runs start again under a new plan.

The answer holds for Clubmen and for a garrison with a Barracks. It does not say which of its objects keeps it in the game, and not whether a mission goes on after its last enemy.

## Deviations
