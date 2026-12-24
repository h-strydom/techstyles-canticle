# The findings of the old projects, sorted

The owner's older projects for the game held experiments and notes on how the game behaves. This file sorts them, so that a later question finds them by search. It is the state of December 2026 and no rule. Only the [findings](findings/README.md) count as known. To use another line from here, test it, or record it as a finding with its limits.

## Groups

| Group | Meaning | Experiments | Engine facts |
|---|---|---|---|
| engine | How the game behaves, measured | 1 | 176 |
| own | What the owner's AIs tried | 47 | 0 |
| influenced | The question, the idea or the numbers came from another AI. Do not use | 14 | 1 |
| unclear | Mixed. Ask the question again before using it | 6 | 0 |

Playing against another AI is no influence by itself. A win against the game's own AI says only that.

What the experiments share, and why none is more than `low` ([FND-4](../standards/findings.md#fnd-4)):

- One kind of map (Arabia) and mostly the same ten maps, 2004 to 2013. The ten maps kept for the final check were never played.
- Ten games for each version, and the drills only from one side.
- Mostly at speed 8, and all in 26 hours.

## Lessons on method

Solved problems came back. The causes can be seen in the history:

1. **A solution stayed in one file.** The library names two stances the wrong way round ([F-0024](findings/F-0024-aoe2control-swaps-two-stances.md)). On 17 December at 11:26 new code for the army used the wrong name. At 11:32 a fix in that file used the numbers. At 18:58 a new file for riders used the wrong name again, and that was found at 22:53. Six openings had been judged with it.
2. **A solved problem had no test that ran again.** Losing soldiers near a town centre was nearly solved in experiment 1 (0.4 for each match). It came back in 33 (47 of 76 losses), 48 (21 of 33), 52 (12 of 23) and 55 (25 of 52). The drill that measured it last ran at 03:21, before all of these. The drill for defending against scouts last ran on the first evening.
3. **An old rule broke a new plan.** Experiment 29 let the army come first under pressure. That rule then spoiled one match in 61 and four in 63, and each time it got another exception.
4. **One map decided.** Of 73 matches against the game's own AI that the logs show as ended, from 10:25 on the last day, 31 were on map 2013. The scout opening won there and then won none of two on new maps.
5. **The next change came before the answer.** 14 of the 67 pages that we read have no answer. Ten of them have an empty result. Several settings were then switched on together, so nobody knows which one helped.
6. **The comparison with another AI set the direction.** The plan of the first evening said that nothing is taken over from other AIs. Pages then began to ask why the other AI had more villagers, shorter ways or fewer steps back. The last evening ended with a copy of the game's own AI as the new start.

These rules answer them: [RES-4](../standards/research.md#res-4), [RES-5](../standards/research.md#res-5), [RUN-2](../standards/experiments.md#run-2), [RUN-5](../standards/experiments.md#run-5), [TST-5](../standards/tests.md#tst-5) for a solved problem that keeps its test, and [OPP-5](../standards/opponents.md#opp-5) for another AI as the measure.

## Where page and data disagree

We calculated the main numbers of the pages marked below again with the old tool: from the recordings, from the logs for wins and times, and from the stored tables for the openings (6, 8, 12, 16 and 21). They agree, except here:

- **Speed.** The notes of the match tool say that armies come out smaller at speed 8 than at speed 2. On ten maps both armies together were 6.7 soldiers smaller, with a 95% range from -18.6 to +4.9. That is not shown.
- **Experiment 27** has no result, but its matches exist. On the six maps that were finished in both versions, soldiers killed minus lost rose by 14.0 (-3.3 to +30.0). Its mark was missed. Villagers lost fell from 18.7 to 3.7 (-25.2 to -5.5).
- **Experiment 2** names version `357ff18`. The log of its attack drill says `1dee7a7` with changes that were not committed.
- **Experiments 1 and 2** say that the pass mark was set before the matches. Git shows the mark of experiment 1 three minutes after the attack drill of the owner's AI began, and that of experiment 2 21 seconds after. No match of experiment 2 can have ended by then. The table calls this "mark late".
- **Engine facts 29 and 73** disagree on setting the amount of a Gaia pile by script. Fact 36 is wrong and corrected by 35. The script labs say both that an upgraded unit changes its id and that it keeps the first one.

## Builds

The pages do not name the build. These records do:

| Date | Build | Seen in |
|---|---|---|
| 2026-10-30 | 101.103.54800 | engine fact 3 |
| 2026-11-03 | 101.103.57257 | the unit tables of the old mission editor |
| 2026-12-16 | 101.103.57257 | the notes of the old match tool |
| 2026-12-22 | 101.103.57257 | the notes of the script labs |
| 2026-12-25 | 101.103.57257 | the installed game, which is Steam build 26272505 |

So a test from 2026-11-03 to 2026-12-25 ran on 101.103.57257, unless the game went back a version in between. For 2026-10-31 to 2026-11-02, and before 2026-10-30, the build is unknown. No finding was made from those days, because a finding names its build ([FND-3](../standards/findings.md#fnd-3)). The number is the version of the program.

## Sources

They stay outside git. The number is the SHA-256 of the file.

| File | SHA-256 |
|---|---|
| `engine-facts.md`, old mission editor | `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20` |
| `feasibility.md`, old RoR project | `a407ec5eaeab24909e7572b86c5221e844883ae63747a6432166dcbe0453493d` |
| `aoe2-mechanics.md`, old RoR project | `d00d17d184ea10899d8ff4167577797991dc0dca8b2168f0413c30512a70ea6d` |
| `README.md`, old match tool | `dcbc5cb99f41986cc5af7334d984269026d9f9f1ec610b3ae85815af5b0dc954` |
| `README.md`, script labs | `2e95ffdb85c75741e7ecfd88199d9e61733357c9104fd062fe13228d22338c0c` |
| `PLAN.md`, old AI project | `9e278737447ca359674c8bc4922ab08bddb0e651470f5c3fc33899d9d5dde015` |
| `20261216-173813.jsonl`, speed 8 against 2 | `2f4a37166d3d5c4a1d24c51e7fd77386d6038dae8f7d9aa0408dbcdf72624de8` |

## Experiments

The pages of the old AI project, numbers 1 to 68. "Mark first" means that git shows the pass mark before the matches.

| Page | About | Group | Tries | Result | Numbers checked | Finding |
|---|---|---|---|---|---|---|
| 001 | Naga is the measure, and the AI was planned from notes on Naga's games | influenced | 10 maps, 2 drills, mark late | Killed 6.5 villagers against 0.4, but failed at home | yes |  |
| 002 | A smaller distance to an enemy town centre | own | 10 maps, mark late | Failed: 10.7 more archers lost | yes | [F-0021](findings/F-0021-archers-under-a-town-centre.md) |
| 003 | Going in under an empty town centre | own | 10 maps, mark first | Failed: 9.3 more archers lost | yes | [F-0021](findings/F-0021-archers-under-a-town-centre.md) |
| 004 | Looking for villagers at their camps | own | 10 maps, mark first | Undecided | yes |  |
| 005 | The mark is the raid of the game's own AI | influenced | none | Never answered |  |  |
| 006 | How good is the opening, and how much do results move by themselves | own | 2 x 20 openings, mark first | Failed its mark. Identical batches differ | yes | [F-0023](findings/F-0023-identical-matches-differ.md) |
| 007 | Going back the way they came | own | none | Never answered |  |  |
| 008 | One villager waiting in the queue | own | 20 openings, mark first | Undecided | yes |  |
| 009 | When to lure the first boar | own | 2 batches, void | The switch did nothing |  |  |
| 010 | The hunted villager goes inside | own | none | Put off |  |  |
| 011 | Helpers wait for the boar | own | 2 matches | Stopped |  |  |
| 012 | An opening with 19 villagers | own | 20 openings, mark first | Failed by 12 s: 7:42 | yes |  |
| 013 | Finding all the sheep | own | 20 openings, mark first | Just failed: 7.45 of 7.5. Cause not shown |  |  |
| 014 | Where the first lumber camp goes | own | 2 maps, 4 ways | A choice, not a proof |  |  |
| 015 | A house that nobody builds | own | 20 openings, mark first | Passed. Seen before on one map only | yes |  |
| 016 | Did the opening get slower | own | 2 x 20 openings, mark first | Yes, by 12 s | yes |  |
| 017 | Stepping back between shots | own | 3 x 10 maps, mark first | Failed | yes | [F-0022](findings/F-0022-stepping-back-does-not-help-archers.md) |
| 018 | Splitting the army | own | none | Never answered |  |  |
| 019 | Repeated orders. The page ends by comparing with the archers of the game's own AI | unclear | 2 x 10 maps, mark first | Failed. A second look was not planned | yes |  |
| 020 | One target or the closest. The question came out of that comparison | unclear | 3 x 10 maps, mark first | Failed: one target for seven stays | yes |  |
| 021 | The question is a gap to the villagers and idle time of the game's own AI | influenced | 4 x 10 maps, mark first | Failed | yes |  |
| 022 | Follows from 021 | influenced | started, not finished | Never answered |  |  |
| 023 | Not leaving with the smaller army | own | 2 maps | Undecided: she never left |  |  |
| 024 | The guess is "as much for each villager as they do" | influenced | 2 maps | Undecided |  |  |
| 025 | Villagers near a tower | own | none | Never answered |  |  |
| 026 | Skirmishers last. The page explains its result beside the archers of the game's own AI | unclear | 2 x 10 maps, mark first | Failed: no difference | yes |  |
| 027 | Tests 23 to 25 together, and 24 is influenced | unclear | 10 maps and 6 maps, mark first | Never written up. See below | yes |  |
| 028 | The question came from how the archers of the game's own AI behave | influenced | none | Never answered |  |  |
| 029 | The number of ranges came from matches that the game's own AI won | influenced | 2 maps | Undecided |  |  |
| 030 | The new distance follows the one measured at the game's own AI | influenced | 2 maps | Half |  |  |
| 031 | The owner's idea, but measured beside the game's own AI | unclear | none | Never answered |  |  |
| 032 | High ground | own | none | Never answered |  |  |
| 033 | Finishing a won match | own | 2 maps | Undecided |  |  |
| 034 | Cutting off gold | own | 2 maps | Undecided |  |  |
| 035 | Stepping aside from mangonels | own | 2 maps | Did not help |  |  |
| 036 | Spearmen as guards | own | 2 maps, 3 tries | Undecided |  |  |
| 037 | Villagers in the open | own | 2 maps | Undecided |  |  |
| 038 | The marks are the opponent's times | influenced | 2 maps | Failed |  |  |
| 039 | The number of farms came from a table beside the opponent's | influenced | 2 maps | Two of three marks |  |  |
| 040 | Wood behind the town | own | 2 maps | Looked good |  |  |
| 041 | One mangonel, one tower | own | 2 maps | No difference |  |  |
| 042 | Knights with the archers | own | 2 maps | Failed |  |  |
| 043 | A rush, seen by a person | own | 1 map | A list of faults |  |  |
| 044 | Placing buildings through Lua | own | 1 map | Looked good |  |  |
| 045 | Leading the army through Lua | own | 1 match | Failed |  |  |
| 046 | Staying at his gold | own | 2 matches, 1 map | Failed | yes | [F-0024](findings/F-0024-aoe2control-swaps-two-stances.md) |
| 047 | Scouting. Compared with the opponent's scout, but with a mark of its own | unclear | 1 match | Two of three marks |  |  |
| 048 | Stuck between two buildings that shoot | own | 1 match | Passed, one match |  |  |
| 049 | Drop sites and rams | own | 1 match | Lost before the test began |  |  |
| 050 | Hills and retreats | own | 1 match | Undecided |  |  |
| 051 | Six on the berries. Follows from 021, and a mark is the opponent's number of villagers | influenced | none | Never answered |  |  |
| 052 | Chasing, and wild animals | own | 1 match | Passed, one match |  |  |
| 053 | Where the army stands | own | 1 match | Failed |  |  |
| 054 | Which fights to take | own | 1 match | Won, one match |  |  |
| 055 | Standing in fire | own | 5 maps of 10 | Failed: 1 win of 5 | yes |  |
| 056 | The range before the mine | own | 10 maps, mark first | Failed |  |  |
| 057 | Shooting from outside | own | 10 maps, mark first | Won 7 of 10. Its mark was missed | yes |  |
| 058 | No long walks home | own | 5 maps of 10, then 3 | Failed: 2 wins of 5, then 1 of 3 | yes |  |
| 059 | Houses as the wall | own | 10 recordings, then single matches | No run of one version over ten maps | yes |  |
| 060 | An army for a long game | own | none | Never answered |  |  |
| 061 | The army was chosen from what the game's own AI answers with | influenced | 9 matches, 3 maps | 2 wins | yes |  |
| 062 | Men-at-arms into archers | own | 3 matches, 3 maps | 3 wins of 3 | yes |  |
| 063 | A limit was set from what the game's own AI answers with | influenced | 6 matches, 1 map | 1 win | yes |  |
| 064 | An early raid with militia | own | 4 matches, 1 map | 2 wins, neither through the raid | yes |  |
| 065 | Scouts into archers | own | 2 matches, 1 map | No win | yes |  |
| 066 | A castle and its unit | own | 2 matches, 1 map | 2 wins of 2 | yes |  |
| 067 | Which units have no target while an enemy is close | engine | recordings of 1 map, not planned | Seen | yes | [F-0025](findings/F-0025-walking-shooters-have-no-target.md) |
| 068 | By its title and the list. Not opened | influenced | not opened | not opened |  |  |

## Other sources

| Source | About | Group | How sure |
|---|---|---|---|
| Old RoR project, `feasibility.md` | Tests of 2026-11-09 and 2026-11-10 on data mods, garrisons, ruins and technologies | engine | One test each. The results are in the engine facts, with fact 35 correcting fact 36 |
| Old RoR project, `aoe2-mechanics.md` | Combat attributes and map tricks, logged every 2 s | engine | One test each, and some units strayed. In the engine facts |
| Old match tool, `README.md` | How the game starts, restarts and ends matches | engine | One or a few tries each |
| Old match tool, `README.md`, speed | Speed 8 against speed 2 on ten maps. Other AIs played both sides | unclear | Checked below: the difference is not shown |
| Old match tool, `ai-design.md` | Its first part is called "How Naga's games go". Not read further | influenced |  |
| Script labs 1 to 4 | Single units, creating units, armour, relics | engine | One lab each, AoE2 DE |
| Script labs 5 to 14 | Units that build, trade, charge, reflection, repeated technologies | engine | One lab each. Result files are kept |
| Script labs 15 to 38 | Technology states, copies of units that miss upgrades, hills, garrison shooting | engine | One lab each. No result files |
| Script labs 39 to 76 | Projectiles, trample, unit ids after upgrades, gatherers | engine | One lab each. No result files |
| Script labs 79 to 116 | Prices, spare technologies, first form of a unit line | engine | One lab each. No result files |
| Script labs, `UNCHECKED.md` | Effects that nobody has seen in the game | engine | Open |
| Notes on Crucible | Prices, points, difficulty and items of Crucible | own | Design, not findings. The notes on how computer players fail are observations |

## Engine facts

From `engine-facts.md`, numbered in its order. **Sure** says how it was seen: `test` is one test in the game, `tests` two or more, `data` was read in the data of the game, `tool` was checked outside the game, and `open` was not seen in the game. The date is that of the test, or `by` the day it was written down.

### Files and loading

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 1 | Return of Rome uses scenario format 1.59 with header variant 2 (AoE2: 1). Its ids differ, terrains and Gaia objects match | engine | tests | 2026-10-31 |  |
| 2 | Generated Return of Rome scenarios and campaigns run: scripts, timers, choices, victory, saved keys | engine | test | 2026-10-31 |  |
| 3 | Scenarios written by AoE2ScenarioParser 0.9.8 load and run | engine | test | 2026-10-30 |  |
| 4 | A scenario file can be replaced while the game runs. The next start plays the new one | engine | test | 2026-12-08 |  |
| 5 | AoE2 cannot open a scenario that is a file symlink | engine | test | 2026-11-30 |  |
| 6 | The `.aoe2campaign` format is known: 47 campaigns were written back byte for byte | engine | tool | by 2026-10-30 |  |

### Campaign screens

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 7 | The campaign screen comes from `<name>_layout.json`, the intro from `<name>.json` | engine | test | by 2026-11-01 |  |
| 8 | The game reads these two files only from a mod, not beside a campaign in the profile | engine | test | by 2026-11-01 |  |
| 9 | The internal name of a campaign must equal its file name, or the screen is not found | engine | test | by 2026-11-01 |  |
| 10 | A layout takes literal text and the game's own materials. Without one the book shows 9 missions at most | engine | test | 2026-11-01 |  |
| 11 | An intro plays the game's sound events, or plain 16-bit PCM named `.wem`. MP3, WAV and OGG are ignored | engine | test | 2026-11-07 |  |
| 12 | The instructions of a scenario do not show before a campaign mission | engine | test | 2026-11-26 | [F-0004](findings/F-0004-instructions-do-not-show-in-a-campaign.md) |
| 13 | The mod that holds a campaign's intro must be enabled | engine | test | 2026-11-26 |  |
| 14 | Intro text fades in over `TextFadeDuration`. `TextRect` counts in 3840 x 2160 | engine | test | 2026-11-26 |  |

### Data mods

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 15 | A campaign can use a data mod, chosen on the campaign screen | engine | test | 2026-11-09 |  |
| 16 | A Return of Rome scenario does not record its data mod | engine | tests | 2026-11-17 |  |
| 17 | Choosing another data mod than the scenario's own shows a warning | engine | test | by 2026-11-09 |  |
| 18 | A data mod that was installed again needs a restart of the game | engine | test | 2026-11-17 |  |
| 19 | Restart and Next level start the mission without the data mod | engine | test | 2026-11-26 |  |
| 20 | A chosen data mod applies in a campaign | engine | test | 2026-11-09 |  |
| 21 | A new drop site needs `dropsites.json` and an entry for each villager job. The second half was seen later | engine | tests | by 2026-11-09 |  |
| 22 | A mod with only `dropsites.json` counts as a data mod, and only one can be active | engine | test | 2026-11-09 |  |

### Resources (Return of Rome)

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 23 | Work rate 0 on a gatherer stops gathering | engine | test | 2026-11-09 |  |
| 24 | The gather bonuses make a resource last longer. The value 0 is ignored | engine | test | 2026-11-09 |  |
| 25 | Food and Wood Generation count per minute | engine | test | 2026-11-09 |  |
| 26 | Military Food Trickle and Chopping Gold Productivity do nothing in Return of Rome | engine | test | 2026-11-09 |  |
| 27 | The target decides what is gathered, not the task's resource | engine | test | 2026-11-09 |  |
| 28 | XS reads what is left in a resource pile | engine | test | 2026-11-09 |  |
| 29 | Setting the amount of Gaia piles by XS at the start did not show in two runs. Fact 73 says that it works | engine | tests | 2026-11-23 |  |
| 30 | XS can set the price of a technology | engine | open | 2026-11-09 |  |
| 31 | Changing what a pile holds does not change what gatherers receive | engine | test | 2026-11-09 |  |
| 32 | XS can turn one resource into another at any rate | engine | test | 2026-11-09 |  |
| 33 | A negative change of attack or armour is the whole packed value negated | engine | data | 2026-11-25 |  |
| 34 | Combat abilities are bit flags. Which bit avoids friendly fire is not known | engine | data | 2026-11-25 |  |

### Attack classes

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 35 | A trigger can add an attack class with Add Attack Type (161) first | engine | test | 2026-11-09 | [F-0011](findings/F-0011-attack-class-needs-attribute-161.md) |
| 36 | Triggers cannot give an attack class that a unit lacks. **Wrong as written**: corrected by fact 35 | engine | tests | 2026-11-09 | [F-0011](findings/F-0011-attack-class-needs-attribute-161.md) |
| 37 | `xsEffectAmount` cannot add an attack class either | engine | test | by 2026-11-09 |  |
| 38 | A data mod can add an attack class | engine | test | by 2026-11-09 |  |

### Ruins, the Monument and artifacts (Return of Rome)

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 39 | The monument trickle pays for the Monument only, not for Artifact Ruins | engine | test | 2026-11-09 |  |
| 40 | Artifacts cannot garrison | engine | test | 2026-11-09 |  |
| 41 | Ids of the AoE1 artifact (25), War Chest (44) and Relic Carts (159, 944, 1304) | engine | data | 2026-11-09 |  |
| 42 | A copy of the Monument with the look of ruins earns the trickle, also after capture | engine | test | 2026-11-09 |  |
| 43 | Garrison rules check the class of the unit. Artifact copies in other classes can enter | engine | test | 2026-11-09 |  |
| 44 | The capture setting of a unit decides who may take it, and when | engine | test | 2026-11-09 |  |
| 45 | Artifact Ruins are captured on contact, and XS can pay for each one owned | engine | test | 2026-11-23 |  |
| 46 | The work rate of a building speeds up training and research | engine | test | 2026-11-09 |  |

### Porting units from AoE2 into Return of Rome

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 47 | Return of Rome reads sprites from the shared folder, so AoE2 units need no copied art | engine | test | 2026-11-09 |  |
| 48 | Some unit ids and a third of the graphic ids mean something else in Return of Rome | engine | data | 2026-11-09 |  |
| 49 | A data mod can bring its own technology icons, shown by Change Technology Icon | engine | test | 2026-11-20 |  |
| 50 | `icon_id` points into Return of Rome's own icons | engine | test | 2026-11-09 |  |
| 51 | Technologies can exclude each other only when one completes. Two can still be queued | engine | test | 2026-11-09 |  |
| 52 | A technology price in a spare resource is ignored | engine | test | 2026-11-09 |  |
| 53 | Exclusion as in Chronicles does not happen in Return of Rome | engine | test | 2026-11-09 |  |
| 54 | Alternate forms of ported units come along when the linked unit is copied | engine | test | 2026-11-09 |  |

### AoE2 unit tasks and effects in Return of Rome (data mod)

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 55 | HP transform (158) and the Mule Cart (153) work on Return of Rome units | engine | test | 2026-11-09 |  |
| 56 | Technology effects 7, 25 and 11 work | engine | test | 2026-11-09 |  |
| 57 | Technology effects on food cost, population room, armour, attack and farm food work. A building has another id in each age, so an effect on one id stops at the next age | engine | test | 2026-11-10 |  |
| 58 | The bonuses of a civilization sit in its technology tree effect and its team effect | engine | test | 2026-11-10 |  |
| 59 | Auras (155) and loot (154) do not work in Return of Rome | engine | test | 2026-11-09 |  |

### Unit fire modes and economy tricks (Return of Rome)

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 60 | Several shots at once can be set by trigger | engine | test | 2026-11-09 |  |
| 61 | Splash like a mangonel can be set by trigger | engine | test | 2026-11-09 |  |
| 62 | Units can switch mode by hand with trait 8 | engine | test | 2026-11-09 |  |
| 63 | A second attack by kind of target works with charge type 6 | engine | test | 2026-11-09 |  |
| 64 | That charge projectile obeys the minimum range of the unit | engine | test | 2026-11-09 |  |
| 65 | A charge projectile with a longer range extends what the unit attacks | engine | test | 2026-11-09 |  |
| 66 | Player resource 33 switches fixed civilization functions | engine | test | 2026-11-09 |  |
| 67 | XS reads and empties what a villager carries | engine | test | 2026-11-09 |  |
| 68 | A unit can cost a spare resource | engine | test | 2026-11-09 |  |

### Map tricks (Return of Rome)

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 69 | Flags and an overlay layer do not block building | engine | test | 2026-11-09 |  |
| 70 | Unbuildable ground with another terrain as overlay blocks building and looks normal | engine | test | 2026-11-09 |  |
| 71 | Units march in formation with action type 18 or 19 and a group move | engine | test | 2026-11-09 |  |
| 72 | A safe zone works by XS. The same by looping trigger leaked, and splash still hurts | engine | tests | 2026-11-09 |  |
| 73 | XS sets the amount of a pile. Modify Object Attribute 21 did not. Fact 29 disagrees | engine | test | 2026-11-09 |  |
| 74 | Several choices stack on the screen, and one can hide under the menu | engine | test | 2026-11-09 |  |
| 75 | The editor counts elevation from 1, the file from 0 | engine | test | 2026-11-13 |  |

### Techs at runtime (Return of Rome)

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 76 | A technology without a building can be put on one in play by trigger | engine | test | 2026-11-10 |  |
| 77 | XS can rename a technology in play | engine | test | 2026-11-10 |  |
| 78 | A start above the Stone Age researches some technologies for free | engine | test | 2026-11-10 |  |
| 79 | A researched technology comes back only by Enable/Disable Technology | engine | test | 2026-11-10 |  |
| 80 | A trainable unit adds a gather point button at button 11 | engine | test | 2026-11-10 |  |
| 81 | Two percentage effects on HP multiply | engine | test | 2026-11-10 |  |
| 82 | After an upgrade, units keep their old id, so an effect on the new id misses them | engine | tests | 2026-11-18 | [F-0010](findings/F-0010-upgraded-units-keep-their-id.md) |
| 83 | A unit switched off by trigger stays hidden when an upgrade brings it | engine | test | 2026-11-24 | [F-0009](findings/F-0009-disabled-units-stay-hidden.md) |
| 84 | The same when a technology enables it | engine | tests | 2026-11-24 | [F-0009](findings/F-0009-disabled-units-stay-hidden.md) |
| 85 | Technology 408 is always Spies | engine | test | 2026-11-24 |  |
| 86 | Ships and land units can both enter Shallows and Beach | engine | data | 2026-11-24 |  |
| 87 | A free technology with research time 0 is researched by the game itself | engine | test | 2026-11-18 |  |
| 88 | A building given to a player keeps its age look, and replacing it loses its buttons | engine | test | 2026-11-18 |  |
| 89 | The price of a technology stops at 0 | engine | test | 2026-11-21 |  |
| 90 | XS reads values for each player after a technology, in play | engine | test | 2026-11-21 |  |

### Adding buildings in a data mod

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 91 | A data mod can add a building that villagers build | engine | test | 2026-11-09 |  |
| 92 | The interface kind of a building decides its build page. Slots 14 and 15 did not show | engine | test | by 2026-11-09 |  |
| 93 | A copied building shows the name of the original | engine | test | by 2026-11-09 |  |
| 94 | A data mod can name a new unit. The tooltip is the build text's id + 20000 | engine | test | 2026-11-26 |  |
| 95 | Villagers build the Town Center through object 621, not 109 | engine | data | 2026-11-23 |  |
| 96 | More population room reaches only buildings that are finished later | engine | data | 2026-11-23 |  |
| 97 | Buttons 21 to 35 of a building show on a second page | engine | test | 2026-11-26 |  |
| 98 | The villager has no such pages | engine | test | by 2026-11-26 |  |
| 99 | Two Dock technologies of the Tool Age are enablers without research time | engine | data | by 2026-11-23 |  |

### Combat settings (Return of Rome, per unit with Modify Object Attribute)

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 100 | Regeneration, area damage, bonus damage resistance and charge work by trigger. Reflection is weak and melee only | engine | test | 2026-11-09 |  |
| 101 | Blast width 3 hit targets 2 tiles from the impact | engine | test | by 2026-11-09 |  |
| 102 | Minimum range 0 lets a Ballista hit an adjacent enemy | engine | test | by 2026-11-09 |  |
| 103 | The projectile of a unit can be swapped, with its speed and arc | engine | test | by 2026-11-09 |  |
| 104 | Maximum range 3 lets a Hoplite attack from range | engine | test | by 2026-11-09 |  |
| 105 | Friendly Fire Damage (119) does not stop friendly fire | engine | tests | 2026-11-09 |  |
| 106 | Blast Attack Level + 4 stops friendly fire. + 8 does nothing | engine | test | 2026-11-09 |  |
| 107 | Trade Food, Wood and Stone Percent work, at about half the setting | engine | test | by 2026-11-09 |  |

### Garrisoned arrows

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 108 | More missiles alone do not make garrisoned villagers shoot | engine | test | 2026-11-09 |  |
| 109 | What the towers of AoE2 have and those of Return of Rome lack | engine | data | 2026-11-09 |  |
| 110 | Garrison arrows work by trigger with attributes 107, 65 and 130 | engine | test | 2026-11-09 |  |
| 111 | Soldiers of Return of Rome cannot enter buildings without a data mod | engine | data | by 2026-11-09 |  |

### Triggers: training

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 112 | Triggers alone let a building train another unit (attributes 42 and 43) | engine | test | 2026-11-09 |  |

### AI scripts

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 113 | An AI must build the first-age id of a building. With a later one it never builds | engine | test | 2026-11-03 | [F-0020](findings/F-0020-ai-builds-the-first-age-id.md) |
| 114 | Custom AI scripts in a scenario load. A rule with about 40 actions gives ERR6002 | engine | test | 2026-11-03 |  |
| 114b | The limits for the length of a rule that the old checker used. They were counted in the scripts of the game's own AI | influenced | influenced | 2026-11-03 |  |

### XS

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 115 | XS changes one unit. On a unit at 0 HP it crashed the game | engine | test | 2026-11-09 |  |
| 116 | XS places a technology and disables it, and only a trigger enables it again | engine | tests | 2026-11-10 |  |
| 117 | XS sets HP and maximum HP of one unit. 0 destroys it | engine | test | 2026-11-17 |  |
| 118 | XS reads the current HP of a building | engine | test | 2026-11-23 |  |
| 119 | Transports do not put anyone ashore, by trigger or by order | engine | test | 2026-11-23 | [F-0013](findings/F-0013-transports-do-not-land-by-order.md) |
| 120 | XS can sail transports, and a landing must be faked | engine | test | 2026-11-23 | [F-0013](findings/F-0013-transports-do-not-land-by-order.md) |
| 121 | `xsGetUnitType` did not give the type | engine | tests | by 2026-11-23 |  |
| 122 | XS in a Script Call effect runs, with rules | engine | test | by 2026-10-30 |  |
| 123 | Script Call effects compile in trigger order, so the shared script comes first | engine | test | by 2026-10-30 |  |
| 124 | Whole numbers in XS have 9 digits at most | engine | tool | by 2026-10-30 |  |
| 125 | XS random numbers differ on each fresh start | engine | test | 2026-10-31 |  |
| 126 | XS writes to a file named after the scenario, or after the campaign inside one | engine | tests | 2026-10-31 |  |
| 127 | XS reads and writes files, and `xsGetVictoryPlayer()` names the winner in one last tick | engine | tests | 2026-12-08 | [F-0019](findings/F-0019-script-can-read-the-winner.md) |
| 128 | XS chat does not appear in the game log | engine | test | by 2026-10-30 |  |
| 129 | `xsChatData` fills in the value | engine | test | by 2026-10-30 |  |
| 130 | An attack-move never picks a wall | engine | test | 2026-11-21 | [F-0014](findings/F-0014-attack-move-ignores-walls.md) |
| 131 | `vector()` takes only literal numbers | engine | tool | by 2026-11-21 |  |
| 132 | XS has no `!` | engine | tool | by 2026-11-21 |  |
| 133 | `xsGetRandomNumberLH(low, high)` does not start at `low` | engine | test | 2026-11-21 | [F-0015](findings/F-0015-random-number-with-a-low-bound.md) |
| 134 | A player with only walls and towers is defeated | engine | test | by 2026-11-21 | [F-0016](findings/F-0016-houses-and-walls-do-not-keep-a-player.md) |
| 135 | When all others are defeated the game is won, whatever the victory settings | engine | test | 2026-11-23 | [F-0016](findings/F-0016-houses-and-walls-do-not-keep-a-player.md) |
| 136 | Signatures of `xsCreateUnit` and `xsGetDifficulty` | engine | tool | by 2026-11-21 |  |

### Players and victory

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 137 | Killing everything of the player loses a mission. There is no effect for it | engine | test | 2026-11-17 |  |
| 138 | A player with only Houses is defeated at once | engine | tests | by 2026-10-30 | [F-0016](findings/F-0016-houses-and-walls-do-not-keep-a-player.md) |
| 139 | The default computer player resigns, which can end a mission early | engine | tests | 2026-10-30 | [F-0018](findings/F-0018-the-games-ai-resigns.md) |
| 140 | A player with "None AI" still explores with idle villagers | engine | test | 2026-11-17 |  |
| 141 | An active player without units gets a starting town | engine | test | 2026-11-17 | [F-0017](findings/F-0017-empty-player-gets-a-town.md) |
| 142 | In a campaign, a random civilization always becomes Britons | engine | tests | 2026-10-31 |  |
| 143 | Choosing a random civilization by trigger works instead | engine | test | 2026-10-31 |  |
| 144 | Set Player Visibility gives allies shared sight | engine | test | 2026-11-17 |  |
| 145 | `cUnitAttackable` 0 does not stop splash. Blast Defense Level 0 does | engine | test | 2026-11-17 |  |
| 146 | Resource 203 set to 2 shows the whole map | engine | test | 2026-10-31 |  |

### Triggers

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 147 | Timers fire at their game time | engine | test | by 2026-10-30 |  |
| 148 | Display Timer with `%d` shows the seconds left | engine | test | by 2026-10-30 |  |
| 149 | Objective text shows only some player resources, such as `<Relics Captured, 4>` | engine | test | 2026-11-17 |  |
| 150 | Create Object with an attack-move over the area sends units to the target | engine | test | by 2026-10-30 |  |
| 151 | Create Decision gives two choices and Decision Triggered fires | engine | test | by 2026-10-30 |  |
| 152 | Modify Attribute cuts fractions, except on attributes stored as fractions | engine | test | by 2026-10-30 |  |
| 153 | Modify Attribute on hit points works | engine | test | by 2026-10-30 |  |
| 154 | A trigger cannot set half a population. The parser had already changed the value, see fact 166 | engine | test | 2026-11-07 | [F-0012](findings/F-0012-triggers-cannot-halve-population.md) |
| 155 | A Return of Rome scenario needs the header bytes and the data set of the editor | engine | tests | 2026-11-08 | [F-0002](findings/F-0002-header-byte-ends-a-ror-mission.md), [F-0003](findings/F-0003-ror-saves-need-data-set-11.md) |
| 156 | Remove Object by type over an area removed no Gaia bushes. By chosen objects it works | engine | test | 2026-11-07 |  |
| 157 | Task Object with queued points drives carts, but the player can stop them | engine | test | by 2026-10-30 |  |
| 158 | Units that arrive can be counted one by one with a looping trigger | engine | test | by 2026-10-30 |  |
| 159 | A stored choice carries into the next mission | engine | test | by 2026-10-30 |  |
| 160 | Several Create Object effects on one tile place one unit | engine | test | 2026-10-30 | [F-0005](findings/F-0005-one-unit-for-each-tile.md) |
| 161 | Create Object does not place a building over a berry bush | engine | test | 2026-11-19 | [F-0006](findings/F-0006-create-object-needs-free-ground.md) |
| 162 | Change Object Caption shows fixed text over buildings | engine | test | 2026-11-19 |  |
| 163 | Research Technology fires every second for as long as the technology is researched | engine | test | 2026-11-19 | [F-0008](findings/F-0008-research-condition-stays-true.md) |
| 164 | Switching a technology on skips what it requires | engine | test | 2026-11-19 | [F-0007](findings/F-0007-enabling-a-technology-skips-requirements.md) |
| 165 | A Create Decision with an empty second option shows one button | engine | test | 2026-11-19 |  |

### Known parser issue (AoE2ScenarioParser 0.9.8)

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 166 | The parser and the game both cut a population of -0.5 in a trigger. XS works | engine | test | 2026-11-09 | [F-0012](findings/F-0012-triggers-cannot-halve-population.md) |
| 167 | Attack and armour need the two fields for class and amount in the parser | engine | tool | 2026-11-09 |  |
| 168 | The parser reads a stored 0 as -1 | engine | tool | 2026-11-09 | [F-0026](findings/F-0026-parser-reads-zero-as-minus-one.md) |

### Campaign bank (Store / Load / Delete Key Value)

| Fact | What it says | Group | Sure | Date | Finding |
|---|---|---|---|---|---|
| 169 | Saved keys are whole numbers for one campaign | engine | test | 2026-10-19 |  |
| 170 | They survive a restart, and single scenarios do not see them | engine | test | 2026-10-19 |  |
| 171 | Any mission reads any key | engine | test | 2026-10-19 |  |
| 172 | A missing key gives the value set in the effect | engine | test | 2026-10-19 |  |
| 173 | Playing an earlier mission again asks whether to keep its choices | engine | test | 2026-10-19 |  |
| 174 | Saved keys work in Return of Rome | engine | test | 2026-10-19 |  |
| 175 | A campaign with a hub and runs works from start to end | engine | test | 2026-10-30 |  |
| 176 | Not known: whether saved keys survive a defeat | engine | open | 2026-10-19 |  |
