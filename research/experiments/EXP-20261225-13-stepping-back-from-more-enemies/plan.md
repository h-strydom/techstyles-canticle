# EXP-20261225-13: In AoE2 DE, do the steps alone help archers, against five and against eight men-at-arms, when the standing archers choose their targets in the same way?

- Searched: stepping back, kiting, archers, men-at-arms, target, reload, speed
- Found: [F-0037](../../findings/F-0037-stepping-back-helps-archers-against-men-at-arms.md) saw a gain of 4.36 against five. But its standing archers kept a target until it was dead, and those that stepped back chose the closest one at each shot, so it does not say what the steps alone give. It says nothing about eight. [F-0022](../../findings/F-0022-stepping-back-does-not-help-archers.md) is about another kind of fight, see below
- Attempt: 1. The two findings above asked other questions
- Main measure: men-at-arms killed minus archers lost in a fight at speed 2, stepping back minus standing with the same choice of target, against 5 and against 8 by themselves, each as the average over 8 matches with its 95% range (t, from one difference for each match)
- Pass: against 5 and against 8, the average is at least 1 and the range leaves out 0
- Fail: against 5, the whole range is below 1. Then the choice of target, and not the steps, gave most of the gain in F-0037
- Undecided: anything else, also when only one of the two numbers of enemies passes, when the way B loses shots (see below), when a computer player gives an order, or when not all 8 matches at speed 2 count
- Stop: after 16 matches that count, 8 at speed 2 and 8 at speed 8
- Review: passed on 2026-12-26, before any match, by an independent agent that did not write the plan, together with the script, the reader and its tests, on condition of changes that were made as asked: the last trial is a whole match, the reader refuses a match in which C hardly walked, A or B walked, or a side, direction, lane or round is not as planned, and five points of this text. It may be played after EXP-20261225-14

## Method

Build 101.103.57257. The map, the lanes, the length of 1280 game seconds, the orders of the men-at-arms and the end of a fight are those of [EXP-20261225-07](../EXP-20261225-07-stepping-back/plan.md). The setting for stepping back is the one its trials chose: walk 600 ms after the start of a shot, shoot again after 1850 ms. Nothing is tuned again.

**The players and their orders:** the AI and the difficulty are those with which the trials of [EXP-20261225-14](../EXP-20261225-14-stepping-back-without-other-orders/plan.md) counted 0 orders of the computer players to units. In EXP-20261225-07 there were about ten in each fight ([F-0041](../../findings/F-0041-a-computer-player-orders-units-of-a-test.md)). When no trial there reaches 0, this experiment does not start. The limit here is 0 orders in a match too, counted by the runner in each recording, with `most_computer_orders` in the batches. The first match with one ends the experiment as undecided, and is not played again.

**Three ways to lead 8 archers:**

| | Way | Target |
|---|---|---|
| A | standing, as in EXP-20261225-07 | the closest enemy, kept until it is dead |
| B | standing | the closest enemy, chosen again at each shot |
| C | stepping back | the closest enemy, chosen again at each shot |

B gets its order to shoot at the same moment of each reload as C, and no order to walk. So B and C differ only in the steps. A and B differ in the choice of target, and in one more thing: when a target dies, A gets a new one at once, and B only at its next shot. So B minus A stands beside the verdict in the results.

**Did they do that?** The script counts the orders to walk in each fight. The reader refuses a match in which A or B got one, or in which more than 1 of the 16 fights of C against 5, or against 8, has fewer than 3. In EXP-20261225-07 each fight had 12 to 19. It also refuses one in which a kind is not played 4 times for each side and direction, or a lane has two fights in one round.

**Five kinds of fight:** 5 men-at-arms with A, B and C, and 8 men-at-arms with B and C. A match has 16 rounds in 5 lanes. In each round every lane has another kind, and the kinds move on by one lane from round to round. The players swap sides after each round. So each kind is played 16 times in a match, 8 times from each side.

**B must not lose shots:** an order at each shot could stop the bow. Then B would be weaker than archers that simply stand, and the steps would look better than they are. The damage in whole reloads, calculated as in EXP-20261225-07, must be at least 95% of that of A. In the 320 standing fights there it was 18.9 with a standard deviation of 2.0. So with the 128 fights for each way in 8 matches, a B that loses nothing falls below 95% in far less than 1 of 100 tries.

- In the trials: when B is below 95%, its timing (`cChooseAgain`, and nothing else) is changed in both files and tried again. Then B and C no longer shoot at the same moment, and the results name that beside the verdict. When no trial match is left and it is still below, the experiment ends here as undecided, and no match that counts is played.
- In the 8 matches at speed 2: when B is below 95%, the result is undecided, whatever the gain is.

