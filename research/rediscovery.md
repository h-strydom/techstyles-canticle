# Finding the old answers again

The [old findings](old-findings.md) about our AI are weak. The experiments were made in 26 hours, on one kind of map, mostly at speed 8. Many notes on the game itself come from Return of Rome. Here stands which of them we test again, in which order, and why. State of 2026-12-25, before the first test.

**Every skill is two questions, never one:**

1. **Does it work in the game?** A script gives the orders in a small, repeated fight. This shows the most that we can expect.
2. **Can our AI do it, and does the rest still work?** The same fight with our AI, then every earlier saved situation ([TST-5](../standards/tests.md#tst-5)), then whole matches.

"It did not help" from an old script answers neither. The second question has to wait: we have no AI yet.

## The order

| | Question | What it decides for the first version | Plan |
|---|---|---|---|
| 1 | Can a program outside the game lead units through files, and how late are its orders? | Whether the brain can stand outside the game at all, now that AoE2Control does not run on the server. Also how long it may think, and at which speed quick skills can be tested | [EXP-20261225-05](experiments/EXP-20261225-05-orders-from-outside-the-game/plan.md) |
| 2 | Do men-at-arms on an attack-move need help at a palisade, and is one simple rule enough? | Whether every army order needs somebody who notices that nothing happens. It is the usual exploit in [the goal](../ai/goal.md) | [EXP-20261225-06](experiments/EXP-20261225-06-an-army-at-a-palisade/plan.md) |
| 3 | Does stepping back between shots help archers when it is done well? | Whether we build quick control of single fights now or later. The owner is sure that it works, and the old test could not show it | [EXP-20261225-07](experiments/EXP-20261225-07-stepping-back/plan.md) |
| 4 | Do units on a move order never hit back, and which order avoids it? | The normal order for each march | after 1 |
| 5 | How early must villagers leave when archers come, how far, and when can they return? | The alarm of the economy: three of the nine situations in the goal | after 1 and the fog filter: when to leave depends on what the player can see |
| 6 | Which fights are even, and how much is lost by arriving one by one? | When the army goes, waits or leaves: the skirmishers in the goal | after 3, in the same rooms |

**Beside question 1, one small trial has been made** (2026-12-25, one match, no evidence). `xsTrainObject`, `xsBuildUnit` and `xsInitiateResearch` took the normal price for a villager, a house and Loom, and about the normal time. So a brain that works through a script can probably play a whole match. What they do when the resources are missing was not looked at.

**The owner has decided** (2026-12-25): "AI should not cheat, it should only do what a human player could do." In the trial `xsResearchTechnology` gave Loom at once and for free, and scripts can also create units and change resources. So the script that carries the orders of our AI uses only calls that do what a player's click does, such as move, attack, train, build and `xsInitiateResearch`. The script of a test may do more, because it is no player. A check can look for the forbidden names, and does not exist yet.

The other situations in the goal (camels, cheap units, free upgrades, the strength of a civilisation) are choices of a plan. No old finding is about them, so they are not here.

**Before two versions of our AI are compared in whole matches**, we play equal versions against each other, to see how much the results move by themselves ([F-0023](findings/F-0023-identical-matches-differ.md)).

**What "the rest still works" costs:** about 180 matches to see a loss of 20 points in the win rate ([table](literature/question.md#what-it-costs)). At 8.6 matches an hour that is 21 hours. So small fights decide first, and whole matches come once for several skills together.

## The inventory

Only claims that matter for how our AI plays. "Page" is an experiment of the old AI project, "fact" a line of the old engine facts, and "labs" are the old script labs. All three are [sorted here](old-findings.md), with their sources. DE is AoE2 DE, RoR is Return of Rome. Numbers of a page without a finding are as the page gives them.

**Retest** means that we need the answer. **Settled** means good enough for the first version. **Drop** means that nobody spends a match on it. **Later** is a retest that the first version does not wait for.

### Fighting

| Old claim | From | Game | Support | Verdict |
|---|---|---|---|---|
| Stepping back does not help archers | [F-0022](findings/F-0022-stepping-back-does-not-help-archers.md) | DE | 10 maps for each enemy, speed 8, one script. Against men-at-arms it could only have seen a gain of about 4 kills | **Retest**, 3 |
| An attack-move never picks a wall | [F-0014](findings/F-0014-attack-move-ignores-walls.md) | RoR | One test map | **Retest**, 2 |
| Walking units do not hit back | [F-0025](findings/F-0025-walking-shooters-have-no-target.md) | DE | 3 matches, not planned. The cause is a guess | **Retest**, 4 |
| Four archers lose to two skirmishers, and other tables of even fights | page 54 | DE | Calculated, never played as a test | **Retest**, 6 |
| Soldiers who arrive one by one are lost for nothing | pages 54, 55, 58 | DE | Seen in several matches, never measured alone | **Retest**, 6 |
| Higher ground gives a quarter more damage, lower ground a quarter less | pages 32, 50 | DE | Not tested by us. The [community wiki](https://ageofempires.fandom.com/wiki/Elevation) says the same, and in one place a third less for melee units uphill. We saw only excerpts of it | **Settled** for the first version, without a match |
| Archers near a defended town centre die for nothing | [F-0021](findings/F-0021-archers-under-a-town-centre.md) | DE | 2 x 10 maps, planned, worse on every map | **Settled**: stay out of reach. A saved situation |
| A rule keeps the army out of the fire of buildings | pages 48, 52, 55, 57 | DE | 30 of 1111 losses in ten matches. Before, it was often half. One script, on the maps used for tuning | **Later**, with our AI |
| Shooting villagers from outside the town wins matches | page 57 | DE | 7 wins of 10, which fits a true rate from 35 to 93%, on the maps used for tuning | **Later**, with our AI |
| Stepping aside from mangonels does not help | page 35 | DE | 2 maps | **Later** |
| Spearmen as guards of archers | page 36 | DE | 2 maps, 3 tries | **Later** |
| Cutting off gold wins | pages 34, 46, 53 | DE | The army never stayed there long enough | **Later** |
| Turning round on pursuers | page 58 | DE | 2 wins of 5, and the simulation had misled | **Drop** |
| One target for all, or the closest. Repeated orders | pages 19, 20 | DE | 10 maps each, but the question came from another AI | **Drop**. Ask anew if we need it |

### Openings and economy

| Old claim | From | Game | Support | Verdict |
|---|---|---|---|---|
| Three early militia win matches | page 62 | DE | 3 wins of 3, which fits a true rate from 29%. One opponent | **Later**, as one of our openings |
| A castle and its unit win. Knights and scouts do not | pages 42, 65, 66 | DE | 2 matches each | **Drop** |
| Times and orders of the old opening | pages 8 to 14, 16 | DE | At most 20 openings for each version, and they tune scripts that we do not use | **Drop** |
| A house that nobody finishes blocks the town | page 15 | DE | 20 openings, passed | **Settled**. A saved situation |

### Control and measuring

| Old claim | From | Game | Support | Verdict |
|---|---|---|---|---|
| A script reads files | fact 127 | DE | Single matches, and trials in which a program outside kept writing | **Retest**, 1 |
| A script orders units, and reads where they are and what they aim at | labs | DE | One lab each | **Retest**, 1 |
| Armies play worse at speed 8 | notes of the old match tool | DE | 10 maps. The difference is not shown | **Retest**, in 1 and 3 |
| Units keep their id after an upgrade | [F-0010](findings/F-0010-upgraded-units-keep-their-id.md), labs | RoR, DE | The labs disagree with each other | **Retest** as a check, before our AI counts units |
| A side with only houses or walls is defeated. One with nothing gets a town | [F-0016](findings/F-0016-houses-and-walls-do-not-keep-a-player.md), [F-0017](findings/F-0017-empty-player-gets-a-town.md) | mostly RoR | 1 to 3 cases | **Drop** for the AI. In our tests each side keeps its town centre |
| A script writes each second and names the winner | [F-0027](findings/F-0027-script-writes-each-second.md), [F-0030](findings/F-0030-script-names-player-2-as-winner.md) | DE | Planned matches | **Settled** |
| Equal matches do not repeat | [F-0023](findings/F-0023-identical-matches-differ.md), [F-0028](findings/F-0028-play-again-keeps-the-seed.md) | DE | 20 pairs, and 5 matches on one seed | **Settled**. How much, we measure with our AI |
| The game's own computer player resigns early | [F-0018](findings/F-0018-the-games-ai-resigns.md) | DE | Seven lost matches, all by resigning | **Settled**. A win against it often means only that |
| Two stances have the wrong name. One command for each update | [F-0024](findings/F-0024-aoe2control-swaps-two-stances.md), page 46 | DE | Seen twice, and once | **Drop**: both are about AoE2Control |
| Transports do not land by order | [F-0013](findings/F-0013-transports-do-not-land-by-order.md) | RoR | One day of tests | **Later**, with water maps |
| Limits of AI scripts: first building id, length of a rule | [F-0020](findings/F-0020-ai-builds-the-first-age-id.md), fact 114 | RoR | One case each | **Drop** for DE |

**Dropped as a group:** the 14 pages that [another AI influenced](old-findings.md#groups), and the pages without any result, such as 7, 18 and 25. Those are ideas, not claims. The other engine facts are about scenarios, scripts, campaigns and data mods, and the first version does not need them.

## What is still missing

Built: a map and scripts of our own, records of a test, an AI that does nothing, and matches without a record of each second. A scenario from the editor cannot be played.

The three plans have their scripts, [the program outside](../tools/orders/README.md) and [the readers of the records](first-tests/README.md). All three were played on 2026-12-25 and passed their marks. A reviewer calculated the results again and accepted them.

For all three plans:

- Players that leave the units of a test alone. The AI that does nothing does not: it gives attack orders when they fight ([F-0041](findings/F-0041-a-computer-player-orders-units-of-a-test.md)). [EXP-20261225-14](experiments/EXP-20261225-14-stepping-back-without-other-orders/plan.md) tries another AI of ours, and plays EXP-20261225-07 again with it.

For one plan or later:

- EXP-20261225-05: passing brings a decision record ([LAY-4](../standards/layout.md#lay-4)).
- Before question 5: a filter that hides what a player could not see (fog).
- For question 2 of each skill: our AI, the same filter, and the saved situations.
- For whole matches: the same map for both versions ([RUN-7](../standards/experiments.md#run-7)). The runner cannot choose a seed.
- For the owner: marking a moment while watching.
- Normal speed. The runner sets 2, 4 or 8.
