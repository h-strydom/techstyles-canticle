# EXP-20261225-14: In AoE2 DE, do archers win more against men-at-arms when a script steps them back, and the recordings hold no orders of the computer players?

- Searched: stepping back, kiting, archers, men-at-arms, orders of the computer player, strategic numbers
- Found: [F-0037](../../findings/F-0037-stepping-back-helps-archers-against-men-at-arms.md) saw a gain of 4.36. [F-0041](../../findings/F-0041-a-computer-player-orders-units-of-a-test.md) says that the computer players also gave orders in those fights, about ten in each, so the gain belongs to the script and these orders together
- Attempt: 2. The first was [EXP-20261225-07](../EXP-20261225-07-stepping-back/plan.md)
- Main measure: men-at-arms killed minus archers lost in a fight, stepping back minus standing, at speed 2, as the average over 8 matches with its 95% range (t, from one difference for each match)
- Pass: the average is at least 2, and the range leaves out 0
- Fail: the whole range is below 2
- Undecided: anything else, also when no trial reaches 0 orders of the computer players, or when not all 8 matches at speed 2 count
- Stop: after 16 matches that count, 8 at speed 2 and 8 at speed 8, or after the first match with an order of the computer players
- Review: first look on 2026-12-25, before any match, by an independent agent that did not write the plan. It may be played once these points are done, and they are: a fail no longer needs 90% of the shots, what counts as the same, smaller or gone against EXP-20261225-07 is fixed below, the batches are committed again when Easiest is used, the finding speaks of recorded orders only, and the runner learns the picture of the AI first. In the runner and the reader: one match with too many orders ends the experiment, and half a recording is no evidence. Passed on the second look by the same reviewer, 2026-12-26, before any match, with four small additions: how often a true gain of 1.5 fails, the word beside the outcome, units that leave their lane for another reason, and the recordings of matches that hang

## Method

Everything is as in [EXP-20261225-07](../EXP-20261225-07-stepping-back/plan.md): build 101.103.57257, the map, the lanes, the fights, the orders of the script, the setting that its trials chose, and the reader of the records. The batches name the same script files. **One thing differs: the AI of both players.**

**The AI:** `CanticleStill` in [ai/still](../../../ai/still) switches off that units answer an attack on another unit, the defence of the town, the spreading of soldiers and attacks by groups. The [public reference of these settings](https://airef.github.io/strategic-numbers/sn-index.html) says that units otherwise answer "by targeting the enemy unit that initiated the attack". That fits the order in each fight of EXP-20261225-07 that sent all five men at one archer. Whether these settings are enough is not known, so the trials come first.

**No mark for good steps:** in EXP-20261225-07 a small gain was a fail only when the script kept at least 90% of its shots. The same script kept 87% there, so such a fail would nearly always end as undecided here. This plan asks what this script gives, and not what the best one could. The kept shots and the time of the first hit are written down.

**The limit: 0 orders of the computer players to units in a match.** The runner counts the actions of kind 10 in the recording of each match, and stores the number as `computer_orders`. The batches set `most_computer_orders` to 0. Repeating such matches until one is quiet would choose the matches by what happened in them. So the first match with an order ends the experiment as undecided. The runner then plays no batch of it any more, and the reader says undecided whatever came after. A match whose recording is not whole does not count and is played again, because it cannot show a 0. The runner does not count the orders in a match that hung, so the results name each one. When more than one hangs, their recordings are kept by hand, as far as the game wrote them, and counted.

**Is a 0 worth anything?** The same count gives 770 to 899 in the matches of EXP-20261225-07, and 0 in the six of EXP-20261225-05, where nobody fights. It cannot see orders of a kind that is not known. So we also list all kinds of action in the recording of the trial, and one that EXP-20261225-05 does not have must be explained before we go on.

**Trials before it**, at speed 2, kept and not counted. Each has 25 fights in 440 game seconds. In the 8 matches of EXP-20261225-07 at speed 2 the first 440 seconds hold 243 to 273 orders.

Before them, the runner learns the picture of `CanticleStill` in the lobby.

1. `CanticleStill` at the difficulty Extreme. With 0 orders in all 25 fights, it is used.
2. Only when orders are left: the same at the difficulty Easiest. With 0 orders, all matches that count are played at Easiest: `speed-2.json` and `speed-8.json` are changed and committed before the first of them. The difficulty may change more than the orders, so the results then say it.
3. When orders are left in both, the experiment ends as undecided. Another kind of player needs a plan of its own.

The gain in the trials is not looked at. After them nothing changes.

**How sure 8 matches can be:** in EXP-20261225-07 the range was 0.43 to each side. With the same spread, a true gain of 2 passes in half of the tries, one of 2.5 in almost all, and one of 1.5 in almost none. With a true gain of 1.5 the main measure fails in about 66% of the tries and is undecided in 34%. Without the orders the spread may be another one.

**What the orders of the computer players did:** the gain of EXP-20261225-07 minus the gain here, at speed 2, with its 95% range (Welch). The first line that fits counts:

| Word | When |
|---|---|
| gone | The whole range of the gain here is below 1 |
| the same | The whole range of the difference lies between -1 and 1 |
| smaller | The difference is at least 1, and its whole range above 0 |
| larger | The difference is at most -1, and its whole range below 0 |
| unclear | Anything else |

The 1 is one soldier, an eighth of the squad, and is our own judgement. This does not decide between pass and fail. The results show the word and the outcome side by side, because a pass can also be "smaller". Simulated 8,000 times for each line, with the spread of EXP-20261225-07 in both:

| True gain here, against 4.36 there | Word |
|---|---|
| 4.36 | the same 91%, unclear 9% |
| 3.86 | the same 43%, unclear 54%, smaller 2% |
| 3.36 | the same 2%, unclear 48%, smaller 50% |
| 2.86 | smaller 97%, unclear 3% |
| 0.5 | gone 67%, smaller 33% |
| 0 | gone 100% |

The matches of the two experiments were not played in turns, so other things may differ too, such as the load of the computer.

**Lanes:** in EXP-20261225-07 the orders of the computer players sent units of 520 of the 1,280 fights at an enemy in another lane. Whether units leave their lane for another reason is not measured, and the results say so.

**Also written down, without a mark:** all other numbers of EXP-20261225-07, and the same comparison at speed 8.

**Speed 8** gets the same 8 matches and the same numbers, and does not decide.

**Does not count and is played again:** a hang, a match for which the runner noted another speed, or more than 1 of 20 fights at the end of a lane. The third one at a speed ends the experiment as undecided.

## What follows

- **Pass:** F-0037 gets a line under its rechecks, and its confidence may rise again as the [rules](../../../standards/findings.md) allow. A new finding says what the script gives when the recordings hold no orders of the computer players. It does not say "no orders", because the count sees only what is recorded.
- **Fail:** this script gives less than 2, and F-0037 is replaced. A script that loses fewer shots could give more. How much of the earlier gain the orders made is what the word above says.
- **Undecided:** F-0037 stays at `low`.
- In each case, tests with a script use the player that the trials found.

**Time on the game host:** as in EXP-20261225-07, about 11 minutes for a match at speed 2 and 3.5 at speed 8. Together 2 hours, and 10 minutes for the trials.

## Deviations
