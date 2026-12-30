# What to try in the game first

Everything that we must know about Return of Rome before the missions can rest on it. The tests stand in **one suite of large maps**, so that a run of a map answers many questions at once. No run has counted yet. [A rehearsal](#what-the-rehearsal-showed) showed what loads, and all numbers are first guesses.

`uv run ror-missions suite FOLDER` makes the maps, and prints which line of the screen belongs to which claim. `--test "one Priest"` builds one test alone on a small map with the same cell. So a failure can be told from the fault of a neighbour.

## First: what the campaigns now ask of opponents

Five maps of the suite, about an hour at normal speed, in the order of what matters most. `uv run ror-missions suite FOLDER` makes them. Take a picture of the lines after "All tests are over". `--test "escort"` builds one of them alone.

| # | Map | Line | What you should see | What rests on it |
|---|---|---|---|---|
| 1 | 5 (19 min) | `landing, again and again` | 5 go aboard, the ship sails to the far shore and unloads, comes back for the rest, and they break your House | The landings of all campaigns that have one |
| 2 | 8 (7 min) | `landing and land waves` | 4 Clubmen are set ashore on the far side, and after that 4 who stayed at home walk to your House and hit it | Antony's and every other lander's attacks on foot |
| 3 | 7 (7 min) | `escort` | A transport lands 4 Clubmen, and both Scout Ships sail with it to the far shore | Voices of Babylon 4 and 7 |
| 4 | 7 | `provoked` | Nobody leaves before your Clubman hits one of them at 0:30, then all six come to your House | Crassus in Enemies of Rome 3 |
| 5 | 7 | `reinforcements` | A Clubman appears at the camp every 20 seconds and walks to the far place, and there are never three | Zama (The Rise of Rome 5) |
| 6 | 7 | `rival` | They break the House of the other computer player first. A House of yours appears at 1:30, and they turn to it | The emperor in Yamato 7 |
| 7 | 2 (8 min) | `tribute count` | `good`: the game counts 200 gold that was sent. A line about 250 says that the fee counts too. A trigger sends it, so the Soga must also be paid by hand once | The tribute in Yamato 6 |
| 8 | 6 (15 min) | `tour` | Two of them go to one place, stand there for about 20 seconds, go to the other, and back again | Crassus, and the other tours |
| 9 | 6 | `Dock by a script` | A Dock stands at the shore | The Soga who follow you over the water, and Elam in Voices of Babylon |
| 10 | 8 | `mixed wave` | Of 8 Clubmen and 4 Bowmen, 6 walk to your House: 3 or 4 Clubmen and 2 or 3 Bowmen | Every army of several kinds, such as Egypt 7 and 12 and the Hittites 1 and 3 |
| 11 | 8 | `Wonder lost half built` | A Wonder is begun after some seconds, and falls while it is still being built. `good`: the triggers heard both. No line says that a trigger counted the half built one | The win over Nineveh, Eber-Nari and the tick of Alexander the Great |
| 12 | 8 | `first forms` | 4 War Galleys, 4 Composite Bowmen and 4 Broad Swordsmen come, and never a fifth of one kind. A fifth of one kind means that the first id does not count the later forms | Every script that asks for an upgraded unit, and every limit of such a kind: Yamato, Ave Caesar 1, the Spartan Navy |
| 13 | 8 | `naval war` | Two ships far from the town cross the sea, and a Fishing Boat of yours sinks. A town with a Dock builds it, and gold lies on an island | Naval Warfare, where the enemy built many ships and never attacked, and every town that sends ships |
| 14 | 8 | `quick wonder` | A Wonder is begun, and stands about 4 minutes later, not 15 | Your Wonder in A Wonder of the World, where Modify Attribute 101 sets the time |

In Siege in Canaan and Acropolis, look for a step arriving: after its minute (13 and 14 on Moderate), his soldiers show more attack or armour when clicked, or a new kind walks out. Nothing in the suite shows that a trigger researches for a computer player on a signal of its script. Also look whether Canaan gets its second Archery Range.

What the build does without a source is listed in [choices.md](choices.md), one line for each mission.

In a mission, look as well: Yamato 4, the brown Kibi land beside your camp from minute 2. Yamato 6, after you pay no more and hold the empty town, a ship of the Soga lands there. Actium, the two groups at your walls wait until minute 2, and Antony's ship comes from minute 8.

## The suite

- **A test is one entry in a list:** its name, a claim, the size of its cell, its players, and a function that puts things there and says what counts as good and by when. A new test needs nothing else. The lists are [fights](src/ror_missions/suite/fights.py), [players](src/ror_missions/suite/players.py), [gaia](src/ror_missions/suite/gaia.py), [goods](src/ror_missions/suite/goods.py), [sea](src/ror_missions/suite/sea.py), [orders](src/ror_missions/suite/orders.py), [greece](src/ror_missions/suite/greece.py), [marches](src/ror_missions/suite/marches.py) and [flags](src/ror_missions/suite/flags.py).
- **Each cell is an island** in 20 tiles of deep water. That is wider than the longest range in the game's data (16). Where a cell has water of its own, land or trees close it, so no ship leaves it. A wall that may be broken stands inside its cell.
- **A script runs a whole player**, so each script needs a player of its own. Tests that only need triggers share the person, a foe and a friend. When the 8 players run out, the next map begins. Today there are ten maps with 24, 24, 11, 7, 7, 7, 5, 7, 6 and 2 tests, and the longest takes 18.5 minutes.
- **Nobody can end a map.** No trigger declares a winner, conquest is off, and the shared players own a Town Center far from everything. Two players who do not meet in a test are neutral.
- **Three tests have to fail:** `wall, no order` demands that a wall falls that nobody attacks, `soldier who stands` forbids a soldier who is there, and `flag: own fewer` demands that the game heeds a flag that it ignores ([F-0050](../../research/findings/F-0050-own-fewer-objects-does-not-heed-inverted.md)). When one of them says anything but FAILED, the suite is worth nothing.

### How to read the screen

Each test has one line, such as `05 wall, by trigger: good`.

| The line says | Meaning |
|---|---|
| `not measured yet` | It still runs. When the map ended early, it stays like this |
| `good` | The claim is true |
| `FAILED, ...` | The claim is false, and this is the first thing that was not as it should be |
| `not measured, ...` | Something went wrong before the question came, so the test says nothing |

Some tests add a line that only tells something, such as the level of difficulty that a script sees. A picture after "All tests are over" holds the results.

The small list on the right of the screen shows about nine lines, and the wheel moves it. The window behind the first button at the top right shows 19 at once. When a picture is taken there, the list is moved until each line was seen.

## What the rehearsal showed

On 2026-12-25 every map ran once at double speed, and the three missions of the Hittites from their own screen. **It counts for nothing**, and no finding may rest on it. It shows which files load and which doubts are real. After the first run of map 1, what was wrong with our own files was put right, so the maps are not those of that evening any more.

**What was wrong with our files, and is repaired:**

| What we saw | Why | Now | Seen again after the repair |
|---|---|---|---|
| "AI Script Error, ERR2005: Invalid identifier", and the script did not run | Return of Rome does not know `object-data-distance` and `status-resource`, which the public list names | The names that we looked up for commands with `up-` become numbers | Yes, by `wall, by our script` |
| The guards of Babylon left their city at minute 10 | The game finds a script by its name. Both players are called Babylon, so both ran the same one | The name of a script holds the number of its player | Yes, the guards stayed |
| No trigger saw that somebody was attacked, by player, by class or by unit | Object Attacked did not become true | The script of the one who is hit sends a signal | Yes, by a test of an attack, which the missions no longer need |
| The 2000 years went on from where they were | A trigger that waits keeps its time when it is switched off | A variable counts, and is 0 after a loss | Yes, by `time begins again`. Its limits of time were set anew since |
| Trees and bushes that are left were not counted | The effect that counts into a variable sees nothing of what belongs to nobody, and a bush with berries counts as dead | Conditions ask for each number, and for bushes in that state. Eight villagers work instead of four | Yes, wood, gold and food were good in one run. In the run before it, 24 bushes were left against 14 |
| Nobody got ashore | The order to go aboard has to be Garrison, and the goal of the order Unload has to be a beach | Both are so in the suite. The maps of the originals have beaches | Yes, by triggers and by orders of our script. No mission does it yet |
| The window for the goals opened with general settings of the game | No trigger showed any goal | One trigger shows them, in the original's words | Yes, in missions 1 and 2 |

**What the campaign did:** the mod is on after a fresh start of the game. The screen shows the three pins, and each mission opens the next. The longest intro fits, and the narrator speaks it to the end and falls silent when one goes on. The population limit is 200 for you. On Hard, Yamhad's first Chariot Archers came to the camp at about 8:00, shot and drew back. The Stone Throwers of Babylon (3) stood in the camp with their Slingers at 13:00. After the repair the guards of Babylon (2) were still in their city at 12:36. You are defeated at about 14:00 when you do nothing.

**What came out otherwise than we hoped:**

| Line | What it means for the missions |
|---|---|
| neutral players: somebody dies | Soldiers who are neutral to each other fight as soon as they meet, also yours and those of a player without an AI. When only one side calls the other an ally, the other one still attacks. Two allies leave each other alone. So the peaceful ones [are allies now](rules/README.md#players-who-are-neutral) until war begins |
| landing, by itself: nobody comes | The game did not load a ship by itself. Our own orders are the way, by trigger and by script |
| landing, substitute: too many or too few men | Not needed when real landings hold |
| nobody's chest, guard script: it changes its owner | A computer player who came near a War Chest of nobody got it, with a script of ours that forbids it for soldiers |
| nobody's soldier, not converted: he gets it | That attribute did not protect him |
| nobody's soldier, again: the computer player has it at the end | A soldier whom you found can be lost again to one whose script takes such soldiers. With our setting no computer player does |
| one who resigns: his soldier stays his | The person did not inherit the one soldier of a player who gave up |
| town by order (2): no Town Center | The trigger for it does not work. **By hand it does:** a villager in the Stone Age founds one for 200 wood, as the owner remembers. A computer player does it by script |
| only first form off: no later form comes | To switch off the first Archery Range switches off all. It is a simpler limit than we have |

**Good at the first look:** orders beside a town, all three garrisons, a wall by triggers and by our script, villagers under a tower and under archers, the harasser, trade by land and by sea, a ship over a beach, the War Chest and its way back, tribute, the limits and the forbidden age, a defeat when the last man dies, a building that counts only when it is finished, the level of difficulty, and better by technology. There, units and towers from before and after the technology count under both ids.

**Not seen to its end:** one Priest.

**For the next evening:** exchange a mod only while the game is closed. The game ended with an error when the campaign file changed under it. Its menus want a slow click. On the page of a single scenario, the level and the speed stay as they were, and Reveal Map goes back to Normal with each new map.

### The second look

On 2026-12-26 the Hittites and maps 2, 5 and 6 of the suite ran once more at double speed. One small map more was played by hand, to see what an ally does. **This counts for nothing either.** Map 5 was changed after it, by the repair of the landing below.

**The campaign:** the pins are green, the title stands above the map and above each of the three intros, and all three missions start and show their goals. Nobody watched whether the Hurrians and Hattians live in peace.

**An ally, by hand.** Three Clubmen of ours stood beside those of another player:

| What we did | He and we are allies | He calls us an ally, we call him neutral |
|---|---|---|
| Right click on his soldier | Ours walk to him and stand there. **No fight, so no war** | Ours attack and win |
| Attack Move past him | No fight | Not tried |
| A Priest sent at his man | Nothing happens | The man is converted |
| Our side set to Enemy in the window for diplomacy | Ours attack at once and win | Not tried |

So an attack cannot start a war with an ally. Only the window for diplomacy can. What a player with a script of ours does then was not looked at, and neither was whether soldiers of yours attack a neutral player's men without an order.

**The new lines of the suite:**

| Line | What came out |
|---|---|
| Stone Thrower converted, stands still, neutral and attacked, fleet, scout | good |
| landing, again and again | Nobody went aboard. After the repair the ship sailed again and again, see [Landing](#landing) |
| Dock by a script | FAILED, no Dock stood after 400 seconds. Since 2026-12-27 we know why: he builds one only at a beach that he has seen, and the test had grass and nobody at the shore. With both, a Dock and a warship came in the Tool, the Bronze and the Iron Age. Every opponent who has to build one owns something within 4 tiles of a beach |

A Stone Thrower that was sent at an enemy's War Chest did not shoot. It drove there, and the chest was ours.

### The third look

On 2026-12-26 the missions of Egypt and Greece ran for the first time, on Hard at double speed, one after the other and none to its end. In Trade, Raid on Babylon and The Conquest of Crete a few soldiers of ours were added near the place to look at. **This counts for nothing either.**

| What | What we saw |
|---|---|
| The town of nobody in The Conquest of Crete | Good. Buildings, walls and people were ours together. A villager built a House, and the Town Center trained one. It was handed over at the start. We took that for our own soldiers near it, and the owner had it at once too, on 2026-12-27, with his soldiers far away. Probably a flag of yours beside the wall was the reason. It belongs to nobody now, and that the town waits has not been seen |
| The three camps of nobody in Raid on Babylon | Good. Each became ours when a rider came, and not before |
| Peace in Trade | Good. Three Axemen stood near the Canaanites for 30 seconds in peace. After Neutral, and in a new start after Enemy, both sides were enemies at once and fought |
| The hint about diplomacy | It is there, as the last line and without a number. "Them" stands behind five hints about other things, so it does not say who is meant |
| The food line of Farming | Good. One step shows. With food given and taken by triggers it went from 250 to 750 and back to 0. In the mission itself it stayed at the first step for 9 minutes |
| Lower Egypt in Farming | It attacked before minute 9 and killed all but one of a player who did nothing, and it had farms. That it saves was not seen |
| The Libyans in Discoveries | They stood at their places. We watched for 46 seconds |
| Lydia's Wonder in Alexander the Great | Good. The message comes at the start, and again when 400 years are left |
| The Wonder of the Persian Army | **Not begun** at 15:11, though it may begin at 10:30 on Hard. They had many farms and at least five Storage Pits near the wood. The script stops at seven of them, so they may leave none for the stone. That is a guess |
| waves meet | **They fought**, with dead on both sides, and one side was defeated. The line still said "not measured yet" near the end, so the test does not see it. Perhaps they met outside the middle that it watches |
| Scenery | Grey boulders, dry grass and driftwood look right. A Clubman and a Priest stood in the middle of the boulders, so these do not block. Most boulders are one of two pictures |
| Paths | No mission of these three campaigns has any. In Ransom at Ctesiphon the sandy tiles between the houses look like worn paving, and not odd. A grass path on open grass was not seen |
| The campaign maps | The titles of both campaigns show, and the first pin of each: grey for Egypt, red for Greece. The other pins come only when a mission is won |

Not looked at: heaps of small stones, Holy Man, the Wonder of Eber-Nari, and Dock by a script.

### The sixth look

In the afternoon of 2026-12-27, build 101.103.57257, mostly on Moderate at Fast. The fourth and the fifth look are on another branch. Some missions were copies in which the opponents said in the chat what they had, or in which a trigger set our soldiers somewhere. **This counts for nothing either.**

| What | What we saw |
|---|---|
| The Siege of Athens, alone and in the campaign, on Hard | Good. Thebes is an enemy on both sides, the Spartans leave at 1:00, and your outer houses burn at 1:33. How many of the 54 arrive was not counted |
| Alexander the Great with the game's own countdown for a Wonder (victory mode Standard) | **It comes only when the match before had the same mode**, 6 runs of 6, also in the campaign after mission 7. When it comes, a red banner counts 300 years of about 5 seconds, goes away when the Wonder falls, and your own Wonder in Egypt wins. To defeat all three did not win within 35 seconds |
| Our own line of the years | It showed the name of the variable and no number, because **a comma in a variable's name stops the game from putting the number in**. Six other names were good, with spaces, a hyphen or 47 letters. After the repair it counted 1840, 1820. It goes when the Wonder falls |
| Display Timer and Clear Timer | The timer shows as a small line under the objectives, in any color, not as a banner. A year of it lasts about 5 seconds. Clear Timer was not seen |
| Capture Object for a trickle of goods | It holds while the building stands and is his, and stops when the building is destroyed, given away or converted by a Priest |
| The condition Difficulty Level | On Hard and on Moderate only the trigger of that level ran |
| Naval Warfare | Good: his ships come by themselves at 9:42 and 10:40, sink your Dock by 16:52, and soldiers land at 17:03. The Map Revealer is not seen, and does not keep him from being defeated |
| How many he trains | **One id counts its whole line of upgrades** ([F-0048](../../research/findings/F-0048-a-count-of-one-unit-id-counts-its-whole-line.md)), so he stopped at 3 ships of 7. After the repair he had 7 by minute 5 |
| The Libyans at 40 people | **He never gets beyond 40**, from minute 11 to 22. Nine Houses and a Town Center stand, and no tenth House comes, with wood enough. The order for a House waits for a place (`up-pending-placement`), and as long as it waits, `can-build` is false. `up-reset-placement` brought the tenth House, and in one run the eleventh. In another run 25 of them in a row brought nothing more, and his Government Center and his Temple never came in 20 minutes. So the reset is needed, and the deeper reason is that the game finds no place in his town, see below. The limit of the map (200), a town size of 30 and an order without conditions were not it |
| The town in The Conquest of Crete | It becomes yours as a whole when you come near, and its Town Center, Barracks and Dock train. Purple grows to 12 villagers in 5 minutes and saves food. The town looked Egyptian first, see below. Made anew by triggers it is Greek at once, changes with the Iron Age, and nobody is shut in. Found after the Iron Age it comes in that form, and its towers as Ballista Towers when you have them. The camp in Caesar's Revenge is good too, with its Dock |
| Alexander the Great after the repair of the count | Lydia has 22 Hoplites at 14:00, and Eber-Nari 18 Improved Bowmen from 8:00 on. The Persians have 2 War Elephants of 12 at 11:00. The line counts down to 20 years at 16:30, and at 16:40 you are defeated |

**Which way a building of nobody becomes yours.** One map, a Greek person in the Bronze Age, a House and a Barracks each, and the Iron Age later. In all ways the hit points are full and the Barracks trains.

| Way | Look now | Look after the next age |
|---|---|---|
| Change Ownership from nobody, also with your architecture and age given to nobody | Egyptian | does not change |
| Replace Object, from nobody or after the change | Egyptian | does not change |
| Change Ownership from a Greek computer player | right | does not change |
| Remove Object and Create Object, in one trigger or a second apart | right | right |

What else that last way does: a Town Center with Houses around it comes back on the same tiles, and a House that was yours already does not become two. **Somebody who stands on the place is shut in for good**, so move him first. The Dock of Crete came back and trained a boat. On our own map a Dock was taken away and did **not** come back, 4 times of 4. There all nine of its tiles were water, and in Crete one is beach. That this is the reason is a guess.

**Why a building is not begun.** Seven rich towns side by side on grass, each with a player of its own. Each ordered 12 Houses, a Market, an Archery Range, a Temple, a Government Center, an Academy and a Siege Workshop.

| What the script sets | What stood |
|---|---|
| As we ship it: no exploration needed, 10 builders, no scouts | all six after 1:23, and nothing waited |
| The same with a town size of 30, or with 100 percent of builders | the same |
| The same, only Houses ordered | Houses at the same pace, so orders of other kinds do not hold them up |
| Nothing at all, or only "no exploration needed" | two of six after 1:43 |
| Only "no scouts" | **nothing**, every order waits for ever |

Then Naval Warfare with one thing taken away, two minutes each, one run each. The Government Center and the Temple are ordered from the first second.

| Taken away | Government Center | Temple |
|---|---|---|
| nothing | no | no |
| all nature within 25 tiles (871 objects) | by 1:30 | by 2:02 |
| only trees, mines and bushes (247) | by 0:58 | by 1:30 |
| only decoration (624) | by 0:58 | no |
| his 14 walls | by 0:59 | no |
| his buildings more than 8 tiles from the Town Center | by 1:21 | no |
| all but his Town Center | no | by 2:02 |

So he lacks free ground. A villager who walks far does not count as an order that waits: a Storage Pit 55 tiles away had its place within 5 seconds, and stood after 95. Six chosen points for the orders that hung brought nothing.

**Room for more people by a trigger.** The Nubians of Egypt 9 have 9 people and no room. Two of their ships were sunk. Before the change they built none again in 2:40, after it one at about 1:40. The Libyans of Egypt 8 helped themselves with Houses before, and are two villagers ahead now after 5:44. Your own room stays the same.

**How much ground a building needs** stays open. In towns shut in by trees, no Temple found a place in squares of 3 to 12 free tiles, and no House in 2 to 10, by the free order or at a point. Something else in such a town stops it, perhaps ground that nobody has seen.

**Later the same day**, on Moderate, from the branches named here:

| What | What we saw |
|---|---|
| Acropolis, mixed waves (4070-mixed) | Good. The first wave leaves at 5:00 with 3 Scouts and an Axeman, and is at your tower by 6:40. Guards kill who comes near |
| Acropolis, guards go home (4070-guards-home) | Good. Eight guards 16 tiles away walk home after 25 seconds. Others chase Bowmen for 20 tiles and are back half a minute later. After a fight within 6 tiles of a post they stay where they are |
| Egypt 11, landing (4070-mixed) | Good. Ships leave at 5:00, the transport is loaded by 6:45, and 4 soldiers and a Stone Thrower land before 8:20. After the transport was sunk he built another by 11:00, and it left by 13:29, **without the Stone Thrower**, which came too late |
| The Conquest of Nineveh | Good. The Wonder is begun at once by two villagers, never more. A dead one is replaced within 17 seconds. The loss of the unfinished Wonder wins. The loss of a finished one and the countdown were not seen |
| I Shall Return | **The attack comes in the first seconds, not in minute 4**, because the two armies see each other. After 1:45 you have 5 of 18 people, and after 4:03 the city is gone |
| I Shall Return, landing due at minute 10 instead of 25, and a town of yours on the far land | Good. Four Scout Ships and the transport are at the beach at 13:49, soldiers land at 14:09, and the transport sails home. No land wave left in the same minutes, so whether boarders stay out of one is open |
| Holy Man, only waiting | Good. War at 11:15, a single Axeman at your Priest at 13:23, and you are defeated by 13:47. Our hint about Diplomacy is on the page of hints |
| Vengeance | At first the view opened in the ruins, your six Bowmen in the city died in 20 seconds and the Looters burned the villages. **Changed the same day and seen again:** the view is on your villagers, the six belong to nobody and stand unharmed, all six join when your men come, and the northern village still stands at 5:54. A trigger for the joining first fired by itself, because your flags stood in its area. It asks for people now |
| Vengeance, ships of the purple Hittites | **Not seen in the game.** In the model, with no fight and wood as it assumes it: the first ships leave at 22:30 on Easy (1), 15:00 on Moderate (2) and 11:16 on Hard (3), then grow to 4, 6 and 8. To see: that it builds its Docks on the water beside its camp, how many ships arrive and at what of yours |
| Vengeance, the patrol of the Hittites | **Not seen in the game.** In the model, with no fight: 3, 4 and 5 soldiers by level walk all six places of the round at minute 10, 20 and 30. To see: that they walk it and do not bunch up at a Dock, that a chase of your ship ends, that they come home when you attack the town |
| Vengeance, landings of the Hittites | **Not seen in the game.** In the model, with no fight: the first landing leaves at 33:12 on Easy (4), 22:12 on Moderate (5) and 16:32 on Hard (5), for the beach at (36, 93). To see: that the ship gets there past the Looters' islands, where the men step ashore and whether they reach your camp |
| The Great Hunt | Good. The view is on your soldiers, the villagers join, and the camp becomes yours: in its old look from about 6 tiles, in your own look from 4 |
| The Caravan | Good. When all your people are dead you lose at once, also with Houses left |
| The Tigris Valley, only waiting | Good. Elam builds its Dock by 2:00 and a transport by 4:12, loads from 15:15 on, and lands at 17:02. You are defeated by about 18:00. Mari's scout lies at your coast from 12:36 on. The treasures and Mari's landing were not seen |
| Lord of the Euphrates, only waiting | Good. The first wave of the north is at your Barracks at 9:05, and you are defeated by 14:50, before the west lands |
| Lord of the Euphrates, landing due at minute 8 instead of 15, and no attack from the north | Good. The transport and a warship leave at 8:50, and at 9:17 five soldiers are ashore while the warship shoots. The transport is back at its Dock at 11:34. The Stone Thrower did not come, and no second landing by 13:51 |
| Alexander the Great, guards go to the nearest post (4070-guards-home) | Good. Three guards were back within 20 seconds, the game stayed smooth. A man set almost midway between two posts, 10.6 and 12.0 tiles, went to the farther one. Nobody remembers his own post, only the nearest counts |
| Alexander the Great, what the opponents order | Good, everything stands. Only the Academy of Lydia was missing at the start, and it was built between 6:52 and 7:40. A count of the Greek missions 3 and 5 is still to do. In mission 3 you are defeated after about 1:35 when you only stand still, so give your people a shield for that test |
| Siege in Canaan on **Hard**, to 33:28 | The upgrades come: better archers by 23:08, swordsmen with shields by 28:34, armoured ones by 33:11, and the Iron Age at 29:50. The second Archery Range stands at 18:04. New kinds are late: Stone Thrower 28:21, Chariot and Chariot Archer 32:15, War Elephant 33:27. He has almost no food until minute 21, while 3000 wood and 3000 gold lie unused, which we take for the reason. In 33 minutes he takes only 10 of your 15 people, with 60 soldiers at home |
| Siege in Canaan on **Hard**, more Farms (4070-food), to 31:12 | Better. 15 Farms at minute 15 and 18 at minute 18, 905 food at 19:24, and the Iron Age at 22:50. No Chariot at 23:22, five at 28:12, so the first comes at least four minutes sooner. At 31:12 he has 7 Chariots, 6 Chariot Archers, 3 Stone Throwers and 4 War Elephants, but only 13 Bowmen and 12 swordsmen. Two Stables stand from the start, so they were not what the Chariots waited for |
| A Wonder of the World on **Hard**, to 36:37 | Good. Six voyages leave, at 5:40, 11:15, 16:40, 23:30, 29:35 and 34:50. In 35 minutes he spends 1200 wood and 560 gold, so he can go on for more than an hour. Once the Stone Thrower came 20 seconds too late for its ship. Voyages with fewer buildings, and Moderate, were not seen |

**Changed after this look, and not seen since:** the Persian Army and Eber-Nari gather for their Wonder before its minute. Lower Egypt has a farm for each villager who gathers food. The hint names whom it is about. `waves meet` shows a line when a man has fallen, and is good at 2:00. A rock takes one of two pictures by its place, and the cracks of the terrain are left out. A town of nobody is handed over by areas that follow its camp, joined by "or", in place of one rectangle.

### The fourth look

On 2026-12-27, build 101.103.57257, level Hard. Maps 5, 8, 7, 2 and 6 of the suite ran at normal speed. **This counts for nothing either**, but several faults came out of it, and all lines of the table at the top are good after their repair, each in one run.

| What | What we saw |
|---|---|
| landing, again and again | On the old state 3 went aboard, not 5. The game takes the number of a goal as the count of a group ([F-0046](../../research/findings/F-0046-a-group-takes-the-number-of-a-goal-as-its-count.md)). For the same reason the first waves of mixed armies were about twice as large as their settings. After the repair 5 sail, then 4 |
| landing and land waves | Nobody left on foot, because the wave picked those who were ashore already. After the repair the four at home leave at minute 2 |
| mixed wave | Good. Four Clubmen and two Bowmen came |
| provoked | Nobody left after the hit. A goal begins with -1, and the script waited for a 0. Repaired |
| rival | Your House stood where the Clubmen could not see it. The test now has it beside their camp |
| tour | The first two stayed at the first place. A wave that sees nobody for about 20 seconds goes on now |
| train a Trireme | None came by its own id. Asked for the Scout Ship, the Dock builds one |
| Dock by a script | None came on a shore of grass that nobody of his saw. At a beach that he sees, a Dock and a warship come in the Tool, the Bronze and the Iron Age |
| Wonder when told | FAILED at first. The test had no trees, and houses and farms took the wood. With trees he begins it in minute 7. The line still failed, because a trigger counts a building only when it is finished. It looks at his gold now |
| escort, reinforcements, waves meet, tribute count, scout, nearest first, train after upgrade | good |
| nobody's soldier, two at once | FAILED: the person did not get him. The line for the other sides is good, so who comes first seems to matter. We have no earlier result of this line |
| Objectives | Good. Each has a checkbox, it is ticked and unticked, and counters follow ([PT-20261227-01](../../research/playtests/PT-20261227-01.md)) |
| Discoveries of Egypt 3 | Good for the one that was tried: the picture of Ruins, found at about 3 tiles, and a count of 5 |
| The first wave of The Siege of Athens | About 15 Phalanxes before the repair and about 9 after it. The setting for Hard is 9 |

### The fifth look

On 2026-12-27, build 101.103.57257, level Hard, speed Fast. A first look at the seven campaigns that nobody had seen in the game: start, objectives, and the first two minutes. It stopped early, so most of it is still to do. **This counts for nothing either.**

| What | What we saw |
|---|---|
| The campaign maps of the seven | Good. Each shows its title, its map, and the pin of its first mission |
| Holy Man, from the campaign | Good. The slide has text and a picture, the Priest stands in the middle, and the loss text comes after leaving |
| Missions 2, 6 and 7 of Voices of Babylon | Good. No script error, the right colors, objectives with checkboxes, normal rocks |
| Mission 5 of Voices of Babylon | It starts, but the camera stands at one of your flags, about 100 tiles from your eight soldiers |
| The first wave of mixed kinds in mission 3 of Reign of the Hittites | Good. It leaves at about 11:15, chariots ahead and men on foot behind |

The camera seems to start at your Town Center, or without one at the first object of yours in the file. By that rule four more missions start far from your army: Enemies of Rome 1, Glory of Greece 3, Imperium Romanum 3 and Yamato 3. None of these four was looked at for it.

**For the next look:** without a Town Center your first object in the file is now your hero, or the soldier nearest to the middle of your army, and the scenario's own start view is set to the same place. Start Voices of Babylon 5, Enemies of Rome 1, Glory of Greece 3 and Imperium Romanum 3: the view should open on your soldiers (in Enemies of Rome 1 on Hannibal). In Yamato 3 your first object was a Priest already and nothing changed, so say where its view opens. Where the original opens is not in what we keep of it, so also say it when a mission now opens somewhere else than you remember, such as Voices of Babylon 4, which opened on the Market.

Left: missions 3, 4 and 8 of Voices of Babylon, every mission of the other six campaigns, when a Dock and its first ship come, and the moments in Yamato 4, Yamato 6 and Actium.

## What the tests answer

| Try | Question | Tests | If not |
|---|---|---|---|
| 1 | Do soldiers obey triggers while our own AI script runs their town? | orders beside a town | The script attacks by itself and triggers only allow it, or triggers place the soldiers |
| 2 | Does a garrison without villagers sit still, fight back, return, obey and stay in the game? With no AI, with an empty script, and with our guard script. Does one Priest alone keep a player in the game? | garrison (3), one Priest | Each player gets a building that keeps it in the game |
| 3 | Can villagers without a town found one in the Stone Age, and a converted one too? | town by a script, town by order (2) | A trigger switches the Town Center on, or gives it |
| 4 | Does a War Chest change sides, walk on our order and count at the goal? Can it be taken back? | War Chest | A trigger changes the owner, and protects the chest |
| 5 | Can an army on trigger orders open a closed wall? | wall, by trigger | The siege of Kadesh aims at the towers and the villagers outside instead |
| 6 | What does a limit stop, when nothing, one or only the first form of the Archery Range is off, and one stands? And a forbidden age? | no limit, range off (2), only first form off, Iron Age off | What stands gets a substitute, or the limit gets one more id with its reason |
| 7 | Can our script open a wall? | wall, by our script | Triggers name a piece of the wall |
| 8 | Do villagers leave the fire of a tower and of archers, and work elsewhere? | villagers under a tower, villagers under archers | Triggers send them away |
| 9 | Which level of difficulty do a trigger and a script see? The map runs once for each level | level of difficulty | The settings come from what the game shows here |
| 10 | Who gets what belongs to nobody? | the tests of [nobody's things](#what-belongs-to-nobody), one who resigns | A trigger gives it to the person |
| 11 | Can sources last longer at a slightly lower income? | [wood, gold and food that lasts](#sources-that-last-longer) | We take the trigger out again, and say so in the rules |
| 12 | Can Chariot Archers of our script shoot and keep their distance? | [harasser](#a-harasser) | Triggers send small groups that come and go |
| 13 | Does trade work, by land with an ally and by sea with a neutral player? Do neutral soldiers leave each other alone? Does a ship sail over a beach? | trade (2), neutral players, ship over a beach | The missions name what does not work |
| 14 | How do soldiers of a computer player get ashore? | [landing](#landing) (5) | The substitute, if it is good |
| 15 | Does a trigger see that somebody paid what he was asked for, and what does it cost him? | tribute | [Coup](rules/yamato/6-coup.md) asks for something else than gold |
| 16 | Does a trigger see a defeat when the last man dies, the end of an alliance (neutral and enemy, and not before), and whether a building is finished? | one who loses all, end of an alliance, foundation | Triggers look at every single object, or at the owner's stock |
| 17 | Which id does a trigger see for towers and swordsmen from before and after their technology ([F-0010](../../research/findings/F-0010-upgraded-units-keep-their-id.md))? Does our way to count them work? | better by technology | The goal names every id |
| 18 | Do the 2000 years of a Wonder run again from the start when it fell in between? | time begins again, which counts by a variable | The missions say that a Wonder may win too early |
| 19 | Do warships of our script leave as a wave and find a boat? Naval Warfare, Trade, The River Outpost and A Wonder of the World need it | fleet | Triggers send the ships |
| 20 | Does our script build a Dock and a warship? Yes, at a beach that he has seen | Dock by a script | The Dock stands from the start, and the document says so |
| 21 | Does a scout of our script go from place to place, and wait? | scout | Triggers lead him |
| 22 | Does a soldier with the order to stand let a foe pass at 2 tiles, while one without it runs? | stands still | Nothing in Egypt any more: the owner took the order from the Raiders of Skirmish. It still counts for Ave Caesar 3 |
| 23 | Does a Priest convert a Stone Thrower? | Stone Thrower converted | A trigger gives it to you when your Priest is beside it and no Libyan is |
| 24 | Does our script build a Wonder when a trigger tells it, and fetch the stone for it? Also: does its count of Wonders leave out one that is only ordered? Alexander the Great rests on it | Wonder when told | A trigger places the Wonders, one after the other |
| 26 | Does a script still train by the first id after an upgrade? | train after upgrade | The script names the later id |
| 27 | Which soldiers leave first? The Scouts of Tiryns should | none yet | A wave names them |
| 28 | Does a wave take the soldiers who are nearest to its goal? | nearest first | The Spartan camps leave mixed |
| 29 | Does a script train a Trireme where every technology is known? By its own id none came in 5 minutes, on 2026-12-27. Asked for the Scout Ship, the Dock built a Trireme | train a Trireme | The missions ask for the Scout Ship already |
| 30 | Do the waves of two enemies fight when they run into each other, though both march for you? | waves meet | A wave looks for the other enemy too |
| 31 | Does a [Map Revealer](design.md#who-comes-over-the-sea) of a trigger show its owner your water while you see nothing of it, and can nothing of yours attack it? Is its owner still defeated when his soldiers and villagers are gone? | none yet. In Naval Warfare: ships of the enemy come to your Dock at minute 10, and more than two of them | One ship scouts, and nothing else shows him your water |
| 32 | Which buildings of a found town come anew with your look? Measured on 2026-12-27: remove and create in one trigger works for Houses, a Town Center and a Barracks, and also where a soldier stands, who is then shut in. The Dock of Crete came back and trains. A Dock on water alone was removed and none came. With a trigger for each building, The Conquest of Crete was right: all came, Greek, on their places, changed with a later Iron Age, and the Town Center and the Dock trained. Found after the Iron Age and the tower technology, every building came in that form, the Guard Towers as Ballista Towers. The town of Caesar's Revenge came Roman, and its Dock trained. Open: the Dock of The Year of the Four Emperors, and the look of walls | none yet. In The Conquest of Crete: a Greek town of the Bronze Age, whose Town Center trains | Walls change hands and keep the look of nobody |
| 33 | Do opponents now reach their numbers ([F-0048](../../research/findings/F-0048-a-count-of-one-unit-id-counts-its-whole-line.md))? | none yet. In Naval Warfare on Moderate: 7 Scout Ships of the Libyans | The count of a kind takes another id |
| 34 | What takes the land, so that a town finds no place for a building ([F-0049](../../research/findings/F-0049-a-building-order-without-a-place-blocks-its-kind.md))? In Naval Warfare it is lack of free land, and the reset alone gave 44 people in place of 40 | none yet. In Naval Warfare on Moderate: whether trees or decoration within 25 tiles of the town are what is in the way | The land of that town is too tight whatever stands on it |
| 35 | Do two villagers of a script stay on the Wonder, is a dead one replaced, and when does it stand? | none yet. In The Conquest of Nineveh: it is begun in the first seconds, and stands after about 44 minutes | A trigger places the foundation |
| 36 | Does the room for people that a trigger adds let a computer player train, and does his script count it? | none yet. In The Conquest of Nineveh: a second villager and more are trained in the first minutes | Houses stand on the map from the start |
| 38 | Do guards go back to their post after a fight, while waves and boarders go on ([guards_home.py](src/ror_missions/guards_home.py))? | Acropolis: guards 16 and 20 tiles away walked back 25 seconds after the fight; no landing was run. Open: in Greece 8 or Egypt 12, does a guard drawn off one post go back to that one, and does the game stay smooth? | The game does not give the mark of a group to our rule |
| 39 | Do villagers change over to what is short, and do the farms find room ([gatherers.py](src/ror_missions/gatherers.py))? Nothing is claimed about his army: no model follows his wood | One match of an older rule, in Siege in Canaan on Hard: first Chariot between 23:22 and 28:12 (before: 32:15), but 13 Bowmen and 12 swordsmen at 31:12 against 33 and 19. Note food, wood, gold and Farms every 5 minutes, the first Chariot, the army at 15, 25 and 31 minutes, and from minute 28 his Archery Ranges, Barracks, Stables and whether they stand idle. Version 634 against the one before, a match each on Hard: the waves the same, 77 soldiers in place of 67 at minute 32, the first Chariot at about 30:30 in place of none by 35 | His army of minutes 10 to 20 is weaker than before, villagers at the food stand without a Farm, or the shares never change |
| 40 | Does a thrower that stands before a wall read as doing nothing (`object-data-action` -1), and is it then told to attack the wall ([siege-walls.per](src/ror_missions/scripts/general/siege-walls.per))? Assumed: throwers stop where they would shoot, and F-0014 tested no siege weapon. Does it keep shooting, when the wave sends it on again 6 seconds later? | none yet. In Jinshin War on Moderate: kill the riders of the wave of 12:40 before your wall, leave the two Stone Throwers, and count their shots | It stands as before: it reads as doing something, or the next order stops it before it shoots |
| 41 | Which conditions heed the flag "inverted" ([F-0050](../../research/findings/F-0050-own-fewer-objects-does-not-heed-inverted.md))? | On 2026-12-28, build 101.103.57257, nine lines were good after 1:26: objects in area, destroy object, capture object, accumulate attribute, variable value, variable less, bring object to area, bring object to object, diplomacy state. Played again the same day with the control: `own fewer (must FAIL)` said FAILED, `difficulty level` and `one again` were good. So only "own fewer objects" ignores the flag. On a new build: `uv run ror-missions suite <folder> --test flag`. A line can also say `not measured` | A failed kind is said without the flag, as in [opposite.py](src/ror_missions/opposite.py) |
| 42 | Do the Soga of Yamato 6 eat, and land in fives ([cut_off.py](src/ror_missions/cut_off.py))? | none yet. In Coup on Moderate, move at once: when the first Farm stands, food and villagers every 5 minutes, who boards each voyage and at what minute, and whether anyone stands at (62, 51) after you have moved. Then keep a House on your first side and see that waves by land go on; delete it, see that they stop, and build one again | No Farm by minute 10, a wave at the river after the move, fewer than 4 aboard while soldiers stand at home, or no third voyage by minute 30, or waves by land that do not follow whether you have a building on your first side |
| 43 | Do the waves of Hard grow after minute 20, and can they still be beaten ([surplus.py](src/ror_missions/surplus.py))? | none yet. In Siege in Canaan on Hard: count each wave from minute 18 to 45. Expected about 15 at 22:35, 19 at 27:05, 21 at 31:35 and 24 from 36:05; before minute 20 they are 8, 10, 12 as they were. Without the limit by time it sent 21 at 22:37. Note also when it reaches the Iron Age (27:45 last time) and has 8 Chariots, 8 Chariot Archers, 3 Stone Throwers and 5 War Elephants (37:38 last time). Its fifth wave left 15 minutes late, because survivors of the fourth stood at shielded Houses, which you do not have | A wave before minute 20 differs, one is larger than 24, or the town is left without soldiers |
| 44 | Do those whom a ship has landed go on when they have nothing to do ([landing.per](src/ror_missions/scripts/general/landing.per))? | none yet. In I Shall Return on Hard: let the landed destroy your Town Center, with two villagers 10 to 20 tiles away, and watch for 3 minutes after the ship has turned back. Note also a Stone Thrower that shoots, and whether one is aboard each voyage | They still stand, they turn to and fro, a thrower stops shooting to walk, or a soldier of the town leaves it |
| 65 | Does your Priest convert at once in Holy Man, though each town still calls you an ally (war.py, gone)? | Not needed any more since 2026-12-29: you and both towns start as enemies (#4310) | none |
| 66 | Does anybody of the towns go for your lone Priest before the war, and does he convert anybody by himself? | Not needed any more since 2026-12-29: you and both towns start as enemies (#4310) | none |
| 67 | Does the war begin with the right town, and only with it? | Not needed any more since 2026-12-29: you and both towns start as enemies (#4310) | none |
| 68 | Do the Akkadians come only after their war, and the Sumerians 5 minutes after theirs or at minute 12? | Not needed any more since 2026-12-29: you and both towns start as enemies (#4310) | none |
| 70 | Does the Persian Army of Alexander the Great have its Wonder's site at minute 20, and Eber-Nari at minute 25? (wonder_price.py, wonder_sites.py) | none yet at these minutes. Seen before, version 716 on Hard: the Persian site came 9 minutes after its time. In Alexander the Great, on any level: the message and a site at 20:00 to 21:00 and at 25:00 to 26:00, also when you destroyed Lydia's Wonder early | No site a minute after its time: the price was there, so it is the place or the order. Read its stores then. A site before 20:00: something still moves the minute |
| 71 | Does the message come when an enemy begins a Wonder, and does the goal of the three enemies stay open until both builders have begun theirs? | none yet. In Alexander the Great: destroy Lydia's Wonder early. The goal has no tick until after minute 25. At the Persian site the message stands in the middle of the screen | No message with a site there, or a tick while Eber-Nari has begun none |

Open, not changed: the eighth villager also holds back the first Farm of nearly every other town, because almost all start with fewer than eight. No town starts without a villager any more (#4287). To measure, a match each with and without on Moderate for two towns of different starts: the minute of the first Farm, food, wood and villagers every 5 minutes up to minute 20, and the size and minute of the first three waves.
| 44 | Does a condition on a dead object spoil the whole trigger, also in one branch of an OR? Seen on 2026-12-28 in The Caravan ([F-0051](../../research/findings/F-0051-a-condition-on-a-dead-object-spoils-its-trigger.md)). The map `flag` asks it again | flag: one of two is dead | No OR of the missions names an object; each is counted by a trigger of its own |
| 45 | What does `object-data-group-flag` read of a man whose mark was taken off ([mark.py](src/ror_missions/suite/mark.py))? | One run on 2026-12-28: never marked -2, marked 5, taken off -2, group made anew without him 5 ([F-0052](../../research/findings/F-0052-a-new-group-leaves-the-number-on-who-is-left-out.md)). So the scripts take a number off before a group is made anew, and the map now expects 5 in the last line | `never marked` or `marked` is not good, which says that the reading is wrong. `taken off` or `group made anew` FAILED says that such a man does not read -2 again |
| 46 | Why did the first crew of I Shall Return stand from 28:33 to 45:03, when the second went on? Their places say that they had the mark of a landing and got the order to the goal every 20 seconds | Two matches with these values on 2026-12-28. At the beach a War Galley of the escort lay across the way out: the man stood with a way barred and walked with it free. At the goal he read 4 and 600 from 15:50 to 18:47 and never -1. So ships wait off the beach, and who has arrived is as free as an idle one | Flag 4 and an action other than -1 for minutes: the order that comes again keeps him from being idle |
| 47 | Why does a transport lie at its Dock for minutes while its escort is at the beach? The script sends the escort by the clock, 60 seconds after the call, whether or not anybody is aboard or the ship has left | One match on 2026-12-28 on Hard: picked at about 19:00, all aboard at about 20:00, ashore at about 21:10, and the next two at about 29:10 and 38:00. The wait until 27 minutes of two earlier matches did not come back and is not explained | Nobody aboard 60 seconds after the call: the time to board is too short, and the next call comes 5 minutes after the voyage ends |
| 48 | Do the posts call each other (neighbours.py)? | Seen on 2026-12-28 on Hard and Moderate: the two at (72, 35) come and go home, a visit at (40, 75) called more than eight, a soldier left at a cleared post kept nobody away, and on Moderate nobody came. Who comes home stands in one clump. To see it again: In The Canyon of Death on Hard: fight the post at (86, 34) as at 0:40, and watch (72, 35). Then walk away, and count both posts a minute later. Then leave a soldier at a cleared post while you visit another: who came there goes back. Once on Moderate: nobody comes | Nobody comes, those who came do not go back, or men leave their posts before any fight |
| 49 | Do attacks now come as often as the economy pays for, and does a wave leave past survivors (settings.py, waves.py)? | One match of Siege in Canaan on Hard at a38f749 (version 704), 2026-12-28, your buildings shielded: 8, 10, 12, 14 and 16 left at about 9:20, 11:50, 14:10, 16:50 and 19:45, then 19 at about 24:15 and 19 at about 28:25, with 59 and 77 soldiers at home. In Acropolis 5 left at about 3:50 and 8 at about 8:20, and no third by 10:00. In Naval Warfare 3 ships of 19 left at about 7:35 and 4 of 20 at about 12:50, not at 10:45, and no third by 17:41, while three lay before your coast and 1712 food, 882 wood and 1316 gold were unused. Not told apart: whether the survivors in a shielded town made the later waves wait  Seen again at version 716 (4d10436), 2026-12-29, on Hard, your town held by Ballista Towers of your own and not by a shield: Siege in Canaan 8, 10, 12, 15, 20, 22, 25, 27 and 30 at about 9:04, 12:04, 14:05, 17:01, 19:08, 21:54, 24:20, 26:48 and 29:13; Acropolis 5, 8, 11, 14, 16 and 16 at 4:12, 6:17, 9:33, 13:19, 16:32 and 19:04; Naval Warfare 3, 4, 5, 6, 7, 8 and 8 ships at 7:47, 11:37, 16:11, 19:50, 22:58, 26:08 and 29:51. **The waves now come on time.** | Waves come further apart than 3 minutes for want of soldiers, a town has nobody left at home, or the next wave waits more than 5 minutes for the survivors |
| 50 | Do the towns of Hard raise more buildings that train, and fill them (production.py)? | Siege in Canaan on Hard, version 704: 2 Barracks, 1 Archery Range and 2 Stables until minute 18, a second Archery Range by 18:46 and a third by 23:47, no more to minute 30. Then 77 soldiers and 33 villagers, with 2438 wood and 1592 food unused. A town by sea was not looked at for this | No new building although wood lies there, a building that starves villagers, Farms or soldiers, or Docks that keep the transport from being built |
| 51 | Do the villagers that we added pay for the attacks (economy.py)? | Colonization of Ionia on Hard at a38f749 (version 704), 2026-12-28, to 11:27: 3 Aegean Pirates leave at about 6:00 and 4 at about 8:40, 3 Luwian ships at about 11:15. The Luwians have 32 villagers and 32 soldiers then, the pirates 38 villagers, and both towns work at minute 5. At version 716 (4d10436), 2026-12-29, on Hard, your town held by Ballista Towers of your own and not by a shield, to 31:48: the pirates send 3, 4, 5, 6, 7, 8 and then always 8 from 6:11 to 31:15, the Luwians 3, 4, 5, 6, 7, 7 and 7 from 11:17 to 29:15, and their transports land men at about 15:40, 22:50 and 29:40. **The attacks do not shrink.** Villagers stop at 41 and 33, and food, gold and for the Luwians wood lie unused. Still open: In a town with more villagers than its sheet says, such as the Luwians of Greece 5 on Hard: note its villagers and the size of each attack until minute 40 | Attacks shrink late in the mission, or villagers stand with nothing to gather or nowhere to build |
| 52 | Do idle soldiers walk to the places of rally.py and leave room there (#4284)? | **They do not.** Version 704 on Hard: in Siege in Canaan the Archery Range at (79, 17) is ringed from minute 8 to 30 and (72, 11) stays empty; in Acropolis they line the Barracks and not (54, 46). Read from the scripts: an old post, where a soldier starts, lies within the 10 tiles of `THERE` of each such building, at (78, 12), (59, 44) and (50, 47), so nobody at the door is called away. That this is the reason has not been tried Then came the gather point, the door rule and the places (64, 7), (54, 24), (74, 16), (56, 44) and (80, 24). With them **they do**, at version 716 (4d10436), 2026-12-29, on Hard, your town held by Ballista Towers of your own and not by a shield: in Acropolis and in Siege in Canaan no soldier stands at a building of the start. But the two Archery Ranges that Canaan raises later, at about (70, 36) and (70, 40), have no place, and up to 13 Bowmen line the two lower sides of each from minute 13 on | They stay around the building that trained them, walk back to it, or stand in the way of villagers at the place |
| 53 | Do the further Farms get built, and do food gatherers then work (gatherers.py)? Does the search for food find berries and animals, and are Farms taken out of it by their class? | Siege in Canaan on Hard, version 704: Farms 0 at minute 4, 5 at 8, 11 at 13, 22 from minute 21 on, with 33 villagers. Nobody seen idle in the town at minute 30. At version 716 (4d10436), 2026-12-29, on Hard, your town held by Ballista Towers of your own and not by a shield, Farms stop at 11 from minute 9 to 29, food stays under 500 and wood grows to 6569. In Naval Warfare the reverse: 13 Farms, food 2931 and gold 1701 at 30:57, and wood never above 135. The gatherers were not counted, and no hunter was seen. Still open: A town on Hard at minute 30: Farms and berry bushes together about as many as food gatherers | No Farm is added although villagers stand idle, or Farms are added beside full bushes, or wood runs out for ships and Houses |
| 54 | Does the counter of a Wonder show, and does Clear Timer take it away (countdown.py)? That a Display Timer shows and counts seconds was seen in [the sixth look](#the-sixth-look), Clear Timer was not | Alexander the Great on Hard, version 704, 2026-12-28: the red line stands at 0:08 with 992 seconds and counts each one. Lydia's Wonder was removed by a trigger at 1:40, and at 1:41 the line was gone and stayed gone. **Clear Timer works**. Left alone on 2026-12-29, the counter ran to 0 at 16:40 and you were defeated. A finished Persian Wonder, set by a trigger, brought its message and its own line with 980 seconds, and both went with it | The line stays after the Wonder has fallen. Then `CLEAR_TIMER_WORKS` in countdown.py is set to False, which shows the same timer anew for 1 second in place of clearing it. No line at all: the line of the years among the objectives comes back |
| 55 | Do the Map Revealers of a trigger show you the Wonder of an enemy, also where triggers searched for it (wonder_sight.py)? | Alexander the Great on Hard, version 704: the patch round Lydia's Wonder is there at 0:08. After the Wonder fell it does not go grey on the minimap: the other buildings stay red there, and only the Wonder is gone. Seen on 2026-12-29 (versions 716 and 725): in the big view the place goes grey, and only the ground as you last saw it stays. A finished Persian Wonder, set by a trigger, shows a clear patch at once, and the game does not stutter. Its own towns begin it late: no Persian Wonder was finished by 23:45. Still open is one that they build themselves. The look was: In Alexander the Great: in the first seconds the minimap shows a clear patch around Lydia's Wonder, and after about minute 14 on Moderate one around that of the Persian Army when its counter appears. Destroy a Wonder: its patch goes grey | No patch, a patch without the Wonder, or a game that stutters when a Persian or Eber-Nari Wonder is finished |
| 56 | Does `action-gather` set the gather point of a training building, so that new soldiers walk there (#4284)? | Seen at version 716 (4d10436), 2026-12-29, on Hard, your town held by Ballista Towers of your own and not by a shield: at the Barracks and the Archery Range of the start of Siege in Canaan nobody stands at minutes 6, 10, 14, 19 and 29. At buildings raised later it is not set, see 52. The look was: Siege in Canaan on Hard, minute 15: nobody trained stays at the door of a Barracks or an Archery Range | The row at the door stays and new soldiers do not walk off |
| 57 | Do the towns marked `crowded` go on training when they are rich (room.py)? | Seen at version 716 (4d10436), 2026-12-29, on Hard, your town held by Ballista Towers of your own and not by a shield: the Libyans have 22 villagers at 17:14 and 27 at 30:24, 41 soldiers, and a wave every 3 to 4 minutes. Canaan has 33 villagers from 12:04 on and never more, with 97 soldiers at 29:13. The look was: Naval Warfare on Hard: at minute 17 the Libyans have more than 16 villagers and ships leave about every 3 minutes. The same look at Siege in Canaan | They stay at about 40 people with food and wood unused: then room was not the reason |
| 58 | Does Lower Egypt of Farming need as long for its 2000 food as before, now that it starts with 8 villagers and 3 Farms (#4287)? By the sum of [race_model.py](tests/race_model.py): minute 62 on Easy, 42 on Moderate and 32 on Hard, as with the old start | **Closed, 2026-12-29: Lower Egypt wins by no food any more (#4333).** Seen on Moderate at 4d10436 (version 716), 2026-12-29: **the end comes as the sum says, at about 42:15, and you are defeated. The way there is another one.** With 16 villagers and 9 Farms from 5:25 to the end he has 1700 food at 10:38, about 280 a minute, and holds 1700 to 1900 until minute 40. Attacks of 3, 4, 5, 7, 8 and 8 were seen at 10:38, 14:06, 18:24, 26:02, 35:36 and 40:22. The look was: In Farming on Moderate, leave them alone: the food of their line at minutes 14, 21, 30 and 40, their villagers and Farms at minute 5, and the minute of their 2000 | They have it more than a few minutes before minute 40, or their attacks come larger or sooner than before |
| 75 | Does the food of Lower Egypt rise evenly now, and do its villagers walk between the Farms and the trees without losing their harvest ([race_model.py](tests/race_model.py) runs its rules)? | **Closed, 2026-12-29: Lower Egypt wins by no food any more (#4333).** Seen at ab8d74c (version 758), 2026-12-29, on Moderate to 25:59, left alone: the line shows 200 from 5:37, 0 from 12:12 to 15:14, then 400 at 17:03, 500 at 19:45, 700 at 21:07, 600 at 23:18 after a wave was paid, 800 at 25:03 and 1000 at 25:59. He begins to save at minute 14. He stands at 16 villagers with 9 Farms from 5:10 on, and his wood grows unused to 5141. Not seen: minutes 30 to 40 and the loss. The look was: In Farming on Moderate, leave him alone: the line at minutes 10, 17, 20, 25, 30, 35 and 40, and the minute of the loss. His food is expected at about 0, 250, 500, 1000, 1250, 1500 and 1750, which the line shows in full hundreds, and the loss at about 41. His waves as before | The line passes 200 before minute 14, stands still for more than 6 minutes after it, or lags by more than 500; or he is done before minute 40 |
| 76 | Do the Gutians of Raid on Babylon live now (#4319)? By [race_model.py](tests/race_model.py) their first wave leaves at minute 18 on Easy, 12 on Moderate and 9 on Hard, or 14 on Hard when they lose their food and their Axemen early | Seen at 71856a0 (version 787), 2026-12-29, on Hard to 19:17, with every other opponent, your soldiers and your towers taken away and the captives freed at 4:00: 21 villagers at 9:48, 42 people at 11:28, waves of 4, 5 and 6 at about 9:05, 13:31 and 18:10, the size of the second read from the soldiers at home. Versions 758 and 775 sent none, because he forgot a villager whom he no longer saw. When he loses his men early he does not recover: 6 to 9 villagers and 14 to 34 food from 6:54 to 13:54, while his wood goes to 591. Not seen: a wave that reaches your town. The look was: Raid on Babylon on Hard: their food, villagers and Farms at minutes 3, 6 and 10, where the Market stands, and the minute of their first wave. Then free the four villagers at (113, 28) and walk through their land | Food stays at 0 and no Farm stands after minute 6, no wave by minute 14, or the Market or a Farm shuts a way or the captives in |
| 77 | Does Ramesses go on attacking (waves.py, stuck.per)? | Seen at a771f63 (version 718), 2026-12-29, on Hard to 39:30: Ramesses sends 15, 17, 24, 27, 37, 32, 33, 38 and 25 at 11:39, 14:51, 18:18, 22:06, 25:16, 29:00, 32:18, 35:54 and 39:22. Nobody was seen to stand idle at a wall. The War Chest of Re Division has no guard from its second wave at 8:36 on, that of Ramesses none at any time. Lydia of Alexander the Great had the same fault: its five guards left with the wave of 12:10. At 577dfbe all five stand there until the end at 16:40, through waves of 5 and 6 and a third by 15:14. The War Chests of Kadesh were not looked at again. Seen again at b3f189a (version 769), on Hard to 26:15: 15, 17, 22, 33 and 19 at about 11:25, 14:45, 18:25, 21:50 and 25:20. At ab8d74c (version 758) the guards of both War Chests stand on their spots from 2:00 to 14:15. The Re Division has 13 to 75 wood from 3:00 to about 18:00, and sends its waves all the same. The look was: The Battle of Kadesh on Hard to minute 40: a yellow attack about every 5 minutes, and nobody of yellow stands before your wall or the water for more than a minute without shooting | No attack for more than 10 minutes, or soldiers who fight are called home |
| 78 | Does Babylon train from what its buildings bring, and do its raids come late (raids.py)? | Seen at 577dfbe (version 720), 2026-12-29, on Hard to 29:10, one raid: he trains one man about every 1 to 4 minutes, from 12 people to 20 at 17:39, and then no more. They wait in one group at about (67, 120), the doors and the road stay free, and the men south of the War Chest stand there all the time. 3 leave at 25:01, are outside the walls at 25:37, and the game says that Babylon attacks you at 27:40. Not seen: the way through the gap, the fight at your camp, the way home, a second raid. Seen again at ab8d74c (version 758), on Hard to 26:52: 3 of 26 leave at 25:05 and are on the road north at 26:52, and the guards of the War Chest stand still from 2:08 to 26:26. The look was: Raid on Babylon on Hard to minute 40: a few soldiers come at about minute 25 and every 6 minutes after, the War Chest stays guarded, and they walk out through the south wall | Nothing is trained, they stand at a wall, or the city is left empty |
| 79 | Do the guards stay where they guard (sentries.py)? | Seen at ab8d74c (version 758), 2026-12-29, Alexander the Great on Hard: Lydia's guards stand in the town at (129, 55) from 2:24 to 23:22, through six waves. The Wonder itself had been taken away at 1:00. Not seen: that a dead guard is replaced. The look was: The Siege of Athens or Greece 8 on Hard past minute 20: the soldiers at each Wonder stay, and one who is killed is replaced by one who walks there | They leave with an attack, walk off, or nobody replaces them |
| 80 | Do raiders take turns and give up at a wall (raids.py, stuck.per)? | none yet. Raid on Babylon on Hard to minute 45 with a wall across the way: a second raid leaves while the first is out, and each walks home after about a minute of standing | No new raid, raiders stand at the wall, or a fighting wave walks away from a building |
| 81 | Do those still out follow the next wave (following.py)? | none yet. The Siege of Athens on Hard: men of the first attack who live when the next leaves walk on with it | They stand where they were |
| 82 | **Look first in the next match:** does a wave leave on time AND do the guards stay (sentries.py, group 0)? That a man without a mark reads -2 is one look (F-0052) | **Both do.** Seen at ab8d74c (version 758), 2026-12-29, on Hard: in The Battle of Kadesh, Raid on Babylon and Alexander the Great the waves leave and the guards stay on their spots. Not seen: the way back after a fight. The look was: The Siege of Athens on Hard: the first attack leaves at its minute, the soldiers at the Wonder stay when it does, and walk back after a fight | No wave leaves (a man without a mark reads 0), or the guards leave with an attack or stay where the fight was (group 0 gives no mark) |
| 83 | Do buildings that he raises himself send their men on (built_later.py)? | none yet. Siege in Canaan on Hard to minute 15: at Archery Ranges that were not on the map at the start, new Bowmen walk to a gather place | They stand along the sides of the new building |
| 84 | Does a town of Hard use what lies unused (gatherers.py)? | Seen on Hard, 2026-12-29. Siege in Canaan at 0be77b0 (version 739) to 31:10: 22 Farms, at most 2539 wood in store, waves of 10, 12, 15, 20, 22, 25, 32 and 28. Naval Warfare at the same state was still poor, with 14 or 15 villagers from 8:03 to 14:53. At 9614030 (version 775) it has 21 villagers at 11:07 and 35 at 17:21, and wood is never 0. The look was: Siege in Canaan and Naval Warfare on Hard to minute 30: note food, wood and gold, his villagers, Houses and soldiers at 10, 20 and 30 minutes | One store grows past 2000 while another stays under 300, or he stops training with room left |
| 85 | Do the Gutians live on the food of their buildings, and does each Farm have its farmer (#4319)? | Seen in part at 71856a0 (version 787), 2026-12-29: see row 76 for the food, the villagers and the waves of a town left alone. The farmers were not counted. The look was: Raid on Babylon on Hard, once left alone and once with towers beside their berries until minute 10: food, villagers, Farms and farmers at minutes 5, 10 and 15, and the minute of the first wave | No wave by minute 12 left alone or by minute 24 with the towers gone at 10, or a Farm with nobody on it while another is laid |
| 86 | Do Eber-Nari and the Persian Army of Alexander the Great attack at their pauses on Hard now (#4325)? | Not looked at since the repair. Before it, at ab8d74c (version 758), 2026-12-29, on Hard to 25:34: the Persian Army sends 12 at about 15:00 and 16 at about 24:00, and Eber-Nari 5 at 18:14 and nobody more, with over 3000 food, wood and gold in store. The look was: Alexander the Great on Hard: the minute and size of each wave of both to minute 30, leaving some of a wave alive, and their food, wood and gold at minutes 15 and 25 | A wave more than a minute after the pause (Eber-Nari about 5 minutes, the Persians 4 and a half) once the Wonder is begun |
| 87 | Do those who wait under a flag come (#4321)? | Not needed any more since 2026-12-29: nobody waits under a flag (#4341) | none |
| 88 | Is a soldier who rides off at once made only once (#4321)? | Not needed any more since 2026-12-29: nobody waits under a flag (#4341) | none |
| 89 | Do the Libyans of Naval Warfare have room to the end on Hard now (#4286)? They have no land for Houses, so a trigger gives them room for 81 | **Not to the end.** Seen at 0acf02a (version 791), 2026-12-29, on Hard to 26:33: room is 16 at 15:22, 1 at 18:37, 0 at 19:30, 6 at 20:28 and 0 from 22:34 to 24:04, with 81 people and 1707 wood in store. A fifth House stands at about 24:20, so there is land for one, and room is 0 again at 25:26. Ships leave 3, 4, 5, 6 and 4 at about 7:35, 10:50, 15:45, 19:00 and 25:20, the last pause over 6 minutes. Transports land soldiers at 19:36. The look was: Naval Warfare on Hard: their people and room at minutes 15, 20 and 25, and each ship wave | Room 0 with wood and food in store, or no ship wave for 5 minutes after the last |
| 90 | Does red of The Battle of Kadesh have wood on Hard now (#4326)? It digs no gold, and 60 of 100 villagers cut wood | none yet. The Battle of Kadesh on Hard: red's wood, food and each wave | Wood under 100 for 3 minutes after minute 8 |
| 91 | Does a weak town recover after a fight (#4326)? With no food and wood to spare, some cutters gather food | none yet. Raid on Babylon on Hard: kill half of orange's people early, then its villagers each minute | Food under 50 and 300 wood or more for 3 minutes with the same villagers |
| 92 | Do soldiers at home in Religion walk after the first wave because of the game's help within 25 tiles (#4330)? | two copies of Religion on Moderate, `sn-enemy-sighted-response-distance` 25 and 10, with one Ballista Tower of yours at (45, 46). The chat counts his Bowmen within 16 tiles of home and in all, every 15 seconds. Watch the map where those go who are not in the wave | With 25 about seven walk after the wave and die, and with 10 they stay: the number is the cause. Both alike: it is not |
| 93 | Does Farming go on when Lower Egypt has 2000 food (#4333)? | none yet. Farming on Moderate: the objectives show no line with its food, its farmers stay on their Farms, and past minute 45, or once it has 2000 food, nothing ends. Note its food and wood at minute 40 | A line with its food shows, the mission ends by its food, or its farmers leave their Farms |
| 94 | Does a mission without building go on when every enemy is defeated, until its goal is met (#4343)? | none yet. The Caravan on Moderate, with the enemy taken away: nothing ends until the statue stands in its place | The mission ends by itself, or the goal cannot be met any more |
| 95 | Is a mission lost when the last Transport is gone and nothing can win any more (#4343)? | none yet. The Canyon of Death on Moderate: sink both Heavy Transports once they are yours. The message comes, and the defeat 8 seconds later. The Invasion of Britain: give up your Transports with the Priests alive, and only the message that none is left comes |
| 96 | Is a man whom your Priest converts yours alone at once (#4337, [turned.py](src/ror_missions/turned.py))? The public list of commands says that a group of a script keeps him. It also reports that the owner of a unit of a person that an AI converts does not change for searches, so this look is about the other direction | Seen by the owner before the repair, 2026-12-29, Holy Man, version 930: he stayed under the control of the enemy. Not looked at since. `uv run ror-missions suite FOLDER --test converted` saves two maps to play: convert at home, in a wave, on guard, on the way to a ship, and a warship | A converted man walks on to the target of the wave, home, or to the ship, or a warship stays with its fleet |
| 97 | Does your lone Priest live through the first minutes of Holy Man now that both towns are enemies from the start (#4310)? | none yet. Holy Man on Moderate: walk the Priest past both towns, and note when the first soldiers of either come to you | Somebody of a town comes to the corner where you start before minute 8 |
| 98 | Does nobody fight at the start of The Great Hunt now that the red Elamites are your enemy, and can you still walk past their posts (#4340)? | none yet. The Great Hunt on Moderate: wait 3 minutes without an order, then walk the Bowmen south at a distance from the posts | Somebody fights before you move, or a post comes after you from farther than its sight |
| 99 | Does trade with the Minoans alone win Trade now that the Canaanites are your enemy (#4340)? | none yet. Trade on Moderate: build Trade Boats at your Dock and send them to a Minoan Dock | A Trade Boat is attacked by the Canaanites on its way, or 500 gold and 500 stone cannot be had |
| 100 | Do the groups of nobody of The Great Hunt stand there from the start and join once, each with one line (#4341)? | none yet. The Great Hunt: ride to the five Cavalry, the five Villagers, and the Priest with the two Stone Throwers | A group is missing, joins twice, or a line comes without its men |
| 106 | Does a beaten enemy give up, with the message, and do you win as before (gives_up.py)? | none yet. The message: the suite's `trade with one who gave up` maps at 2:00 (in the first play, at ef65ce5, they had no message of ours; the game's own "<name> resigned." stood in the chat). The rule: in a mission that conquest wins, kill the soldiers and villagers of one enemy and leave his town. After about a minute, and not before minute 5: the message, and with the last enemy the victory. In Alexander the Great, the same must not win | No message: the script does not see what he lacks, or the signal is lost. A victory in Alexander the Great: the game counts his leaving as conquest |
| 107 | What is left of a player who resigned: do his Market, Dock, Tower and Villager stay his, can you trade there, does the Tower still shoot, can soldiers destroy his House? | Seen at ef65ce5, 2026-12-29, Moderate, the suite's `trade with one who gave up, at war` and `at peace`: Dock, Market and Tower stay his and stand. A Trade Cart and a Trade Boat bring gold from both, at war and at peace. The Tower goes on shooting and killing (at peace it is not certain who began). At war soldiers destroyed his House by 4:04, at peace not seen in the time of the test. His Villager stays his | |
| 108 | Do you see the site of an enemy Wonder while it goes up (wonder_sight.py)? | Nineveh: yes with the script's signal, light from 0:11. Alexander the Great: the Persian site was visible from 0:47 with a searched sight that nothing takes away | A dark site: the search fails, and the script must say where it builds |
| 110 | Do the Akkadians of Holy Man attack at minute 6 on Hard, and farm later (#4310)? | A hunting distance of 30 tiles (`sn-maximum-hunt-drop-distance`) did not help: gazelles lived beside the Granary at 14:06, and all villagers cut wood. They now begin with 1200 food. Not seen yet: play Holy Man on Hard to 14:00. A first wave of Clubmen at 6:00, the Tool Age early, then a Market and Farms? Do the Sumerians' waves leave at 9:00 and 12:45? | No wave: the Clubmen or the guards. No Farm: the Market is not built |
| 101 | Can you still take a War Chest, an Artifact or Ruins of a player who resigned? | none yet. The suite's `take from one who gave up` | Not taken: who holds one goes on staying in (gives_up.py). Taken: he may give up |
| 109 | Does a defeat of yours still end the game when the enemy who is declared its winner has resigned (gives_up.py, `NAMED`)? | none yet. A map for the suite: an enemy resigns, then a trigger declares his victory | Not ended: one named enemy goes on staying in for each such defeat. Ended: all of them may give up |
| 102 | Does a transport leave with soldiers aboard (loading.py, #4344)? | none yet. Lord of the Euphrates on Moderate: watch yellow's harbour from minute 15, and count who goes aboard and who comes ashore, for two voyages | It sails with nobody, or it stays although half a ship or more went aboard |
| 103 | Does yellow of Lord of the Euphrates keep few ships (ship_limit.py, #4344)? | none yet. Lord of the Euphrates and The Tigris Valley on Hard: enemy warships at minutes 15, 25 and 35, those that lie idle at home, his Docks, and the minute and size of each ship wave | More than the next wave and seven, more than two Docks raised, or a wave more than a minute late |
| 104 | When does red of Lord of the Euphrates first attack (#4344)? | none yet. Lord of the Euphrates on Easy, Moderate and Hard, your soldiers at home: the minute and size of red's first attack, and whoever of red walks at you before it | An attack before minute 18, 12 or 9 |
| 105 | Do those who are not in a wave stay at home (stay_home.py, #4330)? | Before: seen at version 930 on Moderate, Lord of the Euphrates: a wave of 4, about 14 on the way, 10 lost. The look: the copies `euphrates-before` and `euphrates-after` on Moderate, minute 8 to 14: how many of red cross the ford with a wave of 4, and whether all of its soldiers fight when you attack its town | More than the wave and 2 cross the ford, or its soldiers at home stand by while its town is attacked |

Open in try 39, not changed before the match says so: while villagers from the gold are on the wood, food can stay short for the whole match, because they return only above 500 wood or under 300 gold. With both moves to the food on, Canaan has 20 villagers for 18 Farms.

Tried beside it and dropped: room for all that he wants, by trigger (branch `4070-houses`). He had 10 villagers at minute 30 in place of 27. So his Houses were not what held him: with 67 soldiers and 27 villagers he had more than the 60 that he starts with room for, so he builds them. Probably the added room let soldiers take the food that replaces villagers; that was not looked at. What holds him while resources lie unused is still open.

In the missions, by hand: in Farming, the line of Lower Egypt's food must show one step, and change both ways. Do the line's steps show in the list of goals, and in which order? In Discoveries, do the Libyans stay at their places? In Hunting and Foraging, does a villager offer anything but what the rules name? In The Conquest of Crete, is the whole town yours when you come to it, and not before? In Raid on Babylon and Colonization of Ionia, the same for the buildings of nobody.

Tries 19 to 23 and the fifth test of landing came after the rehearsal, for Ascent of Egypt. Tries 24 and 26 to 30 came for Glory of Greece. [The second look](#the-second-look) says what came out of 19 to 23 and of landing. [The third look](#the-third-look) says what came out of 30, and of a Wonder in a mission. Of the others no result is written down.

The owner says from memory that a converted villager can found a Town Center in the Stone Age (try 3), and that any unit left keeps a player in the game (try 2). By the game's data the first is not so: villagers build the Town Center 621, and only the Government Center switches it on. The suite decides.

**Not in the suite:** what the game shows when the person is defeated, and whether a mission goes on after its last enemy falls ([F-0002](../../research/findings/F-0002-header-byte-ends-a-ror-mission.md)), because that would end the map for all others. Whether `sn-do-not-scale-for-difficulty-level` keeps the size of a wave. What a transport does with a War Chest. A Wonder that two villagers build on a fixed place, with others in their place when they die, as in [The Conquest of Nineveh](rules/voices-of-babylon/8-the-conquest-of-nineveh.md): that cell comes with the mission AI.

### Landing

In the original, computer players do land soldiers, as the owner knows from Naval Warfare and A Wonder of the World. In Return of Rome no order from a trigger or a script put anybody ashore in an earlier test ([F-0013](../../research/findings/F-0013-transports-do-not-land-by-order.md)). In the rehearsal two did, on a beach. There are four roads, and a test for the part that the missions would use:

1. **The game does it.** Our script only orders an attack ([lander.per](src/ror_missions/scripts/lander.per)), and the game has to load, sail and unload by itself. Nobody tried this yet. The enemy stands on the far shore of the cell.
2. **Triggers do it:** aboard with the order Garrison, across, and then the two orders to unload at a tile of the beach. This repeats F-0013 on the current build.
3. **Our script does it,** with the same orders ([ferry.per](src/ror_missions/scripts/ferry.per)). It is the one that the missions can use, because a script knows who is ready.
4. **A substitute that looks the same.** The ship arrives with its soldiers. Triggers make as many soldiers on the shore as are aboard, and take the passengers away. In the test one man of the first crew stays behind, so 3 must come. The second ship is sunk on the way, so nobody must come from it. What it loses: the new soldiers have all their hit points. How the game counts a passenger who is on no tile is not known, so triggers look for both ways, and the test shows whether the man who stayed at home is still there.

**`landing, again and again`** asks for all that a mission needs of road 3, with the part that the missions would use ([landing.per](src/ror_missions/scripts/general/landing.per)). Eight Clubmen and a Stone Thrower wait for one Light Transport, which holds 5 by the game's data. All nine must get ashore, so it has to come back and sail again, and whoever is ashore has to attack. Naval Warfare and A Wonder of the World have it since 2026-12-27.

In the [second look](#the-second-look) nobody went aboard at first, for two reasons. The command that makes a group takes its number from a goal, and with goal 103 no group came, while with goals 3 and 37 it did. And the script sees a new group only when it runs again. Both are repaired. Then one ship landed the Stone Thrower and seven of the eight Clubmen in several voyages, and they destroyed the House. One Clubman still stood on the shore at home after 700 seconds, and the line said to the end that the 5 aboard were not seen. **So landing works, and the test is not good yet.**

### What belongs to nobody

The missions want this: soldiers, villagers and towns of nobody go to the person who finds them, and never to a computer player. This is what the public documents and the files offer to steer it.

| Setting | Where it stands | Test |
|---|---|---|
| `sn-allow-capturing-gaia-units`: [0 stops a computer player from getting units of nobody](https://airef.github.io/strategic-numbers/sn-details.html#sn-allow-capturing-gaia-units) | our AI script | guard script (2), finder (2), and an empty script and no AI for comparison |
| A unit that a trigger gave to nobody [cannot be taken any more](https://ugc.aoe2.rocks/scenarios/triggers/effects/effects/) | trigger Change Ownership | once owned |
| [Hero status with the flag 2](https://ugc.aoe2.rocks/general/attributes/attributes/), "cannot be converted" | trigger Modify Attribute, for all units of a kind | not converted |
| A trigger that sees the person and changes the owner | triggers Objects in Area and Change Ownership | by trigger |
| The kind of thing: soldier, villager, hero, War Chest, building, animal | the game's data | one test each |
| How near, who is first, and whether it changes hands again | the game | 4 tiles, 8 tiles, two at once, other sides, again |

In the game's data only War Chests, artifacts, ruins and farm animals have the task of being captured (107). Soldiers and buildings do not have it, so what they do comes from the game itself. The editor offers no field for it, as far as the library of [tools/scenarios](../../tools/scenarios/README.md) shows.

Not tested yet: an ally who is told to take units, a hero who comes first, and things that stand inside a closed wall.

### Sources that last longer

The rules want opponents who [get more out of each source and gather more slowly](rules/README.md#sources-that-last-longer). **The game's data has what it takes, without a game script:** each villager's work names a factor of the player. It is 189 for wood, 190 for berries, farms and hunting, 47 for gold, 79 for stone and 219 for fish. The Maya of AoE2 use the same.

| What | How | Our first guess |
|---|---|---|
| What a source gives in the end | trigger Modify Resource on that factor, times 3 and then through 2 | 150% |
| How fast it gets smaller | trigger Modify Attribute "work rate" on the villager of each trade, times 3 and then through 5 | 60% |

So the income is 90%. Both belong to the player and not to the source. So what is left in a source is all there for a person who takes the place. A trigger with the condition Difficulty Level could change it for one level. Three tests compare two equal towns after 10 minutes, one each for wood, gold and berries. The town whose sources last must have at least 80% of the income of the other, and at least 3 trees or bushes more. The rules say that he never gets more than the other. So his income must be at most 105% for wood and berries, where 5% are the loads that somebody still carries when the time is over. In the rehearsal wood came above 97%, because the way home does not get slower. When only the speed stays as it was, the income is 150%, and this limit finds it. When nothing works, it is 100%, and there the trees and bushes that are left tell it. Gold has no such count, so its limit is 97%. A gold mine is too large to be used up in that time, so gold has only the first half.

That such a factor makes a source last longer was seen in Return of Rome before ([old findings](../../research/old-findings.md), fact 24). Whether a trigger had set it, the note does not say.

**The missions have it already** ([sources.py](src/ror_missions/sources.py)): every opponent who runs a town in opponents.json gets it from the start, on every level, and more of it on Hard, which no test measures yet. It is not proved, but all three tests were good once in the rehearsal. **If only the speed changes and not what a source gives, the trigger goes out again**, because it would only weaken him. What no test looks at: farms, hunting, stone and fish. They use the same factors in the data.

### A harasser

What our script can do for it by the [public description of the language](https://airef.github.io/commands/commands-index.html): it can find its own units and those of an enemy near a point, and send any of them to a point or at a target. So it can let the Chariot Archers step back whenever a soldier comes near, and let them shoot otherwise. It runs only a few times each second at best, so the steps may be too coarse. Small groups all the time are a matter of training and timers. [harasser.per](src/ror_missions/scripts/harasser.per) is our first attempt. In AoE2 DE stepping back did not help archers against knights ([F-0022](../../research/findings/F-0022-stepping-back-does-not-help-archers.md)).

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

Try 1 is needed for these opponents, and is not enough. It tests no patrol, no chase and no order during a fight. "Home when half are dead" is gone: it needed a game script (XS), and this project uses none. Try 1 uses fixed times. What starts an order in a mission, such as an attacked villager or a player who is seen, is an ordinary trigger condition, and the first build of each opponent shows it. Try 2 also covers the player's own start in Opening Moves, try 3 its first villager, and try 4 the goal of missions 2 and 3.

Not in this list: transports, because this campaign needs none. Missions with an opponent on an island wait for [try 14](#landing).

## What a try needs beyond the match runner

[tools/matches](../../tools/matches/README.md) plays random maps of AoE2 DE between two computer players. A try is a scenario of Return of Rome, so a runner would also need:

1. **Another way through the menus:** choose Return of Rome, then the list of custom scenarios, then our file. Each new screen needs a reference, and our file has to be put into the game's scenario folder first.
2. **No lobby.** Players, civilizations and scripts stand in the scenario. The runner checks these settings on a page that does not come here.
3. **A person who does nothing.** Player 1 is a human seat. That is enough for the whole suite.
4. **Another way to read the result.** The runner puts its script in front of a random map. A scenario holds its own. Today a picture of the lines at the end is the result.
5. **Another end.** Nobody wins a try. The runner calls a match that it leaves `left`, and that is void. The [line of a match](../../standards/templates/match.schema.json) needs a word for "measured, then left".

The shortest way is by hand: put the file into the folder, start it, wait, take the picture. The line for the match must still come from a program ([RUN-4](../../standards/experiments.md#run-4)), so the runner needs at least a command that writes it from the picture's lines.
