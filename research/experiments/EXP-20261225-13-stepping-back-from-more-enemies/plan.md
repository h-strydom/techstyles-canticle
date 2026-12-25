# EXP-20261225-13: In AoE2 DE at speed 8, does stepping back also save archers against eight men-at-arms, when the standing archers choose their targets in the same way?

- Searched: stepping back, kiting, archers saved, men-at-arms, scouts, target, speed 8
- Found: [F-0022](../../findings/F-0022-stepping-back-does-not-help-archers.md) saw 0.0 archers saved against eight men-at-arms at speed 8. [F-0037](../../findings/F-0037-stepping-back-helps-archers-against-men-at-arms.md) saw 2.5 saved against five. The number of enemies and the script were different. In the newer test the two ways also chose their targets differently, so neither says what the steps alone give
- Attempt: 1. The two findings above asked other questions
- Main measure: archers alive at the end of a fight against 8 men-at-arms at speed 8, stepping back minus standing with the same choice of target, as the average over 8 matches with its 95% range (t, from one difference for each match)
- Pass: the average is at least 0.5, and the range leaves out 0. Then neither the number of enemies nor the speed explains F-0022
- Fail: the whole range is below 0.5. Then our script does not save archers against eight either, and the number of enemies is enough to explain the difference
- Undecided: anything else, or not all 8 matches at speed 8 count
- Stop: after 16 matches that count, 8 at speed 8 and 8 at speed 2
- Review: not yet

## Method

Build 101.103.57257. The map, the lanes, the AI that does nothing, the difficulty, the length of 1280 game seconds, the units' orders and the end of a fight are those of [EXP-20261225-07](../EXP-20261225-07-stepping-back/plan.md). The setting for stepping back is the one its trials chose: walk 600 ms after the start of a shot, shoot again after 1850 ms. Nothing is tuned again.

**Three ways to lead 8 archers:**

| | Way | Target |
|---|---|---|
| A | standing, as in EXP-20261225-07 | the closest enemy, kept until it is dead |
| B | standing | the closest enemy, chosen again at each shot |
| C | stepping back | the closest enemy, chosen again at each shot |

B gets its order to shoot at the same moment of each reload as C, and no order to walk. So B and C differ only in the steps, and A and B only in the choice of target.

**Eight kinds of fight**, each 10 times in a match: 5 men-at-arms with A, B and C, 8 men-at-arms with A, B and C, and 8 scouts with B and C. A match has 5 lanes with 16 fights each. Every lane plays each kind twice, once from each side, in an order that moves on by one from lane to lane.

**How sure 8 matches can be:** in EXP-20261225-07 the number of archers left moved by about 1.1 from fight to fight (standard deviation), in both ways and at both speeds. With 10 fights for each kind in a match, the range is then about 0.4 to each side. With a true gain of 0 the whole range is nearly always below 0.5, and a true gain of 1 nearly always passes. Between 0.3 and 0.7 it is open. Against eight, standing archers will often all die, and then the number moves less.

**Why 0.5:** half an archer in a fight is a sixteenth of the squad. Less would not matter in a match. This is our own judgement.

**Why speed 8 decides:** the two findings disagree there. Speed 2 gets the same 8 matches and the same numbers, and shows whether an answer at speed 8 holds for the slower game.

**Also written down, without a mark**, all with their ranges, at both speeds:

- the men killed and the archers left for each of the eight kinds
- C minus B against 5 men-at-arms: what the steps alone gave in F-0037
- B minus A against 5 and against 8: what the choice of target gave
- C minus B against 8 scouts, beside the numbers of F-0022: 1.3 more archers saved and 1.9 fewer scouts killed
- fights stopped after 60 seconds with both sides alive, squads at the end of their lane, kept shots, and the time between two runs of the rule

These are many comparisons, so one range that leaves out 0 by itself is only a hint.

**What this cannot settle:** the old fights were of another kind. Its table has 12.6 spearmen killed where 8 are named, and standing archers that killed 7.2 of 8 men-at-arms. In our trial at speed 8 they killed 1.0 of 8. So the old drill probably sent new enemies or gave the archers help. Its raw tables are not in this repository. If they can be found, reading them comes first, because that costs no match. After a pass, the old drill and its script stay as the possible reasons, and this plan does not tell them apart.

**Must be built first, and be reviewed with its tests:** the script of EXP-20261225-07 as a copy with the way B, scouts, and the eight kinds in turn. The reader has to split fights by enemy and way, and gets invented records that fail each mark.

**Trials before it:** at most 3 matches, only to see that the script and the reader work, and that B loses no shot against A. They are kept and do not count. After them nothing changes.

**Does not count and is played again:** a hang, a match for which the runner noted another speed, or one in which more than 1 of 20 fights ended at the end of a lane. Scouts are fast, so that number is counted without them. The third one at a speed ends the experiment as undecided.

## What follows

- **Pass:** F-0037 gets a new finding beside it that also holds for eight, and F-0022 keeps its limits.
- **Fail:** the skill depends on the numbers. Our AI steps back only when it has more archers than there are enemies close by, and the next question is where that border lies.
- **Scouts:** when stepping back costs kills there too, our AI stands against riders.

**Time on the game host:** about 3.5 minutes for a match at speed 8, and 11.5 at speed 2. Together 2 hours, and up to half an hour for the trials.

## Deviations
