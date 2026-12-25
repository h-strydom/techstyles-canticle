# EXP-20261225-10: Does AoE2 DE give nine civilizations with oddities what our tree says?

- Searched: tree, technology, disable, enable, unit, building, upgrade, limit
- Found: [F-0007](../../findings/F-0007-enabling-a-technology-skips-requirements.md), [F-0009](../../findings/F-0009-disabled-units-stay-hidden.md) and [F-0010](../../findings/F-0010-upgraded-units-keep-their-id.md) are about switching things off, but in Return of Rome. [F-0032](../../findings/F-0032-tree-pages-and-data-disagree.md) compares files, and nobody looked in the game.
- Attempt: 1
- Main measure: how many of the 15 readings of part A are as predicted, in each of the two runs
- Pass: 15 of 15 in both runs
- Fail: at least one reading is not as predicted, and it is the same in both runs
- Undecided: anything else
- Stop: after 48 readings, which are 2 runs of the 15 in part A and 2 of the 9 in part B
- Review: passed on the second look, 2026-12-25, before any reading, by an independent agent that did not write the plan, on condition of one change: reading 14 starts in the Imperial Age. The first look blocked it on the source of the predictions and on the rule for a fail

## Method

A person plays, on the current build, at normal speed, from Single Player, Standard Mode, Custom Scenario. The scenarios are made in the editor on the smallest map, and not in Python. Player 1 is the person, with 10 Villagers and 20000 of each resource. Player 2 is a computer player without a script, with a Town Center in the far corner. All Techs is off, and there are no triggers except where the text says so. No cheats and no loaded saves. A crash is written down and the scenario is played again.

A reading is one of: the button is there and works, it is there and grey, it is not there. A picture of the panel is kept for each. The second run takes the scenarios in the opposite order.

**The predictions** come from `uv run techtree` as it is on `main` before the first run, with data made from the build that is played. The commit and the SHA-256 of the data go into the results. When it is not the one of F-0032, the predictions are made again before the first run, and that goes under Deviations.

### Part A: nothing is off

Each civilization has a Town Center at the start, and what the third column names.

| | Civilization | Starts in, with | What is done | Predicted |
|---|---|---|---|---|
| 1 | Khmer | Dark Age | Look at Feudal Age in the Town Center | works |
| 2 | Khmer | Feudal Age | Look at the Stable among the buildings | works, without a Barracks |
| 3 | Britons | Dark Age, a Mill | Look at Feudal Age | does not work |
| 4 | Britons | Dark Age, a Mill | Build a Lumber Camp, and look again | works |
| 5 | Sicilians | Feudal Age, a Donjon | Look at the Donjon | trains Serjeants |
| 6 | Sicilians | Castle Age, a Castle | Research First Crusade | Serjeants appear at the Town Center |
| 7 | Goths | Castle Age, a Castle and a Barracks | Look at the Barracks | no Huskarl |
| 8 | Goths | the same | Research Anarchy, and look again | trains Huskarls |
| 9 | Bulgarians | Castle Age, a Krepost | Look at the Krepost | trains Konniks |
| 10 | Bulgarians | Imperial Age, a Castle | Look at the Castle | no Sappers. The tree page shows them |
| 11 | Malay | Imperial Age, a Market | Look at the Market | Guilds works. The tree page says no |
| 12 | Malay | Castle Age, a Castle and a Dock | Research Thalassocracy, and look at the Dock | it is a Harbor |
| 13 | Cumans | Feudal Age | Look at the Town Center among the buildings, and build it | works |
| 14 | Burgundians | Imperial Age, a Castle and no Barracks | Research Flemish Revolution | all Villagers become Flemish Militia |
| 15 | Mapuche | Feudal Age, an Archery Range and a Settlement | Look at both | both train Skirmishers |

### Part B: something is off

Here we predict nothing that counts, because the data does not say what the game stops. Each reading can become a finding of its own. All are the Britons with a Barracks, unless the text says something else. Numbers are those of the game, and where one is not in the editor's list, that is the reading.

| | Off, in Options | Starts in, with | What is read |
|---|---|---|---|
| 16 | Archery Range (87) only | Feudal Age | Can it be built now, and after Castle Age, and after Imperial Age? |
| 17 | Archery Range (87, 10, 14) | Feudal Age, one Archery Range | Does the one that stands train Archers, and still after Castle Age? Can Crossbowman be researched? |
| 18 | Archer (4) | Feudal Age, an Archery Range | Is Crossbowman offered in the Castle Age, and is there a Crossbowman to train after it? |
| 19 | Crossbowman, the technology (100) | Castle Age, an Archery Range | Is Arbalester offered in the Imperial Age? |
| 20 | nothing. A trigger disables object 4 in the first second | the same as 18 | the same as 18 |
| 21 | Castle | Castle Age, Sicilians with a Donjon | Can the Donjon still train Serjeants? |
| 22 | nothing. A trigger disables technology 151, which brings the Archer and has no name | Dark Age, an Archery Range | Is there an Archer in the Feudal Age? |
| 23 | nothing | Dark Age, 3 Villagers and no Town Center | Can they build a Town Center? |
| 24 | Town Center | the same as 23 | the same as 23 |

## Deviations
