# Literature

What is already known about our research question, and what is not. Searched on 24 and 25 December 2026.

- [question.md](question.md): the sharper question, what the owner decided about it, and what it costs
- [search.md](search.md): how we searched, what we left out, and what we could not open
- [works.bib](works.bib): the 73 works that we kept, with what we read of each. Names in brackets, such as (compiled2026), are the keys in that file.

## The answer

**Each part of our question has been worked on. We found nobody who put the parts together and measured them on one player.**

1. **The question as it stands is partly answered.** Computer players for full real-time strategy (RTS) games have already done well on maps they never saw, one of them without any loss that could be seen. "Can it?" is therefore not a thesis question. "How much does it lose, on what, and why?" still is.
2. **The gap.** We found no study that takes one finished player for a full RTS game, changes the map kind, the starting age, the resources, the civilisation and the rules one at a time and together, and reports the loss for each. We also found none that then measures how cheaply that same player can be beaten by a trick.
3. **The question is too wide for one thesis.** Adapting, resisting tricks and being fun in missions are three subjects with three methods. The first two are the thesis. The third belongs to the missions.
4. **Hurry matters.** The closest work is from September 2026: language models wrote programs that beat the strongest built-in opponent of StarCraft II (compiled2026).

| Part | What is known | How sure |
|---|---|---|
| Unseen maps in an RTS game | Done several times, with the loss measured for maps alone | high |
| A plan chosen from the map | Done since 2007, in small tests | high |
| Other starting conditions and changed rules | Done in small or turn-based games. Not found for a full RTS game | moderate |
| Hard to exploit | Strong players still fall to simple tricks. Repairs make a new trick dearer, not impossible | high, but mostly from Go |
| Programs written by language models | They can win full strategy games | moderate, one study |
| What players want from an opponent | Fair rules, tension, moves that make sense | moderate |
| An opponent that keeps its role in a mission | Following orders was tried. Whether it is fun was not | low |
| Difficulty without cheats | Done in a turn-based game, by weakening the search | moderate |

