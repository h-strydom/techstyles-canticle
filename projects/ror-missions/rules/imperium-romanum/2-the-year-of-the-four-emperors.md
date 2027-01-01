# The Year of the Four Emperors

[Imperium Romanum](../README.md), mission 2.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 53221fa05fc6bd3a -->

## 1. Factions

Map: 200 x 200 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Vespasian (1) | blue | Palmyran | Iron Age | 50 (ours 200) | 400, 400, 200, 300 |
| Rome (2) | red | Roman | Iron Age | 50 (ours 200) | 200, 200, 0, 150 |
| Vitellius (3) | yellow | Roman | Bronze Age | 50 (ours 200) | 200, 200, 0, 150 |
| Otho (4) | brown (here purple) | Roman | Bronze Age | 50 (ours 200) | 400, 400, 200, 300 |
| Galba (5) | orange | Roman | Iron Age | 50 (ours 200) | 200, 200, 0, 150 |

- You: enemy of Vitellius (3), Otho (4), Galba (5)
- Rome (2): ally of Vitellius (3), Otho (4), Galba (5)
- Vitellius (3): ally of Otho (4), Galba (5)
- Otho (4): ally of Galba (5)
- **Not the same both ways:** You see Rome (2) as ally, and Rome (2) sees you as neutral
- Win together with their allies: Vitellius (3), Otho (4), Galba (5)

On the map for **You**, Vespasian (1):

- (42, 192): 12 Legion, 6 Camel Rider, 2 Heavy Catapult, 2 Priest
- (17, 138): 4 Guard Tower, 4 Legion, Wonder

On the map for Rome (2):

- (36, 144): 281 House, 6 Market, 5 Granary, 4 Academy, 2 Dock, 2 Stable, 2 Storage Pit, Barracks, Government Center, Temple
- (103, 132): 52 House, 24 Farm, 2 Granary, Archery Range
- (69, 67): 17 Farm, 2 Granary
- (155, 88): 7 Farm, Granary, House
- (158, 104): 2 Farm, 2 House
- (88, 159): 2 House, Government Center
- (72, 124): 2 Temple, Government Center
- (82, 119): 2 House
- 643 pieces of Fortified Wall, (0, 67) to (178, 184)
- 82 pieces of Medium Wall, (50, 91) to (89, 133)

On the map for Vitellius (3):

- (177, 138): 14 House, 6 Sentry Tower, 3 Improved Bowman, 2 Barracks, 2 Siege Workshop, 2 Villager, Academy, Town Center
- (151, 14): 10 House, 3 Villager, 2 Barracks, 2 Improved Bowman, 2 Sentry Tower, Archery Range, Government Center, Town Center
- (17, 143): 7 Long Swordsman
- (178, 10): Granary
- 165 pieces of Small Wall, (137, 4) to (190, 159)

On the map for Otho (4):

- (30, 24): 19 House, 4 Guard Tower, 4 Villager, 3 Cavalry, 2 Barracks, 2 Dock, 2 Light Transport, Stable, Storage Pit, Town Center
- (44, 161): 5 Centurion, 4 Ballista, 3 Ballista Tower
- (12, 118): 2 Guard Tower
- (58, 82): 2 Guard Tower
- (103, 71): Guard Tower
- (119, 76): Guard Tower
- (157, 77): Guard Tower
- (170, 104): Guard Tower
- (145, 147): Guard Tower
- (123, 168): Guard Tower
- spread out, (34, 4) to (170, 171): 2 Guard Tower, Ballista Tower, Storage Pit

On the map for Galba (5):

- (117, 87): 49 House, 8 Legion, 6 Ballista Tower, 6 Villager, 6 Watch Tower, 5 Ballista, 3 Barracks, 3 Siege Workshop, 2 Archery Range, 2 Catapult, 2 Priest, Academy, Government Center, Market, Stable, Storage Pit, Temple, Town Center, Wonder
- 45 pieces of Medium Wall, (67, 90) to (91, 126)
- 38 pieces of Small Wall, (63, 90) to (80, 101)

Gaia, meant for you and for no computer player:

- (117, 140): 11 House, 9 Farm, 3 Villager, Granary
- (145, 120): 3 House, Storage Pit
- (24, 166): 2 Storage Pit, 2 Villager
- (143, 107): 3 House
- (35, 122): 3 Villager
- (144, 140): 2 House
- (66, 125): 2 Priest
- (106, 109): House
- (142, 89): Storage Pit
- (3, 122): Dock

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Vespasian (1) | Iron Age | nothing |
| Rome (2) | Iron Age | nothing |
| Vitellius (3) | Bronze Age to Iron Age | nothing |
| Otho (4) | Bronze Age to Iron Age | nothing |
| Galba (5) | Iron Age | nothing |

