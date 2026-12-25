# EXP-20261225-06: In AoE2 DE, do 10 men-at-arms on an attack-move need help at a closed palisade, and is the order to attack one piece enough?

- Searched: wall, palisade, attack-move, stuck, closed, path, siege
- Found: [F-0014](../../findings/F-0014-attack-move-ignores-walls.md) says that melee units stand at a closed wall, but for Return of Rome, from one test map. That does not count for AoE2 DE ([FND-6](../../../standards/findings.md#fnd-6)).
- Attempt: 1
- Main measure: for each speed, in how many of 20 rooms for each way at least one soldier is inside the palisade within 120 game seconds
- Pass: at each of the two speeds, with the rule at least 18 of 20, and without it at most 2 of 20. Help is needed, and the rule is enough
- Fail: at each of the two speeds without the rule at least 18 of 20, so no help is needed, or at each of them with the rule at most 10 of 20, so the rule is not enough
- Undecided: anything else, also when the two speeds disagree. They are never added up
- Stop: after 4 matches that count, 2 at speed 2 and 2 at speed 8, with 10 rooms for each way in every match
- Review: passed on the second look, 2026-12-25, before any match, by an independent agent that did not write the plan. The first look blocked it on three points. Changed: marks for each speed, never added up, the stance, an attack-move to the ground and a check that it is one, a mark for the palisade with a gap, 10 men-at-arms in the title, the difficulty, rooms that stay away from the town centres, and a start at second 60. Scripts, batches, reader and deviations were looked at on the same day by the same reviewer, before any match that counts, and it may be played. In the trials after the last change, soldiers got inside in 0 of 15 rooms without the rule and in 15 of 15 with it. So a pass is expected. The records of the trial with deaths show the cause: soldiers left for the room beside theirs, where the other player attacked a palisade of their own side. With one attacking player in a round there is nobody to fight. Set before the matches: a match in which a soldier dies does not count. The match also does not count when the runner noted another speed than the batch asks for. The reader does not know these two rules yet, and has to before it judges

## Method

Build 101.103.57257. A flat map of ours, the AI that does nothing on both sides, difficulty Extreme as in all matches of the runner so far, 400 game seconds. Both sides are Franks. The map is `flat.rms` of the runner, 120 by 120 tiles, with the town centres at 7, 7 and at 113, 7. There are 12 rooms of 30 by 32 tiles, 4 beside each other in 3 rows from y = 22 to 118. So everything is at least 15 tiles from a town centre. The first round starts at second 60, because the runner sets the speed after the start. Each match has two rounds, so 24 rooms: 10 for each way, and 4 with a gap.

**A room:** a closed square of palisade, 9 by 9 tiles, with a house of the enemy in it, and 10 men-at-arms. The middle of the squad is 12 tiles from the closest piece of the palisade. Square, way and squad together are about 24 tiles long and stand in the middle of the room, so they fit in its 30. No enemy soldiers. The ways and the attacking player change from room to room. Rooms differ in the direction (north, east, south, west, and a corner), and both ways get the same five, from both sides.

**Stance and order:** the men-at-arms are on the aggressive stance, as when a player trains them. They get one attack-move to the **ground** in the middle of the square, and not to the house, because an army marches to a place. The house stands beside it.

**The two ways:**

- **Without the rule:** this one order, and nothing else.
- **With the rule:** the same order. When no soldier has moved by a tile or damaged anything for 5 seconds, all get the order to attack the closest piece of the palisade. When a piece falls, they get the attack-move to the same ground again.

**Checks before the matches that count:**

- It is really an attack-move: with an enemy in the open beside the way, the soldiers stop and fight. With a plain move they walk past.
- The palisade is closed: one soldier with a plain move to the middle does not arrive.

In a match, the script looks at every piece before the order. A room with a missing piece is left out, and that match does not count, because the marks need all 20.

**The gap has its own mark.** 4 rooms in each match, 8 at each speed, have a gap of two tiles on the far side and no rule. The soldiers "go around" when they are inside in at least 7 of 8 at each speed, and "do not" at 1 of 8 or fewer at each speed. Anything else is open. 7 of 8 fits a true rate from 47 to 100%, so this is a hint and changes neither pass nor fail.

**What 20 rooms tell:** 18 of 20 fits a true rate from 68 to 99%, and 2 of 20 one from 1 to 32%. But the game may do the same thing in each room. Then 20 rooms say little more than the five directions, and the results say so.

**Trials before it:** up to 5 matches, for the checks above and to set the 5 seconds. They are kept and do not count. After them nothing changes.

**Also written down, without a mark:** the time until the first soldier is inside, and what the soldiers do meanwhile.

**Does not count and is played again:** a hang, or a palisade that was not closed. The third one ends the experiment as undecided.

## What follows

- **Pass:** our AI watches each army order for progress, and this rule is its first answer. The rooms become its first saved situation.
- **Fail, no help needed:** the finding is the one for AoE2 DE, beside F-0014 for Return of Rome, and the watching can wait. The army of today's AIs then stops for another reason.
- **Fail, not enough:** the next question is what does open a palisade. Until then our AI has to go around, or do something else.
- **The speeds disagree:** armies at walls are tested at speed 2 only, and we ask why.
- **The gap:** when they go around, our AI does not need to look for gaps by itself.

**Time on the game host:** about 2 minutes for a match at speed 8, and 4.5 at speed 2. Together 13 minutes, and up to 20 for the trials.

## Deviations

Before the matches that count:

- The attacking player changes from round to round, and not from room to room. In a trial with both players mixed, soldiers died in 4 of the 12 rooms, though no room had enemy soldiers. In the two trials after the change, none died in 36 rooms. We think that soldiers left to defend the palisades of their own side, but we did not check it. Each way still meets each direction from both sides.
- Four of the five trials were played: three at speed 8, of which the first broke off with a mistake in the script, and one at speed 2. The 5 seconds stayed as they were.

During the matches that count:

- The computer was shared, as in EXP-20261225-05. The load average over one minute was 12 to 33 on 12 cores. No match was repeated for it.

Found after the results were accepted:

- The computer players gave orders of their own in 3 of the 96 rooms, 113 in match 2 at speed 2 and 63 in match 1 at speed 8 ([F-0041](../../findings/F-0041-a-computer-player-orders-units-of-a-test.md)). In each of these rooms a soldier had been inside for 6 seconds or more. So what the marks count is not touched, and no finding changes.
- Correction to the line above: a soldier had been inside for 12, 18 and 24 seconds in these rooms when the first of the orders came, not "6 seconds or more".