"How sure" is our own judgement of the evidence. These are not findings in the sense of [FND-1](../../standards/findings.md#fnd-1).

## Part 1: adaptable

**Unseen maps.**

- SCC played full StarCraft II. Its league training used one map and one race. It still won often against the built-in opponents with other races and on other maps, one of them never seen (wang2020scc). The first version, which learned from human games, won 90% on the unseen map against the strongest fair built-in opponent, and 97% and 94% on the two known maps. That is for games of Terran against Terran. **The final version won 100% on the unseen map against that opponent**, with 100 games for each pair of races, and 96 to 100% against the strongest one, which cheats. So these opponents were too weak to show a loss.
- An earlier player for StarCraft II was trained on one map and tested on two others (lee2018modular). Against one built-in opponent it won 87% on its own map, and 77% and 82% on the unseen ones. It was trained without fog, and the map test seems to be without fog too.
- Huang and Ontañón asked our question for microRTS (huang2021generalization). Four players, each trained on one map against one opponent, met five unseen maps and three unseen opponents. By our count of their Figure 3, the average result was worse than at home on 18 of 20 unseen maps. Simple habits such as gathering carried over. Strategy rarely did.
- A master's thesis at Drexel asked whether generated maps help a player for microRTS, a small research game, to cope with unseen ones. Its summary says yes, clearly (li2024pcg). We could read only the summary.
- The microRTS competition has hidden maps, which also differ in starting units and buildings. The winner of 2023 needed separate training for some maps. Its paper discusses only the known maps (goodfriend2024).
- TextCraft and battle.training test on held-back maps in small RTS games with fog (textcraft2026, battle2026). In the second, public and private maps gave nearly the same score. Both kinds came from one generator, so this says little about a new kind of map.

**Other rules and other starts.**

- **Prismata is the nearest relative of our idea** (churchill2015). In this turn-based game, 8 of about 100 units are drawn at random at the start of each game. The player looks ahead over small scripts, with the rules of the game itself. In 14 months the designers changed dozens of units, and the player needed no large change. But both sides see everything, there is no map, and the loss was not measured.
- **Honor of Kings Arena measures the loss for two factors one at a time**: the own hero and the hero of the opponent (hokarena2022). A player that won 90% in its training pair lost much of that when either one changed. Training on five pairs helped. It is a duel of two heroes, without an economy.
- MirrorCraft makes pairs of Minecraft worlds that differ only in hidden rules (mirrorcraft2026). For one player, being told the exact rules gave back 5.6 points on average, plus or minus 2.8. With one set of rules it removed the whole loss, with another a loss of 32 points stayed. So **knowing the rules is not the same as using them**, and a harder world must not be counted as bad adapting.
- Work on simpler problems says that a player must know what changed to act best (benjamins2022).
- In Monopoly, players learned to notice changed rules (peng2021novelty, thai2023novelty). The Freeciv environment lets a researcher change maps, players and rules, but reports no loss for each of these (civrealm2024).

**A plan from the map or from the mission.** This is old, and it narrows our second question.

- In 2007, a player for the RTS game Spring looked at features of the map, such as the amount of metal and narrow roads, and chose its plan with a decision tree (blom2007). It played the same program without that choice, 5 games on each of 5 maps. It won 14 of 20 on four maps and 0 of 5 on the map without metal, a case outside its training data.
- In 2012, a player for the small game Planet Wars chose its strategy each turn from the kind of map, and beat its earlier version (fernandez2012).
- Another player for Spring picked its strategy during the game from stored games (bakkes2009). It won 77 to 83% on three maps. But it saw the whole map, and it had 325 stored games of each one, so no map was new.
- In 2005, an opponent for a training game got the start, the goal and the possible actions of a mission as data, and planned from them before each game (vanlent2005). The paper shows that it runs and measures nothing.

**How to test it.** The main survey warns against random levels alone, because they do not show what a player fails on (kirk2023). It asks for random levels together with factors that the researcher controls. It also separates a new example, a new combination and a new value. We should copy this.

**Do programs adapt better than trained networks?** Not in general. One paper repeated four studies that said so. With fair training, the networks did about as well (rajabpour2025). In NetHack, a game with generated levels, hand-written programs did win by a wide margin (nethack2022).

## Part 2: hard to exploit

- **Being strong does not make a player safe.** Attackers beat a superhuman Go program in more than 97% of games. They did not play Go well. They led it into one kind of blunder, and people could copy the trick (wang2022go).
- **Repairs help, but they do not close the hole.** Three defences were tried in Go (tseng2025). They made attacks harder and dearer. None made them impossible: new attackers beat every repaired player. Three of these attackers had used under 5%, 6% and 26% of the computing that went into the player. The one with 6% won 91% of its games when the player searched 512 positions for each move, and fewer when it searched many more. The paper compares the cost of an attack before and after repairs. **So this was measured, in Go.**
- In StarCraft II, attackers that were given a goal found more weaknesses than attackers without one (roastar2023).
- **An open test was done before.** OpenAI Five, a player for Dota 2, faced the public for four days. It won 99.4% of 7,257 games. That counts games that the people left as wins, and they were 3,140 of its 7,215 wins. 29 teams still beat it (openaifive2019).
- In 2011, an automatic test found a weakness or a crash in every StarCraft competition entry that it tried, in small scenes (blackadar2011).
- What an attacker reaches is only a lower limit of what is possible (timbers2022). We can report "this much effort was needed", never "it cannot be exploited".

We found no study of how the cost of a trick changes from one kind of map to another. We also found none for our own examples: a player that is walled in, or villagers that are lured. Papers exist on how a player builds a wall itself, which is another question.

## Part 3: fun in missions

- **What players expect.** One doctoral thesis studied this for strategy games, first from more than 200 forum comments and then with missions that people played (gomme2023). Players expect an opponent that competes for the win and gives tension, follows the same rules as they do, and acts in a way they can explain. They dislike an opponent that cheats, even when it is needed to challenge them.
- **But they judge badly.** In another test, players were poor at noticing cheating and strategy. Cleverer methods scored better and did not feel harder or more fun (baylor2017). So we must measure behaviour from match data, and not only ask.
- People enjoy a computer opponent less than a human one. A summary of nine studies found a medium to large difference (notfun2026).
- Human players ranked StarCraft programs differently from the tournaments between programs (kim2018, kim2016). Winning against other programs is not proof of a good opponent.
- **Roles.** A trained StarCraft II player was steered towards attack or growth, and lost much of its strength after longer training (tacticcraft2025). A microRTS player got orders such as "attack" and "defend". A careful test showed that it obeyed the orders about economy and army, and ignored those about attack and defence (command2026). This is a warning: **test that a role changes the behaviour**.
- One paper describes a model with which a mission designer controls the opponent, and tests no players (lemaitre2015).

**Difficulty.** Prismata had weaker levels made by a weaker search or worse choices. Each level beat the one below, and 95 players answered a survey (churchill2015). A small study let a guard in a stealth game see less and react later. Its 10 players noticed the change, but survived only a little longer (khan2026). One player for Spring kept a game level on purpose for 18 to 37 minutes (bakkes2009). It did so by choosing another strategy, not by noticing or reacting less. We found no study of those in a strategy game, and none that compares them with cheats at the same win rate.

**Human limits.** The final AlphaStar saw through a camera and could do at most 22 actions in 5 seconds (vinyals2019). Ours sees only what a player can see, and has no limit on actions. So we never write "limited to what a human can do". See [question.md](question.md#what-the-owner-decided).

## Programs written by language models

This is how we work, so it is the most important neighbour.

- In "Compiled Agency", a model gets a description of a game and an empty file. It writes a player that later runs without the model (compiled2026). One program, from one session, won 16 of 16 games against the strongest built-in opponent of StarCraft II, which cheats. The programs from two other sessions of the same model won 5 and 12.
- Its test games had new random seeds on **the same four maps** that were used while writing. Our question starts there.
- The study also shows that models check their work on games they have already used, and that progress stops early.
- In other tournaments, models improved their programs round after round. The best model did not win one round against the program of an expert (codeclash2025). When known games got changed rules, more programs failed to run (catarena2025).
- Letting programs evolve against a growing set of opponents helps (agonevolve2026, redqueen2026, csro2026).

## Age of Empires itself

We found no academic paper with its own full player for any Age of Empires game, and none for 0 A.D. The papers that we found use the game for something else, such as teaching or match statistics. Absence here is weak evidence, because theses are hard to search.

We did not open anything on how the game's own AI or other people's AIs for it decide ([OPP-2](../../standards/opponents.md#opp-2)).

## What nobody seems to have done

We looked with 294 queries. [search.md](search.md) lists them. For each point: we found none, and that is not proof.

1. A loss for each factor (map kind, age, resources, civilisation, rule) for one fixed player of a full RTS game with fog. Maps alone were measured, and so were two factors in a duel of heroes.
2. The same player for a full RTS game with and without the true rules, to show **why** it adapts. A player with and without knowledge of the map was compared, in 25 games (blom2007).
3. The cost of the first trick that works again and again, for a player written as a program in a full RTS game, before and after repairs. In Go it was measured, for trained networks (tseng2025).
4. A mission role judged by both match data and players.
5. Difficulty by noticing, reacting and planning in a strategy game, compared with cheats at the same win rate.

Points 1 to 3 on one player are our gap, and it is narrow. Each point alone has a close relative. New is the combination: several factors, the reason for the loss, and the cost of a trick, on one player of a full RTS game with fog.

**The largest risk to this claim** is a doctoral thesis that we could not open: Traish, 2017, on adapting an RTS player to unknown scenarios. It is listed [as unread](search.md#not-opened), and somebody must read it before a thesis says "first".

## The works to build on

| Work | What we take from it |
|---|---|
| Kirk and others, 2023 (kirk2023) | How to split seen and unseen, factor by factor |
| Churchill and Buro, 2015 (churchill2015) | Look ahead over small scripts, so that a changed unit needs no new script. Difficulty from the same parts |
| Weber and others, 2010 (weber2010) | Expect something, notice when it does not happen, choose a new goal. This is the "army stands at a wall" problem. We read the summary |
| Huang and Xiao, 2026 (compiled2026) | Freeze the program, then test it on held-back games. Also the work to compare with |
| Huang and Ontañón, 2021 (huang2021generalization) | One table of unseen maps against unseen opponents, for the same question in a small game |
| Timbers and others, 2022, with Tseng and others, 2025 (timbers2022, tseng2025) | Measure the effort of an attacker, and attack again after each repair |
| Gomme, 2023 (gomme2023) | What to ask players, for the study on missions |

## What we must not say

| Claim | Why it is false or unsafe |
|---|---|
| "The first RTS player that copes with unseen maps" | wang2020scc, lee2018modular, huang2021generalization, li2024pcg |
| "The first to measure the loss factor by factor" | hokarena2022 for heroes, huang2021generalization for maps and opponents |
| "The first to choose a plan from the map" | blom2007, fernandez2012 |
| "The first to plan from declared rules" | churchill2015, vanlent2005 |
| "The first that copes with random units or rules given at the start" | churchill2015 |
| "The first full strategy game won by a program that a language model wrote" | compiled2026 |
| "The first held-back test for such programs in real time with fog" | battle2026 |
| "The first to look for exploits automatically, or with the public" | blackadar2011, openaifive2019 |
| "The first with human limits on sight and speed" | vinyals2019 |
| "Limited to what a human can do" | False for ours: no limit on actions |
| "The first opponent that takes orders or has a style" | command2026, tacticcraft2025, perez2021 |
| "The first difficulty levels without cheats" | churchill2015 |
| "Programs adapt better than networks" | rajabpour2025 |
| "The first to measure what a trick costs before and after a repair" | tseng2025, in Go |
| "It cannot be exploited" | timbers2022, tseng2025 |
| "The first player for Age of Empires II" | Many exist outside research. We may say that we found no academic paper on one |

## Limits of this review

- One reader, a language model, did the search and the choice. A second one checked the references and found seven works that we had missed or not opened. So there may be more.
- For 33 works we read only a summary, and for the other 40 only the parts that matter. Before the thesis cites one, somebody reads it in full.
- Many works of 2026 are preprints without review.
