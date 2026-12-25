# What to try in the game first

Nine short tries in Return of Rome. None was played yet, and tries 6 to 9 have no map yet. Their numbers are first guesses. Each decides something that a rules document or the [design](design.md) depends on. Small maps of our own are enough, so they need no original mission. Tries 1, 2 and 6 come first, because most missions depend on them.

`uv run ror-missions try 1 FOLDER` makes the map of a try. Triggers count, and [numbers on the screen](#how-to-read-the-numbers) show it. The first two have plans: [try 1](../../research/experiments/EXP-20261225-08-orders-beside-a-town-script/plan.md) and [try 2](../../research/experiments/EXP-20261225-09-a-garrison-that-sits-still/plan.md). The others get one when their result should count as evidence. All maps have the setting of [F-0002](../../research/findings/F-0002-header-byte-ends-a-ror-mission.md) and the data set of [F-0003](../../research/findings/F-0003-ror-saves-need-data-set-11.md).

| | Question | Set up | Good when | If not |
|---|---|---|---|---|
| 1 | Do soldiers obey triggers while our own AI script runs their town? | A town with a small script that gathers, builds a House and a Barracks and trains Clubmen, with no order to attack. Triggers send half of them to a far point, call them home again, and later send all | Each order is obeyed, the other half stays, nobody turns back on the way, and the town goes on training | The script attacks by itself and triggers only allow it, or triggers place the soldiers |
| 2 | Does a garrison sit still, fight back, and count as a player? | A player with walls, towers, a Barracks and 6 soldiers at posts, without villagers. Another with only 2 Priests, a Granary and a Storage Pit. Attack one post, then kill everything | Nobody leaves a post before the attack, those near it fight, both players are alive at minute 5, and the mission goes on after the last enemy falls | Each player gets a building that keeps it in the game, or the ending becomes part of the design |
| 3 | Can a stolen villager found a town in the Stone Age? | The start of Opening Moves: 2 Priests, no Town Center, 1000 food and wood, enemy villagers | The converted villager can build a Town Center, a House and a Barracks, and the Town Center trains. By the game's data he can not, until a trigger switches the Town Center on. So the map needs that trigger, and a second player without it | A trigger gives the Town Center after the first theft |
| 4 | How does a War Chest behave? | An enemy chest with a guard beside it, and an area as the goal | It changes sides when only we stand near it, walks on our order, and the area condition sees it. Note whether it can be attacked, and whether the enemy can take it back | A trigger changes the owner, and protects the chest |
| 5 | Can an army on trigger orders open a closed wall? | 2 Stone Throwers and 6 Axemen before a closed Medium Wall, with a target behind it. The order names a piece of the wall, then the target | The wall falls, and the Axemen reach the target through the gap | The siege of Kadesh aims at the towers and the villagers outside instead |
| 6 | What does a switched-off building stop? **Plays early: all 61 missions rest on it** | Four computer players with villagers, a Barracks, plenty of everything and a script that wants an Archery Range, Bowmen and every age: (a) nothing off, (b) the Archery Range off in all its forms, (c) the same, but one stands, (d) only its first form off, as in the older version | In each age: (a) builds and trains. (b) never does either. (c) goes on training and builds no second one. (d) shows whether the later forms are a way in. The same for a forbidden Iron Age | (c) stops: a trigger or another substitute keeps what stands working. (b) leaks: the limit gets one more id, listed with its reason |
| 7 | Can our mission AI open a wall? | An army of the AI outside a closed ring of walls with a gate, and its target inside. A second ring with a gap | In both rings a soldier reaches the target within 3 minutes, and nobody stands still for a minute | Triggers name a piece of the wall ([try 5](#what-to-try-in-the-game-first)) |
| 8 | Do villagers leave the fire? | Villagers of the AI at a wood line under an enemy tower, with a second wood line out of its reach | After the first hits they leave, at most one more dies, no one goes back within 2 minutes, and they work at the other line | Triggers send them, and the AI gets another place to work |
| 9 | Which level does the game give? | One map, started once on each level of the menu. The trigger condition Difficulty Level and the fact `difficulty` of an AI script each show what they see. A script with `sn-do-not-scale-for-difficulty-level`, and one without, sends the same wave | Both name the same level, each level has its own value, and with the setting the wave keeps its size | The settings of a level come from what the game shows here |

The owner says from memory that a converted villager can found a Town Center in the Stone Age (try 3), and that any unit left keeps a player in the game (try 2). The tries still have to prove both.

**Decided on 2026-12-25:** these tries become cells of one large map for up to eight players, made from a list, so that one run is the whole test suite. That is the next merge. It also gets cells for units that belong to nobody (who takes them over, from how far, once or again and again) and for a garrison with no AI, with an empty script and with our guard script. The plans of tries 1 and 2 change with it, and are reviewed again.

## How to read the numbers

Return of Rome does not show a variable of a trigger, but it showed one resource of a player (fact 149 of the [old findings](../../research/old-findings.md#triggers)). So each player has one number of seven digits, and a line names them in their order. It begins with 1. Up to five readings follow, one digit each. The last digit is not ours.

| Digit | Meaning |
|---|---|
| 0 to 8 | What was counted. 8 also stands for more |
| 9 | **Not measured**, because its time has not come or the game ended before it. Unused places also show 9 |

That a trigger can change this resource, and that a line shows all seven digits, must be seen once before a run counts. When a number still shows as text, or does not begin with 1, the map is no use yet.

## Who depends on what

| Opponent | What it needs, by our first draft | Try |
|---|---|---|
| Hattians | half of the guards go to a villager and come home again, beside a working town | 1 |
| Hurrians | all soldiers march, beside a working town | 1 |
| Gutians | guards chase to the edge and go home, beside a working town | 1 |
| Yamhad | a patrol, a visit by some of the soldiers and the way back, beside a working town | 1 |
| Babylon, land | some of the soldiers go to the gate and stay there, beside a working town | 1 |
| Babylon, city | a garrison without villagers sits still, fights back and stays in the game. Later all hunt the chest | 2, 4 |
| Re Division | some of the Chariots raid and go home, beside a working town | 1 |
| Ramesses | a siege army opens a wall, beside a working town | 1, 5 |

Try 1 is needed for these opponents, and is not enough. It tests no patrol, no chase and no order during a fight. "Home when half are dead" is gone: it needed a game script (XS), and this project uses none. The plans of tries 1 and 2 use none either, so they stay as they are. Try 1 uses fixed times. What starts an order in a mission, such as an attacked villager or a player who is seen, is an ordinary trigger condition, and the first build of each opponent shows it. Try 2 also covers the player's own start in Opening Moves, try 3 its first villager, and try 4 the goal of missions 2 and 3.

Not in this list: transports. This campaign needs none. The first campaign with an island opponent must try whether a computer player with our own script lands by itself, because orders from triggers and scripts did not work ([F-0013](../../research/findings/F-0013-transports-do-not-land-by-order.md)).

## What a try needs beyond the match runner

[tools/matches](../../tools/matches/README.md) plays random maps of AoE2 DE between two computer players. A try is a scenario of Return of Rome, so a runner would also need:

1. **Another way through the menus:** choose Return of Rome, then the list of custom scenarios, then our file. Each new screen needs a reference, and our file has to be put into the game's scenario folder first.
2. **No lobby.** Players, civilizations and scripts stand in the scenario. The runner checks these settings on a page that does not come here.
3. **A person who does nothing.** Player 1 is a human seat. That is enough for tries 1, 2 and 5. Tries 3 and 4 need somebody who converts, builds and carries.
4. **Another way to read the result.** The runner puts its script in front of a random map. A scenario holds its own. Today a picture of the numbers at a set time is the result.
5. **Another end.** Nobody wins a try. The runner calls a match that it leaves `left`, and that is void. The [line of a match](../../standards/templates/match.schema.json) needs a word for "measured, then left".

The shortest way is by hand: put the file into the folder, start it, wait, take the picture. The line for the match must still come from a program ([RUN-4](../../standards/experiments.md#run-4)), so the runner needs at least a command that writes it from the picture's numbers.
