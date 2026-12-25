# EXP-20261225-07: In AoE2 DE, do archers win more against men-at-arms when a script steps them back between shots as well as it can?

- Searched: stepping back, kiting, archers, reload, men-at-arms, speed
- Found: [F-0022](../../findings/F-0022-stepping-back-does-not-help-archers.md) tested one AI script at speed 8. With ten maps it could only have seen a gain of about 4 kills, and the script may have acted too seldom. So it does not say what the skill is worth.
- Attempt: 1. The old project tried it once, with other tools
- Main measure: men-at-arms killed minus archers lost in a fight, stepping back minus standing, at speed 2, as the average over 8 matches with its 95% range (t, from one difference for each match)
- Pass: the average is at least 2, and the range leaves out 0
- Fail: the whole range is below 2
- Undecided: anything else, or not all 8 matches at speed 2 count
- Stop: after 16 matches that count, 8 at speed 2 and 8 at speed 8
- Review: not yet passed. An independent agent read it on 2026-12-25, before any match. Three points block: the size of a room and what the squad does at its edge, a check that the script stepped back well before a fail counts, and the stance and how often each side gets its order again. Nothing has changed yet

## Method

Build 101.103.57257. A flat map of ours with 12 separate rooms, the AI that does nothing on both sides, 640 game seconds. Both sides are Franks, who have no bonus for these units.

**A fight:** 8 archers against men-at-arms who start 8 tiles away and always get the order to attack the closest archer. It ends when one side is dead or after 60 seconds. After 75 seconds the room is emptied and the next fight begins. That gives 8 fights in each room, 96 in a match, 48 for each way. The ways and the sides change from fight to fight and from room to room.

**The two ways:**

- **Standing:** the archers shoot at the closest enemy until the end.
- **Stepping back:** the same target. After the shot has left, the whole squad walks away from the closest enemy. It turns in time to shoot again when the reload is over. When no enemy is within reach of hitting soon, it stands. The squad moves as one, because the goal rules out absurd control of single units.

The script gives the orders in the game and does not wait for a program outside. So this is what the skill can give, not what our AI can do.

**Trials before it**, at speed 2, kept and not counted:

1. Standing only, with 5 to 10 men-at-arms, until the archers win between 30 and 70% of the fights. The old fight against spearmen could show nothing, because the archers always won. At most 3 matches.
2. Up to 5 settings of when to walk and when to turn, one match each. The best one is used. After that nothing changes.

**How sure 8 matches can be:** in the old fights the main measure moved by 6.6 from map to map (standard deviation). With 48 fights for each way in a match, the range is then about 1.1 to each side.

| True gain | Pass | Fail | Undecided |
|---|---|---|---|
| 0 | 0% | 95% | 5% |
| 1 | 2% | 45% | 53% |
| 2 | 50% | 3% | 47% |
| 3 | 98% | 0% | 2% |

This is a calculation (4,000 simulated experiments for each line) with fights that do not influence each other. If the gain also differs from match to match by 1, a true 3 passes in 95%. A gain of 2 is a quarter of the squad. Less is not worth quick control in the first version. That is our own judgement.

**Speed 8** gets the same 8 matches and the same numbers, and does not decide. It shows whether this skill can be tested at speed 8 from now on.

**Also written down:** fights won, the shots of each way, the runs of the rule in a game second, and the speed, range and reload of both units as the script reads them.

**Does not count and is played again:** a hang. The third one at a speed ends the experiment as undecided.

## What follows

- **Pass:** the skill is real. It comes into the first version if [EXP-20261225-05](../EXP-20261225-05-orders-from-outside-the-game/plan.md) shows that orders are quick enough. Then the second question: the same fights with our AI, the earlier saved situations, and whole matches.
- **Fail:** against men-at-arms in the open, even good stepping back gives less than 2. The first version does without it. This says nothing about slower enemies, better archers or fights beside a wall.
- **Undecided:** the skill waits. A second attempt needs a new plan with more matches.

**Time on the game host:** about 6 minutes for a match at speed 2, and just over 2 at speed 8. Together 70 minutes, and up to 50 for the trials.

## Deviations
