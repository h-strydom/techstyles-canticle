# EXP-20261225-14: In AoE2 DE, do archers win more against men-at-arms when a script steps them back, and the computer players give no orders?

- Searched: stepping back, kiting, archers, men-at-arms, orders of the computer player, strategic numbers
- Found: [F-0037](../../findings/F-0037-stepping-back-helps-archers-against-men-at-arms.md) saw a gain of 4.36. [F-0041](../../findings/F-0041-a-computer-player-orders-units-of-a-test.md) says that the computer players also gave orders in those fights, about ten in each, so the gain belongs to the script and these orders together
- Attempt: 2. The first was [EXP-20261225-07](../EXP-20261225-07-stepping-back/plan.md)
- Main measure: men-at-arms killed minus archers lost in a fight, stepping back minus standing, at speed 2, as the average over 8 matches with its 95% range (t, from one difference for each match)
- Pass: the average is at least 2, and the range leaves out 0
- Fail: the whole range is below 2, and the script stepped back well: both marks for that in EXP-20261225-07 are reached at speed 2
- Undecided: anything else, also when no trial reaches 0 orders of the computer players, or when not all 8 matches at speed 2 count
- Stop: after 16 matches that count, 8 at speed 2 and 8 at speed 8, or after the first match with an order of the computer players
- Review: not yet

## Method

Everything is as in [EXP-20261225-07](../EXP-20261225-07-stepping-back/plan.md): build 101.103.57257, the map, the lanes, the fights, the orders of the script, the setting that its trials chose, the marks, and the reader of the records. The batches name the same script files. **One thing differs: the AI of both players.**

**The AI:** `CanticleStill` in [ai/still](../../../ai/still) switches off that units answer an attack on another unit, the defence of the town, the spreading of soldiers and attacks by groups. The [public reference of these settings](https://airef.github.io/strategic-numbers/sn-index.html) says that units otherwise answer "by targeting the enemy unit that initiated the attack". That fits the order in each fight of EXP-20261225-07 that sent all five men at one archer. Whether these settings are enough is not known, so the trials come first.

**The limit: 0 orders of the computer players to units in a match.** The runner counts the actions of kind 10 in the recording of each match, and stores the number as `computer_orders`. The batches set `most_computer_orders` to 0. A match with one or more, or without a recording, does not count. Repeating such matches until one is quiet would choose the matches by what happened in them. So the first match with an order ends the experiment as undecided, and is not played again.

**Is a 0 worth anything?** The same count gives 770 to 899 in the matches of EXP-20261225-07, and 0 in the six of EXP-20261225-05, where nobody fights. It cannot see orders of a kind that is not known. So we also list all kinds of action in the recording of the trial, and one that EXP-20261225-05 does not have must be explained before we go on.

**Trials before it**, at speed 2, kept and not counted. Each has 25 fights in 440 game seconds. In the 8 matches of EXP-20261225-07 at speed 2 the first 440 seconds hold 243 to 273 orders.

1. `CanticleStill` at the difficulty Extreme. With 0 orders in all 25 fights, it is used.
2. Only when orders are left: the same at the difficulty Easiest. With 0 orders, all matches that count are played at Easiest. The difficulty may change more than the orders, so the results then say it.
3. When orders are left in both, the experiment ends as undecided. Another kind of player needs a plan of its own.

The gain in the trials is not looked at. After them nothing changes.

**How sure 8 matches can be:** in EXP-20261225-07 the range was 0.43 to each side. With the same spread, a true gain of 2 passes in half of the tries, one of 2.5 in almost all, and one of 1.5 in almost none. Without the orders the spread may be another one.

**Also written down, without a mark:** all numbers of EXP-20261225-07, and the gain there minus the gain here with its 95% range (Welch), at both speeds. That says how far the orders of the computer players moved the gain. The matches of the two experiments were not played in turns, so other things may differ too, such as the load of the computer.

**Speed 8** gets the same 8 matches and the same numbers, and does not decide.

**Does not count and is played again:** a hang, a match for which the runner noted another speed, or more than 1 of 20 fights at the end of a lane. The third one at a speed ends the experiment as undecided.

## What follows

- **Pass:** F-0037 gets a line under its rechecks, and its confidence may rise again as the [rules](../../../standards/findings.md) allow. A new finding says what a script alone gives.
- **Fail:** the orders of the computer players made a good part of the gain. F-0037 is replaced.
- **Undecided:** F-0037 stays at `low`.
- In each case, tests with a script use the player that the trials found.

**Time on the game host:** as in EXP-20261225-07, about 11 minutes for a match at speed 2 and 3.5 at speed 8. Together 2 hours, and 10 minutes for the trials.

## Deviations
