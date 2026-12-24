# A sharper research question

The reasons are in the [review](README.md). What the owner decided stands [below](#what-the-owner-decided). The rest is a proposal.

## The question

> A computer player for Age of Empires II is a finished program that sees only what a player can see. How much of its strength does it keep in kinds of situation that were not used while it was made? And does it keep more when it plans from the declared rules and the scouted map than when its plan is fixed?

The older form asked whether such a player can "stay competent in situations it was never prepared for". That is a good short form, but not enough for a thesis:

- **It is partly answered.** For unseen maps the answer is yes (wang2020scc).
- **It cannot fail.** "Competent" has no limit, so every result fits.

**What would be new:** the loss for each factor, the reason for it, and the cost of exploiting the same player, in a full RTS game with fog. The review names the works that come close to each part.

## What the owner decided

- **No limit on actions.** 1,200 a minute is fine. The player sees only what a player can see: no map hack. No absurd control either, such as jittering each of 200 units. So we never write "what a human can do". The thesis reports the actions per minute, because a win may come from speed and not from a plan.
- **Hard to exploit means that you have to work for a win**, not that no trick exists. What counts as an exploit is in [the goal of the AI](../../ai/goal.md).
- **Fun is for the missions only.** An opponent there may be programmed for its mission and may be easy to exploit. It is not part of the thesis.
- **Normal maps come first, and nothing is held back by hand yet.** Everything that was not used in development stays unseen.

## What counts as unseen

We need a list of everything that was used while the player was made: maps, starting ages, resources, civilisations and modifiers. It will stand in `research/used-in-development.md`, and starts with the first development match. The match records name the map and the settings ([RUN-4](../../standards/experiments.md#run-4)), so most of the list can be counted from them.

- **A kind that was used once is no longer unseen**, also when it was only one quick try.
- A test names the version of the list that it was made with.
- Before a test, somebody other than the agent that tunes chooses the maps for it, and that agent cannot read them ([RES-5](../../standards/research.md#res-5)).

The risk: without a kind held back on purpose, development slowly uses up all of them. The list shows when only a few are left.

## The three questions of the thesis

Some words first:

- **Loss:** the win rate in seen situations minus the win rate in unseen ones.
- **Interval:** the range in which the true value probably lies. We use 95%.
- **Power:** the chance that a test shows a difference that is really there. We use 80%.
- **Seed:** the number from which the game makes its random choices. The same seed gives the same map.

### 1. How large is the loss, and on what?

- **Factors:** map kind, starting age, starting resources, civilisation, and modifiers that are given as data at the start.
- **Test:** four groups. Seen, new example (the same kind, a new map), new combination, and new value (such as islands, when no island was ever used). MegaRandom comes last, as everything at once.
- **Measure:** win rate against a fixed opponent, with an interval over maps. Also the worst tenth of the maps, and how often the player does nothing useful for a long time.
- **Baseline:** a simple player of ours with a fixed plan, against the same opponent on the same maps. A new situation can be harder for everybody, and the baseline shows how much.
- **Opponent:** one that our player beats in 60 to 80% of the seen games. At 100% a loss cannot show, as with SCC (wang2020scc).
- **Answered when:** each factor has a loss with an interval. The idea is wrong if the loss is about equal for our player and the baseline.

### 2. Does planning from the data cause it?

- **Test:** the same player in three versions. One gets the true rules and plans from them. One is told the normal rules, although they changed. One gets the true rules but keeps a fixed plan.
- **Measure:** the difference in loss between the versions, on the same maps and seeds.
- **Baseline:** the versions are each other's baseline. All three must be about equally strong in seen situations, or the comparison means little.
- **Answered when:** the interval of the difference leaves out zero, or is so narrow that a useful difference is ruled out. MirrorCraft (mirrorcraft2026) suggests that the gain may be small. That would be a result too.

### 3. What does it cost to exploit it, and what do repairs change?

- **Test:** freeze the player. Attackers get a fixed budget of games: scripts with known tricks, a search over their settings, a language model that writes a counter-player, and a person for a fixed number of evenings. Repair what they find. Then let **new** attackers try, who do not know the old tricks.
- **Measure:** games until the first trick that wins again and again, the best win rate within the budget, and whether a trick also works on another kind of map.
- **Baseline:** the same attackers against the version before the repairs, and against a version that got the same amount of work without seeing the attacks.
- **Answered when:** we know how much dearer a new trick is after the repairs. In Go this was measured: repairs made attacks harder and dearer, but never impossible (tseng2025). We ask it for a program that plans, on several kinds of map.

## For the missions, not for the thesis

- An opponent in a mission gets a written role, such as "guard this" or "raid, but do not finish the player".
- Check first from match data that it keeps the role. In one study, a player ignored its orders about attack and defence (command2026). Then ask the people who play.

## What it costs

The usual formula for two win rates, with 5% error and 80% power:

| What we want to show | Games for 20 points | Games for 10 points |
|---|---|---|
| The loss of one player on one factor (two groups) | about 180 | about 780 |
| The difference between the losses of two players on one factor (four groups) | about 800 | about 3,100 |
| The same for five factors, which share the seen games (12 groups) | about 2,350 | about 9,400 |
| Question 2: three versions, seen and unseen (six groups) | about 1,200 | about 4,700 |

Comparing all three versions of question 2 with each other needs a stricter test, because three tries give luck three chances. Then it is about 1,570 games instead of 1,200. The five factors would grow in the same way, to about 3,500.

**Games on one map are not independent.** A map that suits the player suits it every time. So we use many maps with few games on each, best one game for each version. If games on one map are alike by 0.1, on a scale from 0 to 1, then 5 games on each map need 1.4 times as many games in all. Our own first runs must show the real number.

**In hours.** The server was measured on 24 December 2026, at 8 times the normal speed: about 20 games an hour when a game lasts 20 minutes, and about 9 when it lasts 46.

| Games | Hours at 20 minutes a game | Hours at 46 minutes a game |
|---|---|---|
| 180 | 9 | 20 |
| 800 | 40 | 90 |
| 1,200 | 60 | 130 |
| 1,570 | 80 | 175 |
| 2,350 | 120 | 260 |
| 3,100 | 155 | 345 |

So differences of 20 points are possible for all five factors, in 5 to 11 days without a break. Differences of 10 points are possible for one or two factors. Playing the versions on the same maps and seeds lowers the number, and we can only measure by how much.

## Papers

- **First:** questions 1 and 2, for a conference such as IEEE CoG or AIIDE.
- **Second:** question 3.

## Still open

- **Who chooses the maps for a test?** It must not be the agent that tunes. Suggested: a script that draws them from a seed which the owner picks after the player is frozen.
