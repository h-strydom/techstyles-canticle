# EXP-20261225-07: In AoE2 DE, do archers win more against men-at-arms when a script steps them back between shots as well as it can?

- Searched: stepping back, kiting, archers, reload, men-at-arms, speed
- Found: [F-0022](../../findings/F-0022-stepping-back-does-not-help-archers.md) tested one AI script at speed 8. With ten maps it could only have seen a gain of about 4 kills, and the script may have acted too seldom. So it does not say what the skill is worth.
- Attempt: 1. The old project tried it once, with other tools
- Main measure: men-at-arms killed minus archers lost in a fight, stepping back minus standing, at speed 2, as the average over 8 matches with its 95% range (t, from one difference for each match)
- Pass: the average is at least 2, and the range leaves out 0
- Fail: the whole range is below 2, and the script stepped back well: both marks for that below are reached at speed 2
- Undecided: anything else, also a range below 2 when the script did not step back well, or not all 8 matches at speed 2 count
- Stop: after 16 matches that count, 8 at speed 2 and 8 at speed 8
- Review: passed on the third look, 2026-12-25, before any match, by an independent agent that did not write the plan, on condition of three changes, which were made as asked: reloads with a death are left out of the mark for kept shots, the targets are named, and the standing fights with a whole reload are counted in trial 1. The first two looks changed the length of the lanes and their end, stance and repeated orders, the difficulty, the calculation, and left out the first volley. Scripts, batches, reader and deviations were looked at on the same day by the same reviewer, before any match that counts, and it may be played. The reviewer calculated the trials again with a program of its own, and got the same numbers. The chosen setting gained 4.6 in them, so a pass is expected, and a pass does not need the mark for kept shots. Against all 80 standing fights of trial 1, and not only the 13 against 5 men, the setting keeps 87% and not 90%. So a gain below 2 would most likely end undecided, and not as a fail. Counting the first hit from the first damage is accepted. Set before the matches: a match does not count when the runner noted another speed than the batch asks for. The reader does not know this rule yet, and has to before it judges

## Method

Build 101.103.57257. A flat map of ours, the AI that does nothing on both sides, difficulty Extreme as in all matches of the runner so far, 1280 game seconds. Both sides are Franks, who have no bonus for these units.

