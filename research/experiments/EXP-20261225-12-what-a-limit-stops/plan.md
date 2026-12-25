# EXP-20261225-12: In Return of Rome, what does switching off a building or an age stop?

- Searched: disabled, forbidden, technology, Archery Range, age, first id, upgrade, standing building
- Found: [F-0009](../../findings/F-0009-disabled-units-stay-hidden.md) is about units. [F-0020](../../findings/F-0020-ai-builds-the-first-age-id.md) says that a script builds by the first id. [F-0031](../../findings/F-0031-limits-by-single-units-leave-ways-in.md) says what the data suggests, and nobody tried it
- Attempt: 1
- Main measure: in how many of three valid runs each of the five lines in the table says good
- Pass: a claim is true when its line says good in three of three
- Fail: a claim is false when its line says FAILED in three of three
- Undecided: any other claim. Each claim is decided by itself
- Stop: after 3 valid runs, or after 5 runs in total
- Review: not yet

## Method

The maps are those of the [suite](../../../projects/ror-missions/tries.md) of the missions project. `uv run ror-missions suite FOLDER` makes them from the commit of this plan, and prints their SHA-256. This plan uses map 1 (`57e908eb6ddd782d3692503fe66d552b6ccf0db1d2595aef3f499565fbcde516`) and map 3 (`ef3a973bf5d362d7956ceac2a024519e9aab4c0e00af16d5369177721f15c652`) and map 4 (`805729a0c6e06befe2c29a2ca77c0ad614c622ad0503de1222492383361d2b4b`).

Five players have the same rich village with all that the ages need, 20,000 of each resource and the same script, [limited.per](../../../projects/ror-missions/src/ror_missions/scripts/limited.per). It wants an Archery Range, 6 Bowmen, and an age at 1:00, 6:00 and 11:00. They differ only in what the scenario switches off.

| Line | What is off | Claim |
|---|---|---|
| no limit | nothing | He builds an Archery Range before 6:40, trains a Bowman before 8:20 and reaches all ages |
| range off | the Archery Range in all its forms (87, 10, 14) | He never has one, and never a Bowman |
| range off, one stands | the same, and one stands from the start | It trains 6 Bowmen, and no second one comes |
| only first form off | 87 | A later form comes |
| Iron Age off | the Iron Age | He never reaches it |

**The first line is the control.** When it is not good, the script does not do what we think, and the run is void for all five. A player who does not reach an age in time makes his line "not measured".

**A run is valid** when the line of `wall, no order (must FAIL)` says FAILED on map 1 of the same evening, and the game showed no message about a script. A line that says "not measured" makes the run void for that test only. A run in which the game crashes is not valid. A line that still says "not measured yet" because the map ended by itself counts as failed, and the results say what ended it.

All runs are played at the game's normal speed, 1.7, on the current build, 101.103.57257, from the start to the message "All tests are over". A picture is taken then, and at each unexpected end. The pictures stay outside git ([RUN-8](../../../standards/experiments.md#run-8)).

**A rehearsal comes first**, and counts for nothing. It shows that the maps load, that the lines change, that all of them fit on the screen, and that the test that must fail does. When a script or a map has to change after it, this plan and its hash are changed too, before any run that counts.

A test that fails is built alone once more (`--test NAME`). When it is good there, a neighbour spoils it. Then the suite is repaired, and the runs start again under a new plan.

The answer holds for a computer player with a script. A person sees buttons, and may find a way that a script does not try. It is one building and one age, and the others are taken to be the same because the data treats them alike.

## Deviations
