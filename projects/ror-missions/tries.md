# What to try in the game first

Five short tries in Return of Rome. Each decides something that a brief or the [design](design.md) depends on. Small maps of our own are enough, so they need no original mission. Tries 1 and 2 come first, because all eight opponents depend on one of them.

A try that should count as evidence gets a [plan](../../standards/experiments.md#run-2) first. All tries need the setting of [F-0002](../../research/findings/F-0002-header-byte-ends-a-ror-mission.md) and the data set of [F-0003](../../research/findings/F-0003-ror-saves-need-data-set-11.md).

| | Question | Set up | Good when | If not |
|---|---|---|---|---|
| 1 | Do soldiers obey a trigger while our own AI script runs their town? | A town with a small script that gathers, builds one House and one Barracks and trains Clubmen, with no order to attack. At minutes 5 and 8, a trigger sends all soldiers near a flag to a far point | Both groups arrive, nobody turns back on the way, and the town goes on working and does not resign | The script attacks by itself and triggers only allow it, or triggers place the soldiers |
| 2 | Does a garrison sit still, fight back, and count as a player? | A player with walls, towers, a Barracks and 6 soldiers at posts, without villagers. Another with only 2 Priests, a Granary and a Storage Pit. Attack one post, then kill everything | Nobody leaves a post before the attack, those near it fight, both players are alive at minute 5, and the mission goes on after the last enemy falls | Each player gets a building that keeps it in the game, or the ending becomes part of the design |
| 3 | Can a stolen villager found a town in the Stone Age? | The start of Opening Moves: 2 Priests, no Town Center, 1000 food and wood, enemy villagers | The converted villager can build a Town Center, a House and a Barracks, and the Town Center trains | A trigger gives the Town Center after the first theft |
| 4 | How does a War Chest behave? | An enemy chest with a guard beside it, and an area as the goal | It changes sides when only we stand near it, walks on our order, and the area condition sees it. Note whether it can be attacked, and whether the enemy can take it back | A trigger changes the owner, and protects the chest |
| 5 | Can an army on trigger orders open a closed wall? | 2 Stone Throwers and 6 Axemen before a closed Medium Wall, with a target behind it. The order names a piece of the wall, then the target | The wall falls, and the Axemen reach the target through the gap | The siege of Kadesh aims at the towers and the villagers outside instead |

Not in this list: transports. This campaign needs none. The first campaign with an island opponent must try whether a computer player with our own script lands by itself, because orders from triggers and scripts did not work ([F-0013](../../research/findings/F-0013-transports-do-not-land-by-order.md)).