[A Wonder](../README.md#wonders) may be built by: **You**, Vespasian (1).

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- own 1 Wonder inside (78, 70) to (97, 86)
- the Wonder of Galba (5) at (86, 79) is destroyed

To defeat every enemy does not win by itself.

**You lose** when you are defeated, or when one of these reaches its goal:

- Rome (2): the Wonder at (17, 138) is destroyed
- Vitellius (3): the Wonder at (17, 138) is destroyed
- Otho (4): the Wonder at (17, 138) is destroyed
- Galba (5): the Wonder at (17, 138) is destroyed


Read from the original with the SHA-256 `a6b7e5f6efa291a8440bfb8a961c9a1a884aa67c1ee60cb034018842c5e59621`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **Eight camps of nobody with a building** come to you, each as a whole, when something of yours comes within 4 tiles of anything in it. A trigger does it ([Gaia](../README.md#gaia)).

## 4. Intended behaviour

Status: proposed

### Rome (2), red, Roman

- **Goal** (shown): None. It is the city that all four fight over. In the file it wins when your Wonder falls, like the others.
- **Does** (shown): 340 Houses, Farms and walls, and nobody in them.
- **Settings** (assumed): first attack none; size none; target none; never acts.

### Vitellius (3), yellow, Roman

- **Goal** (shown): Destroy your Wonder at (17, 138).
- **Does** (shown): Seven Long Swordsmen stand close to your Wonder at the start. Two towns grow far away.
- **Does** (assumed): General opponent.
- **Does** (described, Campaign guide): Mostly passive. That goes for all opponents here.
- **Does** (assumed): Its army does not get better with time, because it is mostly passive.
- **Does** (assumed): Not a weak town in our build: it attacks from early on, though its army does not get better.
- **Settings** (assumed): first attack minute 2 with the seven; size 7 to 8; target your Wonder; never his allies.

### Otho (4), brown (here purple), Roman

- **Goal** (shown): Destroy your Wonder.
- **Does** (shown): Five Centurions and four Ballistas under three towers, not far from your start, and a town in the corner.
- **Does** (assumed): General opponent.
- **Does** (described, Campaign guide): Comes out of Rome when you shoot at his tower.
- **Does** (described, Wiki excerpt): Ships some Archers over from his town in the west, against your Wonder.
- **Settings** (assumed): first attack minute 20, by ship; size about 5 Archers; target your Wonder; never his allies.

### Galba (5), orange, Roman

- **Goal** (shown): Hold the middle of Rome with his own Wonder.
- **Does** (shown): Waits there with 15 soldiers and siege weapons, 12 towers, and a grown town.
- **Does** (assumed): General opponent that defends first.
- **You** (shown): Come with a strong army only. Then build your Wonder where his stood.
- **Settings** (assumed): first attack none; size all; target who comes to his walls; never leaves his Wonder without a guard.

## 5. Open doubts and known faults

- You start without villagers. Eight of Gaia stand on the map for you.
- To destroy a Wonder needs time. The place for the new one must be free of ruins.
- You see Rome as an ally, and it sees you as neutral. Nobody of Rome can fight, so nothing is changed.
- The Campaign guide on Hardest says that nobody harasses you after the first fight. So the opponents are quieter now than we guessed before. A landing by Otho rests on the wiki alone. Our orders to transports landed nobody in earlier tests ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)). The build has a landing all the same, which no run in the game has shown yet. See [the list](../README.md#landings).
- **The build's choice:** Otho has no way on foot to your Wonder, so he only lands beside it.
- **Since 2026-12-27 the town that you find looks like your own**, in architecture and age: its buildings are made anew as yours, and the chat names each one. Walls keep the look of nobody ([Gaia](../README.md#gaia)). Not seen in this mission.
- Vitellius and Otho build a Market, so that they can farm. Galba builds a lost Barracks or Stable again.
- Otho can build a farm once as many villagers live as are wanted on the level, where that is under 8. Before, a farm took 8 villagers, so on some levels there was none.
- **At second 0** (computed from the places in the file, not seen in the game): four Long Swordsmen of Vitellius stand a tile from your four Legions at the Wonder, so they fight at once, and not from minute 2. We leave the places as the file has them.
- **When something joins you**, a message in the middle of the screen says so: "A village has joined you" (3 groups), "A camp has joined you", "Houses have joined you", "A House has joined you", "A Storage Pit has joined you", "A Dock has joined you", "Villagers have joined you", "Priests have joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
- **You see what your ally sees only after you research Writing** at a Government Center, which villagers who join you can build ([the rule](../README.md#an-allys-sight)). Writing is off in your options and on again by a trigger.
