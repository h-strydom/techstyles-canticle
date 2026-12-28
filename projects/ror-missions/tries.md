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

- **A test is one entry in a list:** its name, a claim, the size of its cell, its players, and a function that puts things there and says what counts as good and by when. A new test needs nothing else. The lists are [fights](src/ror_missions/suite/fights.py), [players](src/ror_missions/suite/players.py), [gaia](src/ror_missions/suite/gaia.py), [goods](src/ror_missions/suite/goods.py), [sea](src/ror_missions/suite/sea.py), [orders](src/ror_missions/suite/orders.py), [greece](src/ror_missions/suite/greece.py) and [marches](src/ror_missions/suite/marches.py).
- **Each cell is an island** in 20 tiles of deep water. That is wider than the longest range in the game's data (16). Where a cell has water of its own, land or trees close it, so no ship leaves it. A wall that may be broken stands inside its cell.
- **A script runs a whole player**, so each script needs a player of its own. Tests that only need triggers share the person, a foe and a friend. When the 8 players run out, the next map begins. Today there are eight maps with 24, 23, 4, 7, 7, 7, 5 and 6 tests, and the longest takes 18.5 minutes.
- **Nobody can end a map.** No trigger declares a winner, conquest is off, and the shared players own a Town Center far from everything. Two players who do not meet in a test are neutral.
- **Two tests have to fail:** `wall, no order` demands that a wall falls that nobody attacks, and `soldier who stands` forbids a soldier who is there. When one of them says anything but FAILED, the suite is worth nothing.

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
| 39 | Do villagers change over to what is short, and do the farms find room ([gatherers.py](src/ror_missions/gatherers.py))? Nothing is claimed about his army: no model follows his wood | One match of an older rule, in Siege in Canaan on Hard: first Chariot between 23:22 and 28:12 (before: 32:15), but 13 Bowmen and 12 swordsmen at 31:12 against 33 and 19. Note food, wood, gold and Farms every 5 minutes, the first Chariot, the army at 15, 25 and 31 minutes, and from minute 28 his Archery Ranges, Barracks, Stables and whether they stand idle | His army of minutes 10 to 20 is weaker than before, villagers at the food stand without a Farm, or the shares never change |

Open in try 39, not changed before the match says so: while villagers from the gold are on the wood, food can stay short for the whole match, because they return only above 500 wood or under 300 gold. With both moves to the food on, Canaan has 20 villagers for 18 Farms.

In the missions, by hand: in Trade, Holy Man and The Great Hunt, change your stance in the window for diplomacy, once to neutral and once to enemy. Their soldiers must fight from then on, and not before. In Farming, the line of Lower Egypt's food must show one step, and change both ways. Do the line's steps show in the list of goals, and in which order? In Discoveries, do the Libyans stay at their places? In Hunting and Foraging, does a villager offer anything but what the rules name? In The Conquest of Crete, is the whole town yours when you come to it, and not before? In Raid on Babylon and Colonization of Ionia, the same for the buildings of nobody.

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
