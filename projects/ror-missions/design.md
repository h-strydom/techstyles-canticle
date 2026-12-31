# How the missions are made

Status: accepted for the points of [decision 0015](../../standards/decisions/0015-the-missions-are-a-faithful-reconstruction.md). All 61 missions are built with their layout, and with triggers that say how they end. The opponents of Reign of the Hittites, Ascent of Egypt, Glory of Greece and Yamato have scripts where they want something, and all others stand still. Return of Rome has loaded the three of Reign of the Hittites, in [a rehearsal](tries.md#what-the-rehearsal-showed).

```
AoE1 DE  ->  read  ->  layout  ->  victory and triggers  ->  an AI for each computer player  ->  campaign file
                    fixed tables                         our general AI script and settings     pictures, texts, voices
```

All ten campaigns go this way. Reign of the Hittites is the first one finished for playing.

## What the owner decided on 2026-12-25

- **AoE1 DE is the only reference.** We rebuild its campaigns, and do not look at what Return of Rome ships.
- **Tile for tile.** Every tile and every object stands where it stood. Nothing is moved, thinned out or tidied. One exception came on 2026-12-26: the owner has the cracks of the terrain left out ([exceptions](substitutes.md#exceptions-not-in-our-maps)). Another came on 2026-12-27: small spots of paving take the ground around them (below). Another came on 2026-12-27: what blocks the way, such as trees, mines, bushes and buildings, stands in the middle of its own square, as the game places it (`grid.py`). About 6,000 things did not, a tree could block four tiles, and the owner saw units get stuck. Nothing changes its tile, and several trees may share one. Another came on 2026-12-30: many small plants are left out, so that units and buildings are easy to see ([small plants](substitutes.md#small-plants)). Another came on 2026-12-31: no small plant stands on the face or the top edge of a cliff.
- **No balance changes.** Comfort comes on top, as one short list that is the same everywhere: [comfort.md](comfort.md).
- **No game script (XS).** Only triggers and our own AI scripts.
- **The computer players are semi competent.** They gather, build and attack, do not sit still and do not get stuck.

## The layout

`convert` makes a scenario from each mission: terrain, heights, objects, players with their age, stocks, limits and stances. A computer player for whom no script is written carries ours that gives no order.

- One table, [conversion.json](src/ror_missions/conversion.json), says what each terrain and object becomes. The same thing always becomes the same thing. A thing that the table does not know stops the mission.
- The table comes from the owner's older converter. Two habits of it are gone: it left out rocks, paths, cracks and flares (cracks are left out again, by the owner's word), and it gave a tree in a forest the look of the ground under it.
- A spot of paving of fewer than 8 tiles that touch takes the open ground around it, and gravel first, so that a worn road keeps no hole (`ground.py`). The original blends such spots into pale patches, and Return of Rome draws them as clear paving. We had dropped this rule of the older converter for tile for tile, and the owner missed it in Egypt 4: "roads in place of other terrain" (2026-12-27).
- After saving, `convert` reads the file back with [a reader of its own](src/ror_missions/written.py), which does not use the library that wrote it. It compares every tile, height, object and player with the original. Position, height and direction must be equal to the last bit. The one exception: where the table names a frame, a number of frames or frames to pick from by the place of the thing, the direction is made from that, because in Return of Rome it chooses the picture of scenery.
- Each scenario gets a text file beside it with its exceptions, substitutes and comfort. Any other difference is an error.
- Not compared: texts, AI scripts, where the view starts, and what the triggers do. Their number must be right.

[substitutes.md](substitutes.md) lists all exceptions and substitutes, and which ones the owner should judge by a picture.

**Not proven:** what the game does when it loads such a map. It may refuse an object on a blocked tile, or change slopes and shores. The first try on the game host saves the map again, and `compare` reads that file too.

## How a mission ends

[ending.py](src/ror_missions/ending.py) turns the goals of the original into triggers, for the person and for every opponent who has a goal. The words for people in [the rules](rules/README.md) come from the same goals.

- **Only triggers end a mission.** The scenario itself asks for something that nobody reaches.
- **One trigger for each way to win.** It sees all goals of the way at once and names the winner. When a building may have the form of any age, there is one trigger for each form. So no trigger needs an "or", and none depends on the order in which the game looks at them.
- **Conquest names the players** who are your enemies in the original. Where the file asks for all goals together, only the goals of the player count, as the objectives say (The Battle of Tunis).
- **The fall of a Wonder that somebody has to build first** (The Conquest of Nineveh) is told by his script, which counts a half built one too and sends a signal when it is begun and when it is lost ([wonder-watch.per](src/ror_missions/scripts/general/wonder-watch.per)). A trigger counts finished buildings only, and a defeated player's script is silent, so his defeat and a finished Wonder that is gone count as well. "Four villagers are lost" means the four of the start (Xenophon's March).
- **Sentry Towers and Legions** count by their class, once their technology is known, because things may keep the id that they were made with ([F-0010](../../research/findings/F-0010-upgraded-units-keep-their-id.md)). So in The Siege of Syracuse no Clubman, Axeman, Hoplite, Phalanx or Centurion of yours may stand beside the ten Legions. Ten that you converted count without the technology.
- **Ended otherwise than the file says:** four missions, by [the rules](rules/README.md). They stand under "ends otherwise" in [changes.json](src/ror_missions/changes.json).
- **A building counts when it is finished.** That is a guess about the original.
- **Discoveries:** each player finds each one for himself, by a unit within 3 tiles, because its ruins fill the nearest ones. So both can have the same one, as in the original. How near one must come there is not known. It shows as ruins, a stone circle ([substitutes.md](substitutes.md#where-one-can-go)).
- **Objectives:** one for each goal, ticked by what it asks for, with a counter where something is counted ([texts.md](texts.md), [objectives.json](src/ror_missions/objectives.json)).
- **The standard rules** (5 missions): whoever has a finished Wonder, or holds all Ruins or all Artifacts, wins after 1000 seconds of the game. The original says 2000 years. Its own texts give 3,000 years as 25 minutes, which is two years for each second. A Wonder that stands from the start counts from the first second: the owner confirmed it for the one of Lydia in Alexander the Great, so whoever does not destroy it loses at 16:40. When it falls, the time begins again.
- **While a Wonder counts** you see what a normal game shows. A counter of the game (the effect Display Timer) stands under the objectives with the seconds left, red for an enemy and blue for you, one for each Wonder ([countdown.py](src/ror_missions/countdown.py)). The same goes for all Ruins and all Artifacts. The Wonder of an enemy and the ground around it are shown to you by Map Revealers ([wonder_sight.py](src/ror_missions/wonder_sight.py)), from the moment its foundation lies there. It goes with the Wonder where the place is known; where the script builds wherever it finds room, it stays ([F-0054](../../research/findings/F-0054-a-sight-given-for-a-foundation-was-taken-again.md)) (the owner, 2026-12-29: "you also need to give us vision of the building wonder"). Where a script builds it at a set place (The Conquest of Nineveh), the sight hangs on what the script says: it begins 10 seconds after the foundation is laid. Where a script builds it wherever it finds room, triggers search the map for it in squares; whether they find one that only goes up is not seen. No opponent gets sight of yours, because his ships go for what they have seen. The banner of the game itself cannot be relied on ([tries.md](tries.md#the-sixth-look)). This holds too where the file gives an opponent a victory by a Wonder (The Conquest of Nineveh), and not in A Wonder of the World, which your finished Wonder wins at once.
- **A time is what the timer in the game shows**, everywhere in this project, and goes over one to one. That is 1000 seconds for a Wonder, and the minutes that the owner tells. He reads them there. Triggers and scripts count the same seconds, so no speed changes them. On the clock on the wall, 1000 seconds are just under ten minutes at speed 1.7, the normal one of Return of Rome. What we have not checked: that the timer of AoE1 DE also runs faster at its faster speeds, and that a villager gathers as much in a second there as here.
- **The texts** for what to do, hints, victory, defeat and history are those of the original. What to do shows during the mission. In a campaign it does not show before the start ([F-0004](../../research/findings/F-0004-instructions-do-not-show-in-a-campaign.md)), so the intro of the campaign file will say it.
- **You lose** when nothing of yours is left. No trigger says so, because the game does. That is not tried yet.
- **Stances** that differ stand in [changes.json](src/ror_missions/changes.json): who is at war from the start, and who lives in peace with whom. An opponent who is neutral in the original starts as your enemy. The one exception is the ally who asks for tribute, whose war a trigger begins when you have him no longer as an ally ([tribute.py](src/ror_missions/tribute.py)). Every stance that differs from the original has its reason in [alliances.json](src/ror_missions/alliances.json). Teams are not locked, so you can change it.
- **Colours** follow [the rules](rules/README.md#colours).

A goal that the code does not know stops the mission. What the triggers rely on is tried by the lines `one who loses all`, `end of an alliance`, `time begins again` and `foundation` of the [suite](tries.md).

## Limits

A limit works at its trunk, as in the original: a building or an age is off, and never a list of its units ([decision 0016](../../standards/decisions/0016-limits-work-at-the-trunk.md), [F-0031](../../research/findings/F-0031-limits-by-single-units-leave-ways-in.md)). In Return of Rome each building has another id in each age, so all of them are off together.

- [limits.py](src/ror_missions/limits.py) walks the whole tree of Return of Rome from what a player owns at the start. `convert` fails when he can still reach something forbidden, or when a unit is off by itself. No unit has a second place that trains it, for any civilization, and no bonus of a civilization brings one. So there is no exception today. It does not follow one way in: a Priest who converts what others own.
- `ror-missions game-tree` reads that tree from the game's data into tree.json. It has to run again after an update that changes the tree.
- A forbidden building that stands on the map is a note. In the original it goes on training. What Return of Rome does is [try 6](tries.md). It concerns Glory of Greece 7, Yamato 4 and 8, The Rise of Rome 6, Ave Caesar 1 and Imperium Romanum 4.
- The Town Center that villagers build has the ids 621, 617, 484 and 597. The one that stands from the start is 109. We leave 109 alone, because switching it off might stop that one. An AI asks for 109 when it wants to build ([F-0020](../../research/findings/F-0020-ai-builds-the-first-age-id.md)), so try 6 looks at that too.
- **The other way round:** by the game's data, villagers can build a Town Center only after a Government Center. In Glory of Greece 1, Voices of Babylon 2 and Enemies of Rome 1 you start with villagers and without a Town Center, and in Opening Moves you steal them. No trigger of ours switches it on: in [try 3](tries.md) the trigger did not work, and a villager without any Town Center built the first one by hand.
- In Yamato 4 and 7, four more switches are off whose meaning nobody knows. The build names them.

## Which technologies come by themselves

Return of Rome puts many unlocks at a building, although nobody researches them there. **A technology that costs nothing, takes no time and has no button happens by itself**, as soon as its requirements hold. [game_tree.py](src/ror_missions/game_tree.py) marks those in tree.json, and [the test of what opponents train](tests/test_trainable.py) counts them. Read from the game's data on 2026-12-27. Food, wood and gold are F, W and G, and the time is in seconds.

| Technology | At | Button | Cost | Time | Needs | By itself |
|---|---|---|---|---|---|---|
| 1 Light Transport | Dock | no | none | 0 | Dock, Tool Age | yes |
| 3 Scout Ship | Dock | no | none | 0 | Dock, Tool Age | yes |
| 58 Ballista | Siege Workshop | no | none | 0 | Siege Workshop, Iron Age | yes |
| 59 Chariot Archer | Archery Range | no | none | 0 | Archery Range, Bronze Age, Wheel | yes |
| 60 Horse Archer | Archery Range | no | none | 0 | Archery Range, Iron Age | yes |
| 68 Chariot | Stable | no | none | 0 | Stable, Bronze Age, Wheel | yes |
| 69 Cavalry | Stable | no | none | 0 | Stable, Bronze Age | yes |
| 70 War Elephant | Stable | no | none | 0 | Stable, Iron Age | yes |
| 64 Short Swordsman | none | no | none | 0 | Bronze Age | yes |
| 82, 83 Fishing and Trade Boat | none | no | none | 0 | Dock, and for trade the Bronze Age | yes |
| 61 Elephant Archer | Archery Range | yes | none | 0 | Archery Range, Iron Age | no |
| 5 War Galley | Dock | yes | 150 F, 75 W | 128 | Dock, Bronze Age | no |
| 7 Trireme | Dock | yes | 250 F, 100 W | 200 | War Galley, Iron Age | no |
| 28 Wheel | Market | yes | 175 F, 75 W | 90 | Market, Bronze Age | no |
| 56 Improved Bowman | Archery Range | yes | 140 F, 80 W | 45 | Archery Range, Bronze Age | no |
| 57 Composite Bowman | Archery Range | yes | 180 F, 100 W | 100 | Improved Bowman, Bronze Age | no |
| 63 Battle Axe | Barracks | yes | 100 F | 40 | Barracks, Tool Age | no |
| 65 Broad Swordsman | Barracks | yes | 140 F, 50 G | 90 | Short Swordsman, Bronze Age | no |

- **A later start does not stop one that comes by itself:** the ages before the start count as reached. Who starts after the Iron Age has every technology that nothing switches off, the researched ones too.
- **What stops one:** a requirement that is missing or switched off, such as the Stable for the Cavalry or the Wheel for the Chariot, and a civilization that lacks the technology. Yamato has no Chariot and no Chariot Archer in Return of Rome.
- **Seen:** in Raid on Babylon the Chariot Archers of Yamhad came, though its script never asks for technology 59 and none stands on its map ([the third look](tries.md#the-third-look)). No training of a Scout Ship or Cavalry is written down as seen.

## Reading the originals

The missions come from `borrowed/aoe1-de`. With `--from` they come from any folder with the layout of an installed AoE1 DE.

The reader steps over the original AI by its length and never decodes it. `convert` refuses a target inside a repository. What the missions need of the game stands in [borrowed/aoe1-de](../../borrowed/aoe1-de/ORIGIN.md), in the form of [BOR-7](../../standards/borrowed.md#bor-7) and without the AI. A test builds the ends of all 61 missions from it, and compares the facts in the rules with it.

## What comes over from the old converter

It enters piece by piece, rewritten to the standards and without its history ([BOR-4](../../standards/borrowed.md#bor-4)).

| Old part | Decision |
|---|---|
| Reader for campaigns and scenarios | **Done.** Changed so that it skips the AI |
| Table for terrain and objects | **Done** for all 61 missions |
| Victory conditions into triggers, objective lines | **Triggers done**, written anew. The lines come with the texts |
| Its real fixes for single missions | Come over one by one, each with its reason |
| Its own changes: new disables, extra fleets, stances and populations | **Stay out.** They depart from the original |
| Campaign screen, intros, voices, mod package | Come over, rewritten. The place of each mission on the screen is the owner's own work |
| Its computer players | **Stay out.** Most came from the original plans or from the game's own AI. The owner's own kit for mission AIs also stays out, until it is checked for [other people's ideas](../../standards/opponents.md) |

All of it is one package in this folder, also the AoE1 reader, because no other project needs it ([LAY-5](../../standards/layout.md#lay-5)). [tools/scenarios](../../tools/scenarios/README.md) stays the only place that opens and saves scenarios of AoE2. It grows by what the build needs: header and data set for Return of Rome, players, units and triggers.

## Who comes over the sea

A ship goes for what somebody of its owner has seen, and nobody of an opponent explores. So whoever comes for you with ships of war gets a Map Revealer by a trigger ([seeing.py](src/ror_missions/seeing.py)). Where his ships leave as waves, it lies where the waves go: the camp that the settings name, or else the tile of his sea nearest to your Dock or your camp. A fleet beside an army has it at that water. It sees 4 tiles for him alone, costs no room and cannot be attacked. `sees` in the settings names a second place, which only Zenobia has. It goes when he has no soldier, no villager and no Dock left, so that he can still be defeated, and stays while his Dock can give him new ships. One of his warships also sails there a minute before his first wave, but only one that neither his guards nor that wave need. Landings on foot need none of this, because their beach and their goal are places in the script.

## How a mission AI works

One general mission AI of ours, with a few settings for each opponent: its goal, its first attack, the size and time of its waves, and what it never does. Economy, size and rhythm of the waves, and habits follow the difficulty of the game, through one general table in [the rules](rules/README.md). Map, stocks and goals are the same on every level. The settings come from the rules document of the mission. 149 single AIs would be too many to keep right.

- [opponents.json](src/ror_missions/opponents.json) holds the settings of each opponent for Moderate. A test compares the minute of the first attack with the rules.
- Whoever attacks and has no town gets resources from his buildings, by triggers ([trickle.py](src/ror_missions/trickle.py), [the rule](rules/README.md#resources-from-buildings)).
- [opponents.py](src/ror_missions/opponents.py) writes his script: the settings for all levels in front, then the parts of [scripts/general](src/ror_missions/scripts/general/start.per). `convert` puts it into the scenario.
- **What changes all campaigns at once** stands in one place, [settings.py](src/ror_missions/settings.py). `SHARES` is the general table of the three levels. `PRESSURE` stands above it, and multiplies the times, the sizes and the villagers on every level, also for opponents with numbers of their own. The guards of the War Chest keep out of it, because all of them go. The minutes of the ages are moved and not multiplied.
- The order of the script: 7 villagers first, then what the soldiers need, and the soldiers of the next wave from 4 minutes before it leaves. Everything else is growth.
- **The script leads the attacks itself.** Whether soldiers also obey triggers is [try 1](tries.md), and no mission waits for it.
- **What it asks for by name** are the forms of the first age ([F-0020](../../research/findings/F-0020-ai-builds-the-first-age-id.md)).

| Part | Job |
|---|---|
| start | Never takes what belongs to nobody. Soldiers at home help whoever is hit within 25 tiles |
| town | Villagers, Houses, places to bring things, farms, and the ages when their minute has come |
| flee | The second ability below |
| wave | A wave leaves with those who are not needed at home, of each kind about as many as stand there ([mixing.py](src/ror_missions/mixing.py)). One with fewer places than kinds gives one each to the first: the kind that `leads` names, then mounted archers, cavalry, infantry, archers and slingers. The kinds under `stays` never leave, and whoever is going aboard a transport stays until it sails. One that takes the nearest first takes them by distance alone. When it is late by a whole pause, a smaller one leaves. After 15 minutes without an end it goes home. New mounted archers join those who are still out |
| fight, skirmish or seafight | Whoever is within 7 tiles comes first. Mounted archers shoot, step back, and keep away from towers. Warships leave as a wave too, and look for ships within 9 tiles first |
| march | The nearest target that somebody has seen, or the camp of the person. The first ability below |

**A guard who follows what he guards** (Babylon in Raid on Babylon): a trigger tells his script that you have the War Chest, or one of his men sees it with you. Then all of his soldiers and Priests go to it. While nobody sees it, they go to the place where you have to bring it. When they take it back, they stay with it where it stands, until somebody takes it again. They do not carry it home. While it stands at home, they help only within 12 tiles, so that archers cannot draw them away from it.

**What Ascent of Egypt added.** A script can lead a scout from one place to the next ([scouting.py](src/ror_missions/scouting.py)), which no mission uses since the Libyans only guard. A partner begins the war himself, a minute before his first wave. Siege weapons can stay at home in the first attack. Soldiers of an outpost that is far from the town never leave. Ships go to the water at the Dock of the person ([shores.py](src/ror_missions/shores.py)). In [the second look](tries.md#the-second-look) the scout and a fleet were good in the suite, and in [the third](tries.md#the-third-look) missions of the campaign ran for the first time, none to its end.

**What Glory of Greece added.** A script can wait for a trigger ([signals.py](src/ror_missions/signals.py)): until you have a town, or until a Wonder has fallen, which brings the next one sooner (the Huns of Imperium Romanum 5; since 2026-12-29 no longer in Alexander the Great, whose Wonders have set minutes). Every opponent goes for you alone, and fights another only when the two meet. A wave can take those who are nearest to where it goes. Soldiers can go farther to help, or less far. In [the third look](tries.md#the-third-look) missions of the campaign ran for the first time, none to its end. Of its suite tests only the result of `waves meet` is written down.

**What The Rise of Rome and The First Punic War added.** An opponent can have a transport that lands on the beach beside your camp ([landing.py](src/ror_missions/landing.py)), and warships that leave beside his army ([fleet.py](src/ror_missions/fleet.py)). An ally of yours can have an enemy of his own. A wave can aim at Government Centers alone, and triggers send new soldiers from camps (reinforcements.py). Neither transport nor fleet has run in a mission.

A player who sat still in the original gets a script without orders, and so does everybody whom opponents.json does not name yet.

Two abilities belong to it in every mission, and never change what an opponent wants. A guard stays a guard.

1. **An army opens a wall.** When it stands before a closed wall or gate, it breaks through, and neither waits nor walks round without end ([try 7](tries.md)).
2. **Villagers leave the fire.** When towers or archers hit them, they go away, do not walk back one after the other, and work elsewhere until it is safe ([try 8](tries.md)).

How to do both comes only from the public description of the script language, and from our own tests. Proposed next, not decided: it builds lost Houses again, its army goes and comes back as one group, and a villager without work gets some.

**Seen once, in [a rehearsal](tries.md#what-the-rehearsal-showed):** the towns of Raid on Babylon work, and their waves arrive. The numbers are first guesses. What is still missing: landings from ships in a mission, and gold for whoever has no mine near.

**Landing from ships is needed**, because many missions live from it. No order did it in earlier tests ([F-0013](../../research/findings/F-0013-transports-do-not-land-by-order.md)), but in the rehearsal a script of ours did, on a beach. The game did not do it by itself. [Try 14](tries.md#landing) looks at four roads, and at the part that the missions would use.

**Checks without the game.** For each mission a test asks: does every trigger point at something that exists, can every victory condition become true, and does an opponent build all that a condition waits for? The old project had no such test, and in one mission everyone waits for a Wonder that nobody builds.

## The campaign file

`campaign` makes a mod, because the game reads the screen and the intros of a campaign only from there. What the owner learned about that is in facts 6 to 14 of the [old findings](../../research/old-findings.md). The keys, sizes and places in the files are those of his older tools, which ran in the game. Our own files loaded in a rehearsal, with blue pins and without titles.

- **The screen** is the blank book of Return of Rome with a map of AoE1 DE drawn on its page in sepia ([book.py](src/ror_missions/book.py)). The book comes from the installed game while the mod is made. Where each mission lies, and its picture, is the owner's own work ([screens.json](src/ror_missions/screens.json)). Each campaign has its own colour, as in the owner's older version: green for the Hittites. Most pins are those of the installed game, and [pins.py](src/ror_missions/pins.py) paints their blue in that colour while the mod is made. Where pins or names would lie on each other, [spread.py](src/ror_missions/spread.py) moves them apart, as the owner's older tool did. Where the game has no pin that shows the unit, the older version drew one from AoE1 DE, and so do we: a horse archer and a stone thrower in Yamato, a trireme in Ave Caesar, a Wonder in Imperium Romanum and a short swordsman in Enemies of Rome. `keep` cuts these figures in the campaign's colour into `borrowed/aoe1-de/pins/` ([figures.py](src/ror_missions/figures.py)), so nobody needs AoE1 DE to make a mod. The four states are drawn from the one figure while the mod is made.
- **An intro** shows the map of the mission in its frame, and beside it what to do. After a victory comes the text for that. The title of the mission stands in the bar at the top. The form of the game's slides has no place for a title, so it is drawn into the picture, with a font of the installed game. A long text stands on several slides, timed by the voice ([texts.md](texts.md)). The longest intro of Reign of the Hittites, then on one slide, fitted beside the map in [a rehearsal](tries.md#what-the-rehearsal-showed).
- **The voices** of the narrator read the text of the intro and of the victory. While the mod is made, `voices.py` turns them into a form that the game plays ([decision 0019](../../standards/decisions/0019-miniaudio-reads-the-voices.md)). It reads the story of an intro only, so in Ascent of Egypt most of a text is not spoken. A defeat has no slide, so its voice is not kept.

## Order of the merges

1. **Done:** the reader, `facts`, and the maps for the tries.
2. **Done:** the layouts of all 61, with the comparison, and the test suite.
3. **Victory and defeat** for all 61.
4. **The files of AoE1 DE that a build needs**, with [the decision](../../standards/decisions/0018-missions-of-aoe1-are-in-the-repository.md) about them, and the texts.
5. **The general mission AI**, first in Reign of the Hittites. This is the first build for the owner to play.
6. **The campaign file** with screen, intros and voices.
7. The other nine campaigns, one after the other.

Each playtest gives a [note](../../standards/templates/playtest-note.md), and its changes come before the next mission.

## How the owner gets a build

An agent puts one scenario file in the playtest folder of [decision 0002](../../standards/decisions/0002-agents-commit-owner-pushes.md), next to the exchange repository. The name holds the mission, `unreviewed` and the commit. A text beside it says what is new and what to look at. The owner copies the file into the game's scenario folder and starts it as a single mission. No mod is needed before the campaign file. The same command also builds on the owner's PC.
