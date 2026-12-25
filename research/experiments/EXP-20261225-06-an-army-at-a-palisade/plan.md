# EXP-20261225-06: In AoE2 DE, does an army on an attack-move need help at a closed palisade, and is the order to attack one piece enough?

- Searched: wall, palisade, attack-move, stuck, closed, path, siege
- Found: [F-0014](../../findings/F-0014-attack-move-ignores-walls.md) says that melee units stand at a closed wall, but for Return of Rome, from one test map. That does not count for AoE2 DE ([FND-6](../../../standards/findings.md#fnd-6)).
- Attempt: 1
- Main measure: in how many of 40 rooms for each way at least one soldier is inside the palisade within 120 game seconds
- Pass: with the rule at least 36 of 40, and without it at most 4 of 40. Help is needed, and the rule is enough
- Fail: without the rule at least 36 of 40, so no help is needed, or with the rule at most 20 of 40, so the rule is not enough
- Undecided: anything else
- Stop: after 4 matches that count, 2 at speed 2 and 2 at speed 8, with 10 rooms for each way in every match
- Review: not yet passed. An independent agent read it on 2026-12-25, before any match. Three points block: the marks must hold at each speed, because 20 of 20 at speed 2 and 0 of 20 at speed 8 would now read as a rule that is not enough. The stance must be named. So must the kind of order and its target. Nothing has changed yet

## Method

Build 101.103.57257. A flat map of ours with separate rooms, the AI that does nothing on both sides, 200 game seconds. Both sides are Franks.

**A room:** a house of the enemy in a closed square of palisade, and 10 men-at-arms 12 tiles away. They get an attack-move to the house. No enemy soldiers. Neighbouring rooms swap which player attacks and which way is used. The five pairs of rooms differ in the direction (north, east, south, west, and a corner). Both ways get the same five, from both sides.

**The two ways:**

- **Without the rule:** the attack-move, and nothing else.
- **With the rule:** the same. When no soldier has moved by a tile or damaged anything for 5 seconds, all get the order to attack the closest piece of the palisade. When a piece falls, they get the attack-move again.

**Valid room:** the palisade is closed before the order. Before the matches that count, one soldier with a plain move to the house shows it, because he must not arrive. A room with a gap is left out, and more than 2 of them make the match void.

**What 40 rooms tell:** 36 of 40 fits a true rate from 76 to 97%, and 4 of 40 one from 3 to 24%. But the game may do the same thing in each room. Then 40 rooms say little more than the five directions and two speeds, and the results say so.

**Trials before it:** up to 5 matches, to make the rooms work and to set the 5 seconds. They are kept and do not count. After them nothing changes.

**Also written down, without a mark:** the time until the first soldier is inside, what the soldiers do meanwhile, and two extra rooms in each match: 10 archers without the rule, and a palisade with a gap of two tiles on the far side.

**Does not count and is played again:** a hang. The third one ends the experiment as undecided.

## What follows

- **Pass:** our AI watches each army order for progress, and this rule is its first answer. The rooms become its first saved situation.
- **Fail, no help needed:** the finding replaces F-0014 for AoE2 DE, and the watching can wait. The army of today's AIs then stops for another reason.
- **Fail, not enough:** the next question is what does open a palisade. Until then our AI has to go around, or do something else.

**Time on the game host:** about 1.5 minutes for a match at speed 8, and 2.5 at speed 2. Together 8 minutes, and up to 15 for the trials.

## Deviations