**The numbers of the units:** archer and man-at-arms both walk 0.96 tiles a second and strike every 2 seconds. The archer has a range of 4, and stands 0.35 seconds before the arrow leaves. The [public data of the tech tree](https://github.com/SiegeEngineers/aoe2techtree) (state of 2026-10-27) says so. Our old copy of the game data has the same speed, range and reload, and the delay as 15 frames. The script writes what our build says at the start of each match. If speed, range or reload differ, we stop and calculate again.

**The place:** stepping back moves the squad by up to about 1.5 tiles in each 2 seconds, so up to 45 tiles in a minute. The map is `flat.rms` of the runner, 120 by 120 tiles, with the town centres at 7, 7 and at 113, 7. So there are 5 lanes beside each other from y = 22 to 107, each 17 tiles wide and 110 long, from x = 5 to 115. They are at least 15 tiles from the town centres. The first fight starts at second 60, because the runner sets the speed after the start. The archers start near the middle and always walk along the lane, towards the end that is further away. That is at least 50 tiles.

**The end of a lane:** a squad within 3 tiles of it stops stepping back and stands. The fight counts. When this happens in more than 1 of 20 fights of a match, the match does not count.

**A fight:** 8 archers against men-at-arms who start 8 tiles away. It ends when one side is dead or after 60 seconds. After 75 seconds the lane is emptied and the next fight begins. That gives 16 fights in each lane, 80 in a match, 40 for each way. The ways and the sides change from fight to fight and from lane to lane.

**Stance and orders:**

| | Stance | Orders |
|---|---|---|
| Men-at-arms | aggressive | Attack the closest archer. Looked at every second, and given again only when the target is dead or another archer is closer by more than a tile |
| Archers, standing | stand ground | Shoot at the closest enemy. Given again only when the target is dead |
| Archers, stepping back | stand ground | In each reload one order to walk, and one to shoot at the closest enemy |

Each archer has a target of his own, the enemy closest to him, and not one target for the squad. That is the same for both ways.

An order that is repeated too often may stop a blow or a shot. That is why nobody gets one without a reason.

**Stepping back:** after the arrow has left, the whole squad walks away from the closest enemy. It turns in time to shoot again when the reload is over. When no enemy is within 6 tiles, it stands. The squad moves as one, because the goal rules out absurd control of single units.

The script gives the orders in the game and does not wait for a program outside. So this is what the skill can give, not what our AI can do.

**Did it step back well?** Without this, a fail could mean a clumsy script again, as in F-0022. Over the 8 matches at speed 2, both must hold:

- **It kept its shots:** the damage for each archer and second is at least 90% of that of the standing archers. For both ways the time begins 1 second after the first damage, so the first volley is left out. It lasts as many whole reloads of 2 seconds as fit before the first hit on an archer. So a squad that loses no shot has exactly one volley in each 2 seconds, however long the time is. For both ways, a reload in which a man-at-arms dies is left out, because arrows on a dying man are wasted and show as less damage. A fight in which no whole reload is left does not count for this mark. The script can read damage, and not shots.

  The author and the reviewer each calculated this, with 80% of the arrows hitting. A squad that loses no shot reaches 96 to 104% over all fights, and 92 to 109% over the 80 fights of a setting in the trials, so it passes. A squad that shoots only every 2.2 seconds reaches 85 to 89% on average, and one that loses 15% of its shots 80 to 86%.
- **It gained distance:** the first hit on an archer comes at least 4 seconds later than for the standing ones, as the middle of all fights. Standing archers are reached about 4 seconds after the first shot. Good stepping back should take two or three times as long, because the squad only stops to shoot.

Both numbers are our own judgement.

**Trials before it**, at speed 2, kept and not counted:

1. Standing only, with 5 to 10 men-at-arms, until the archers win between 30 and 70% of the fights. The old fight against spearmen could show nothing, because the archers always won. At most 3 matches. They also count how many standing fights have a whole reload for the mark of kept shots, because it may just fit. If fewer than half have one, the time of that mark begins earlier for both ways, and this is set before the settings are tried.
2. Up to 5 settings of when to walk and when to turn. All of them play in each of 5 matches, so each gets 80 fights. The one with the best main measure among those that step back well is used. The difference between two settings is still uncertain by about 2 to each side, so this finds a good one and not surely the best. The matches that count are new, so a lucky choice does not make the result look better.
3. When no setting steps back well, the experiment ends here as undecided, and the 16 matches are not played.

After that nothing changes.

**How sure 8 matches can be:** in the old fights the main measure moved by 6.6 from map to map (standard deviation). With 40 fights for each way in a match, the range is then about 1.2 to each side.

| True gain | Pass | Below 2 | Undecided |
|---|---|---|---|
| 0 | 0% | 91% | 9% |
| 1 | 3% | 38% | 59% |
| 2 | 50% | 3% | 47% |
| 3 | 97% | 0% | 3% |

"Below 2" is a fail only when the script stepped back well. This is a calculation (20,000 simulated experiments for each line) with fights that do not influence each other. A gain of 2 is a quarter of the squad. Less is not worth quick control in the first version. That is our own judgement.

**Speed 8** gets the same 8 matches and the same numbers, and does not decide. It shows whether this skill can be tested at speed 8 when a script leads it. In trials a script ran only every 130 game milliseconds there, against 33 at speed 2, and a unit moved two runs after its order.

**Also written down:** fights won, how often a squad reached the end of its lane, and the time between two runs of the rule.

**Does not count and is played again:** a hang, or too many fights at the end of a lane. The third one at a speed ends the experiment as undecided.

## What follows

- **Pass:** the skill is real. It comes into the first version if [EXP-20261225-05](../EXP-20261225-05-orders-from-outside-the-game/plan.md) shows that orders from outside are quick enough. Then the second question: the same fights with our AI, the earlier saved situations, and whole matches.
- **Fail:** against men-at-arms in the open, even good stepping back gives less than 2. The first version does without it. This says nothing about slower enemies, better archers or fights beside a wall.
- **Undecided:** the skill waits. A second attempt needs a new plan, with more matches or a better script.

**Time on the game host:** about 11 minutes for a match at speed 2, and 3.5 at speed 8. Together 2 hours, and up to 1.5 hours for the trials.

## Deviations

Before the matches that count:

- Trial 1 was one match at speed 2, after one at speed 8 to see that the script runs. At speed 2 the standing archers won 8 of 13 fights against 5 men-at-arms, and none against 6 or more. At speed 8 they won 13 of 13 against 5. So the number is 5, and at speed 8 it may be too easy.
- Trial 2 chose setting 2: walk 600 ms after the start of a shot, shoot again after 1850 ms. **It reaches the mark for kept shots only just**, with 90.03%. The standing side of that number is only 13 fights with one reload each. When we draw the fights again by chance, the 95% range is 85 to 95%, and half of the draws miss the mark. So "stepped back well" may fail in the matches that count. That matters only when the gain is below 2, and the result is then undecided and not a fail.
- One short match at speed 8 with the script of the matches that count was played after the trials, to see that it runs. It showed 10 fights, of both ways. Nothing was changed after it.
- The plan does not say from when "the first hit comes later" counts. The reader counts from the first damage on a man-at-arms.

During the matches that count:

- The computer was shared, as in EXP-20261225-05. During the matches at speed 2 the load average over one minute was 4 to 32 on 12 cores, 14 on average. No match was repeated for it.

Found after the results were accepted:

- **The computer players gave orders too.** The method says that the AI on both sides does nothing, and that the script gives the orders. The recordings of all 16 matches hold 770 to 899 orders of the computer players to the units of the fights: about one for each archer in a fight, and one that sends all five men-at-arms at one archer around the first damage ([F-0041](../../findings/F-0041-a-computer-player-orders-units-of-a-test.md)). So the men did not always go for the closest archer. The numbers in the results stand, because they were measured. What they measure is the script and these orders together, and nobody knows how far the orders moved the gain. F-0037 therefore goes down to `low`, and the fights are to be played again without them.
- Some of these orders sent a man-at-arms at an archer in another lane. That touched units of 520 of the 1,280 fights, so the lanes were not as separate as the method says.
