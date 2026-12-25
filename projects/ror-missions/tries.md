# What to try in the game first

Five short tries in Return of Rome. None was played yet. Each decides something that a brief or the [design](design.md) depends on. Small maps of our own are enough, so they need no original mission. Tries 1 and 2 come first, because all eight opponents depend on one of them.

`uv run ror-missions try 1 FOLDER` makes the map of a try. Triggers count, and the numbers stand on the screen. The first two have plans: [try 1](../../research/experiments/EXP-20261225-08-orders-beside-a-town-script/plan.md) and [try 2](../../research/experiments/EXP-20261225-09-a-garrison-that-sits-still/plan.md). The others get one when their result should count as evidence. All maps have the setting of [F-0002](../../research/findings/F-0002-header-byte-ends-a-ror-mission.md) and the data set of [F-0003](../../research/findings/F-0003-ror-saves-need-data-set-11.md).

| | Question | Set up | Good when | If not |
|---|---|---|---|---|
| 1 | Do soldiers obey a trigger while our own AI script runs their town? | A town with a small script that gathers, builds one House and one Barracks and trains Clubmen, with no order to attack. At minutes 5 and 8, a trigger sends all soldiers near a flag to a far point | Both groups arrive, nobody turns back on the way, and the town goes on working and does not resign | The script attacks by itself and triggers only allow it, or triggers place the soldiers |
| 2 | Does a garrison sit still, fight back, and count as a player? | A player with walls, towers, a Barracks and 6 soldiers at posts, without villagers. Another with only 2 Priests, a Granary and a Storage Pit. Attack one post, then kill everything | Nobody leaves a post before the attack, those near it fight, both players are alive at minute 5, and the mission goes on after the last enemy falls | Each player gets a building that keeps it in the game, or the ending becomes part of the design |
| 3 | Can a stolen villager found a town in the Stone Age? | The start of Opening Moves: 2 Priests, no Town Center, 1000 food and wood, enemy villagers | The converted villager can build a Town Center, a House and a Barracks, and the Town Center trains | A trigger gives the Town Center after the first theft |
| 4 | How does a War Chest behave? | An enemy chest with a guard beside it, and an area as the goal | It changes sides when only we stand near it, walks on our order, and the area condition sees it. Note whether it can be attacked, and whether the enemy can take it back | A trigger changes the owner, and protects the chest |
| 5 | Can an army on trigger orders open a closed wall? | 2 Stone Throwers and 6 Axemen before a closed Medium Wall, with a target behind it. The order names a piece of the wall, then the target | The wall falls, and the Axemen reach the target through the gap | The siege of Kadesh aims at the towers and the villagers outside instead |

Not in this list: transports. This campaign needs none. The first campaign with an island opponent must try whether a computer player with our own script lands by itself, because orders from triggers and scripts did not work ([F-0013](../../research/findings/F-0013-transports-do-not-land-by-order.md)).

## What a try needs beyond the match runner

[tools/matches](../../tools/matches/README.md) plays random maps of AoE2 DE between two computer players. A try is a scenario of Return of Rome, so a runner would also need:

1. **Another way through the menus:** choose Return of Rome, then the list of custom scenarios, then our file. Each new screen needs a reference, and our file has to be put into the game's scenario folder first.
2. **No lobby.** Players, civilizations and scripts stand in the scenario. The runner checks these settings on a page that does not come here.
3. **A person who does nothing.** Player 1 is a human seat. That is enough for tries 1, 2 and 5. Tries 3 and 4 need somebody who converts, builds and carries.
4. **Another way to read the result.** The runner puts its script in front of a random map. A scenario holds its own. Today a picture of the lines at a set time is the result. A script in the scenario could write the numbers to a file, but that was tested only in AoE2 DE ([F-0027](../../research/findings/F-0027-script-writes-each-second.md)).
5. **Another end.** Nobody wins a try. The runner calls a match that it leaves `left`, and that is void. The [line of a match](../../standards/templates/match.schema.json) needs a word for "measured, then left".

The shortest way is by hand: put the file into the folder, start it, wait, take the picture. The line for the match must still come from a program ([RUN-4](../../standards/experiments.md#run-4)), so the runner needs at least a command that writes it from the picture's numbers.