**Why killed minus lost:** against 8, the standing archers of our trials killed 0 or 1 in 26 of 28 fights and 2 in the other two, and all died in each. The number of archers saved cannot fall below that, and it would give 0 to a squad that kills six and then dies. Killed minus lost sees that squad.

**How sure 8 matches can be:** simulated 20,000 times for each line, with 16 fights for each kind, a standard deviation of 1.9 to 2.5 from fight to fight, and 0.35 more from match to match. In EXP-20261225-07 it was 1.2 to 1.8 from fight to fight, and the matches differed by a little more than their fights explain. For stepping back from 8 nothing was measured, so 2.5 is a guess.

| True gain | Reaches its mark | Whole range below 1 |
|---|---|---|
| 0 | 0% | 72 to 89% |
| 0.5 | 3 to 6% | 25 to 36% |
| 1 | 48 to 50% | 3% |
| 1.5 | 92 to 97% | 0% |
| 2 | 100% | 0% |

A pass needs both numbers of enemies, so it is less likely than each line says. With a true gain near 1 the answer is a coin flip.

**Why 1:** one soldier in a fight of 8 archers is an eighth of the squad. Less is not worth quick control. EXP-20261225-07 asked for 2, for the steps and the choice of target together. Both are our own judgement.

**Why speed 2 decides:** it is the closest to how a person plays. Speed 8 gets the same 8 matches and the same numbers, and shows whether tests of this skill can be played faster.

**Also written down, without a mark**, with their ranges, at both speeds: the men killed and the archers left for each kind, B minus A against 5 (what the choice of target gives), fights won, fights stopped after 60 seconds with both sides alive, squads at the end of their lane, the kept shots of C, the units outside of their lane, and the time between two runs of the rule. These are many comparisons, so one range that leaves out 0 is only a hint.

**What this says about F-0022:** nothing, and it does not try to. We read its page and its table again, and the hash of the table is the one in the finding. There a whole AI played another whole AI, with villagers, town centres and new soldiers. In one match up to 13 men-at-arms and up to 11 archers fell, though the drill began with 8 of each. Over ten maps the archers saved were 0.0, with a range from -1.4 to +1.4, and killed minus lost was 0.6 higher with stepping back, from -3.1 to +4.3 (our calculation from the table). So a gain of 1 in a lane does not contradict it.

**Units that leave their lane:** in EXP-20261225-07 orders of the computer players sent units into other lanes. Here the script looks five times a second whether a unit is outside of its own lane, 17 tiles wide and 110 long. For each unit that was, it writes down the fight, when it first left, for how long it was outside, and how far. The reader counts them for each kind of fight. This has no mark, and a fight with such a unit counts. If it happens in more fights of one way than of another, the results say so.

**Built, and to be reviewed with its tests:** the script [steps.xs](steps.xs), a copy of the one of EXP-20261225-07 with the way B, the five kinds of fight and the notes about lanes. [count.xs](count.xs) or [trial-choosing.xs](trial-choosing.xs) stands before it. The reader is `uv run first-tests steps`. It splits the fights by number of enemies and way, refuses a match without the kinds above, and says undecided when a match has no count of the orders of the computer players. Its tests hold invented records that fail each mark and the 95%. The script has not run in the game yet. The batches are written when EXP-20261225-14 has found the players.

**Trials before it** (each is judged alone): at most 3 matches at speed 2 with only A and B against 5, 40 fights for each way in a match, for the 95%. With 40 fights for each way, a B that loses nothing falls below 95% in 1 to 2 of 100 tries. That would only cost a trial. Then one whole match at speed 8 with `count.xs`, to see that the script runs and that the reader can read it. That one also shows whether the notes about lanes slow the rule down: the middle of the time between two runs was 128 to 136 ms at speed 8 in EXP-20261225-07. They are kept and do not count. After them nothing changes.

**Does not count and is played again:** a hang, a match for which the runner noted another speed, or one in which more than 1 of 20 fights ended at the end of a lane. The third one at a speed ends the experiment as undecided.

## What follows

- **Pass:** the steps are a skill of their own, also against more enemies than five. The next question is whether they help in the middle of a whole game, where F-0022 saw nothing.
- **Fail:** our AI gets the choice of target first, because it needs no quick control.
- **Only against five:** the steps help there, and against eight it is not shown. Where the border lies is a question for another plan. This one says nothing about numbers in between, or about a rule for when to step back.

**Time on the game host:** about 11.5 minutes for a match at speed 2 and 3.5 at speed 8. Together 2 hours, and 40 minutes for the trials.

## Deviations
