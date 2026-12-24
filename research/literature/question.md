# A sharper research question

A proposal for the owner. Nothing here is decided. The reasons are in the [review](README.md).

## The present question

> Can a computer player, limited to what a human can see and do, stay competent in situations it was never prepared for?

- **It is partly answered.** For unseen maps the answer is yes (wang2020scc).
- **It cannot fail.** "Competent" and "never prepared for" have no limit, so every result fits.
- **It is too wide.** With fun in missions it is three theses.

It stays a good sentence for the front page. The thesis needs one that can come out wrong.

## The proposal

> A computer player for Age of Empires II is a finished program that sees only what a player can see. How much of its strength does it keep in kinds of situation that were held back while it was made? And does it keep more when it plans from the declared rules and the scouted map than when its plan is fixed?

**What would be new:** the loss for each factor, the reason for it, and the cost of exploiting the same player, in a full RTS game with fog.

### 1. How large is the loss, and on what?

- **Factors:** map kind, starting age, starting resources, civilisation, and modifiers that are given as data at the start.
- **Test:** four groups. Seen, new example (the same kind, a new map), new combination, and new value (such as islands, when no island was ever used). MegaRandom comes last, as everything at once.
- **Measure:** win rate against a fixed opponent, with an interval over maps. Also the worst tenth of the maps, and how often the player does nothing useful for a long time.
- **Baseline:** a simple player of ours with a fixed plan, against the same opponent on the same maps. A new situation can be harder for everybody, and the baseline shows how much.
- **Answered when:** each factor has a loss with an interval. The proposal is wrong if the loss is about equal for our player and the baseline.

### 2. Does planning from the data cause it?

- **Test:** the same player in three versions. One gets the true rules and plans from them. One is told the normal rules, although they changed. One gets the true rules but keeps a fixed plan.
- **Measure:** the difference in loss between the versions, on the same maps and seeds.
- **Baseline:** the versions are each other's baseline. All three must be about equally strong in seen situations, or the comparison means little.
- **Answered when:** the interval of the difference leaves out zero, or is so narrow that a useful difference is ruled out. MirrorCraft (mirrorcraft2026) suggests that the gain may be small. That would be a result too.

### 3. What does it cost to exploit it, and do repairs last?

- **Test:** freeze the player. Attackers get a fixed budget of games: scripts with known tricks, a search over their settings, a language model that writes a counter-player, and a person for a fixed number of evenings. Repair what they find. Then let **new** attackers try, who do not know the old tricks.
- **Measure:** games until the first trick that wins again and again, the best win rate within the budget, and whether a trick also works on another kind of map.
- **Baseline:** the same attackers against the version before the repairs, and against a version that got the same amount of work without seeing the attacks.
- **Answered when:** we know whether repairs raise the cost for new attackers. Go suggests that they hardly do (tseng2025).

### 4. Does it keep a role, and is that better to play against? (a separate study)

- **Test:** a few missions with a written role, such as "guard this" or "raid, but do not finish the player". The player with its role, without it, and the opponent that the mission had before. We use the last one only by playing against it.
- **Measure:** first from match data, whether the role was kept, with a pass mark for each role. Then what people say, without knowing which opponent they had. Difficulty can join here: levels by noticing, reacting and planning against levels by extra resources, at the same win rate.
- **Baseline:** the player without a role, and the mission's earlier opponent.
- **Answered when:** the role shows in the data and people prefer it, or do not. One person can improve a mission this way. One person cannot carry a general claim.

## What we suggest

- **Thesis:** questions 1, 2 and 3.
- **First paper:** questions 1 and 2, for a conference such as IEEE CoG or AIIDE. **Second paper:** question 3.
- **Question 4** stays a goal of the project. It enters the thesis only when other people play, and then it needs consent and an ethics check.

## What it costs

The usual formula for two win rates, with 5% error and 80% power:

| Difference to show | Games in each group, two groups | Games in each group, difference of two losses |
|---|---|---|
| 20 points | about 90 | about 200 |
| 15 points | about 170 | about 350 |
| 10 points | about 390 | about 780 |

A difference of two losses needs four groups. So 20 points for one factor take about 800 games, and 10 points about 3,100. The project plan guesses 55 games in a night, before any measurement. That is 15 nights for one factor at 20 points, and 57 nights at 10.

**Five factors in fine steps are not possible at that speed.** Two or three factors are, or a faster way to run the game. Playing the versions on the same maps and seeds lowers the number, and we can only measure by how much.

## What the owner decides

1. **Is unlimited speed still allowed?** The question says "what a human can do", and the plan accepts any speed. Suggested: a limit in the thesis runs, with AlphaStar's 22 actions in 5 seconds as a start, and no limit in play for fun. Otherwise the question must say only "what a human can see".
2. **Is question 4 a separate study?** Suggested: yes.
3. **Which kinds are held back?** Somebody other than the agent that tunes must choose and keep them ([RES-5](../../standards/research.md#res-5)). Suggested: one map kind, one starting age and a set of modifiers, chosen before the first tuning. A kind that was used once is no longer unseen.
4. **Which fixed opponent?** Suggested: one that our player beats in 60 to 80% of the seen games. At 100% a loss cannot show.
