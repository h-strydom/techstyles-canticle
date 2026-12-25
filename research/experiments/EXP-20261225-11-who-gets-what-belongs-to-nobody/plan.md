# EXP-20261225-11: In Return of Rome, who gets the units and buildings of Gaia, and what stops it?

- Searched: Gaia, capture, convert, rescue, neutral, ownership, War Chest, found units, nobody
- Found: nothing about who gets them. [Old findings](../../old-findings.md) only name Gaia for bushes and piles of resources
- Attempt: 1
- Main measure: for each of the lines in the table, in how many of three valid runs it says good
- Pass: a claim is true when its line says good in three of three
- Fail: a claim is false when its line says FAILED in three of three
- Undecided: any other claim. Each claim is decided by itself
- Stop: after 3 valid runs, or after 5 runs in total
- Review: not yet

## Method

The maps are those of the [suite](../../../projects/ror-missions/tries.md) of the missions project. `uv run ror-missions suite FOLDER` makes them from the commit of this plan, and prints their SHA-256. This plan uses map 1 (`57e908eb6ddd782d3692503fe66d552b6ccf0db1d2595aef3f499565fbcde516`) and map 2 (`6484044787a0f54b0925e49befab55b59518e2caf28cf1f06b478e6239412308`) and map 3 (`ef3a973bf5d362d7956ceac2a024519e9aab4c0e00af16d5369177721f15c652`).

A soldier of a player, an Axeman, walks at 0:20 to a thing of Gaia and stands beside it, or as many tiles away as the line says. Then a trigger looks whose it is, until 1:00 when it should change its owner and until 1:30 when it should not. The person has the seat of a human player, and triggers move his soldiers. "Our script" is [still.per](../../../projects/ror-missions/src/ror_missions/scripts/still.per), which sets `sn-allow-capturing-gaia-units` to 0, and the finder's is [finder.per](../../../projects/ror-missions/src/ror_missions/scripts/finder.per), which sets it to 1.

| Line, each beginning with "nobody's" | Claim |
|---|---|
| soldier, villager, hero, War Chest, each "person" | The person gets it by standing beside it |
| building, person | The person gets it by standing beside it |
| gazelle, person | He does not get it |
| soldier, 4 tiles | He gets it from 4 tiles away |
| soldier, 8 tiles | He does not get it from 8 tiles away |
| soldier, no AI | A player without an AI does not get it |
| soldier, empty script | A player whose script says nothing does not get it |
| soldier, guard script. chest, guard script | Our script keeps a computer player from getting it |
| soldier, finder | A script can let a computer player get it |
| soldier, two at once | The person gets it when a computer player comes at the same time |
| soldier, again | What the person has found stays his when a computer player comes later |
| soldier, once owned | What a trigger gave to Gaia cannot be taken |
| soldier, not converted | A unit with the hero status "cannot be converted" cannot be taken |
| building, by trigger | A trigger gives a building of Gaia to the person when he is near |

`one who resigns` (map 3) shows whether the person gets the soldier of a player who is out, and `neutral players` (map 2) that a soldier of a neutral player keeps his owner beside another one. They are decided in the same way.

The results end with one recommended setting for each case of the missions: a soldier, a villager, a hero, a building and a War Chest, for the person and against a computer player. Each decided claim becomes a finding of its own.

**A run is valid** when the line of `wall, no order (must FAIL)` says FAILED on map 1 of the same evening, and the game showed no message about a script. A line that says "not measured" makes the run void for that test only. A run in which the game crashes is not valid. A line that still says "not measured yet" because the map ended by itself counts as failed, and the results say what ended it.

All runs are played at the game's normal speed, 1.7, on the current build, 101.103.57257, from the start to the message "All tests are over". A picture is taken then, and at each unexpected end. The pictures stay outside git ([RUN-8](../../../standards/experiments.md#run-8)).

**A rehearsal comes first**, and counts for nothing. It shows that the maps load, that the lines change, that all of them fit on the screen, and that the test that must fail does. When a script or a map has to change after it, this plan and its hash are changed too, before any run that counts.

A test that fails is built alone once more (`--test NAME`). When it is good there, a neighbour spoils it. Then the suite is repaired, and the runs start again under a new plan.

**To repeat it in AoE2 DE** the same cells need units of that game in place of the Axeman, the Clubman, the Slinger and the War Chest, and the settings are the same. That is another experiment.

Not covered: an ally who is told to take units, a hero who comes first, a thing behind a wall, and distances between 1, 4 and 8 tiles.

## Deviations
