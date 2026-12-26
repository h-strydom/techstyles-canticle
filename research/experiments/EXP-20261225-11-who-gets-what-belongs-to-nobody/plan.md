# EXP-20261225-11: In Return of Rome, who gets the units and buildings of Gaia, and what stops it?

- Searched: Gaia, capture, convert, rescue, neutral, ownership, War Chest, found units, nobody
- Found: nothing about who gets them. [Old findings](../../old-findings.md) only name Gaia for bushes and piles of resources
- Attempt: 1
- Main measure: for each of the lines in the table, in how many of three valid runs it says good
- Pass: a claim is true when its line says good in three of three
- Fail: a claim is false when its line says FAILED in three of three
- Undecided: any other claim, and one whose control does not say good in three runs. Each claim is decided by itself
- Stop: after 3 valid runs, or after 5 runs in total
- Review: a first look on 2026-12-25 found that "does not get it" was also said when somebody died, and that controls were missing. Both are changed. A second look on the same day passed it

## Method

The maps are those of the [suite](../../../projects/ror-missions/tries.md) of the missions project. `uv run ror-missions suite FOLDER` makes them from the commit of this plan, and prints their SHA-256. This plan uses map 1 (`dad716fe660447e75abbaec4390aa6ad0676df82337fda11b03082910cba9a2c`), map 2 (`7ab25d5fe8524a59dce85a1dc711f7f5ab98e79d1fe728f821b55ecfcd851fb2`) and map 4 (`0afca9339a76941135b50660303998d75cff20ce6f5c0d9730748e83fa7d90a2`).

A soldier of a player, an Axeman, walks at 0:20 to a thing of Gaia and stands beside it, or as many tiles away as the line says. He must be there by 1:00, or the line says "not measured". When the thing should change its owner, it must do so by 1:30. When it should not, it must be there at 1:30 and still belong to nobody, while he stands beside it. So a dead thing or a lost walker is never good. The person has the seat of a human player, and triggers move his soldiers. "Our script" is [still.per](../../../projects/ror-missions/src/ror_missions/scripts/still.per), which sets `sn-allow-capturing-gaia-units` to 0, and the finder's is [finder.per](../../../projects/ror-missions/src/ror_missions/scripts/finder.per), which sets it to 1.

"Something does not happen" is only worth something when it does happen elsewhere. So such a claim has a control, and is decided only from runs in which the control says good.

| Line, each beginning with "nobody's" | Claim | Control |
|---|---|---|
| soldier, villager, hero, War Chest, building, each "person" | The person gets it by standing beside it | |
| soldier, 4 tiles | He gets it from 4 tiles away | |
| soldier, 8 tiles | He does not get it from 8 tiles away | soldier, person |
| gazelle, person | He does not get it | soldier, person |
| soldier, finder. chest, finder | A script can let a computer player get it | |
| soldier, no AI | A player without an AI does not get it | soldier, finder |
| soldier, empty script | A player whose script says nothing does not get it | soldier, finder |
| soldier, guard script | Our script keeps a computer player from getting it | soldier, finder |
| chest, guard script | The same for a War Chest | chest, finder |
| soldier, two at once. soldier, other sides | The person gets it when a computer player comes at the same time. The two lines differ in who comes from which side | soldier, finder |
| soldier, again | What the person has found stays his when a computer player comes later | soldier, finder |
| soldier, once owned | What a trigger gave to Gaia cannot be taken | soldier, person |
| soldier, not converted | A unit with the hero status "cannot be converted" cannot be taken | In the same cell he first takes one of the kind |
| building, by trigger | A trigger gives a building of Gaia to the person when he is near | |

When a finder gets nothing, no script gets anything here, and the claims about our script stay open.

`one who resigns` (map 4) shows whether the person gets the soldier of a player who is out, and `neutral players` (map 2) that a soldier of a neutral player keeps his owner beside another one. They are decided in the same way.

The results end with one recommended setting for each case of the missions: a soldier, a villager, a hero, a building and a War Chest, for the person and against a computer player. Each decided claim becomes a finding of its own.

**A run is valid** when the two lines that must fail, `wall, no order` and `soldier who stands`, say FAILED on map 1 of the same evening, and the game showed no message about a script. A line that says "not measured" makes the run void for that test only, and so do two results of one test on the same picture. A run in which the game crashes is not valid. A line that still says "not measured yet" because the map ended by itself counts as failed, and the results say what ended it.

All runs are played at the game's normal speed, 1.7, on the current build, 101.103.57257, from the start to the message "All tests are over". Pictures of all lines are taken then, and at each unexpected end. The pictures stay outside git ([RUN-8](../../../standards/experiments.md#run-8)).

**A rehearsal comes first**, and counts for nothing. It shows that the maps load, that the lines change, that all of them can be read in the objectives window, and that the two tests that must fail do. When a script or a map has to change after it, this plan and its hash are changed too, before any run that counts.

A test that fails is built alone once more (`--test NAME`). When it is good there, a neighbour spoils it. Then the suite is repaired, and the runs start again under a new plan.

**To repeat it in AoE2 DE** the same cells need units of that game in place of the Axeman, the Clubman, the Slinger and the War Chest, and the settings are the same. That is another experiment.

Not covered: an ally who is told to take units, a hero who comes first, a thing behind a wall, and distances between 1, 4 and 8 tiles.

## Deviations
