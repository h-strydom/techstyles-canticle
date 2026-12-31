# Crossing the Alps

[Enemies of Rome](../README.md), mission 1.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 4e2fc0594781eb49 -->

## 1. Factions

Map: 200 x 200 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Hannibal (1) | blue | Carthaginian | Iron Age | 50 (ours 200) | 200, 500, 0, 0 |
| Tribesmen (2) | red | Choson | Tool Age | 50 (ours 200) | 200, 200, 0, 150 |
| Romans (3) | yellow | Roman | Bronze Age | 50 (ours 200) | 200, 200, 0, 150 |
| Roman Army (4) | brown (here purple) | Roman | Bronze Age | 50 (ours 200) | 1000, 1500, 1000, 150 |
| Tribesmen (5) | orange | Choson | Tool Age | 50 (ours 200) | 200, 200, 0, 150 |

- You: enemy of Tribesmen (2), Romans (3), Roman Army (4), Tribesmen (5)
- Tribesmen (2): ally of Romans (3), Roman Army (4), Tribesmen (5)
- Romans (3): ally of Roman Army (4), Tribesmen (5)
- Roman Army (4): ally of Tribesmen (5)

On the map for **You**, Hannibal (1):

- (28, 14): 6 Elephant Archer, 6 War Elephant, 4 Legion, 2 Armored Elephant, Hannibal, Scout
- (126, 184): 4 Villager

On the map for Tribesmen (2):

- (77, 91): 4 Villager, 2 Farm, 2 House, Barracks, Granary, Storage Pit, Town Center
- (24, 94): 4 House, 3 Villager, 2 Farm, Barracks, Granary, Town Center
- (25, 64): 4 Axeman, 2 Watch Tower, Dock, Fishing Boat
- (66, 94): 2 House, Villager
- (66, 104): Storage Pit
- (61, 17): Watch Tower
- (11, 89): Storage Pit
- 10 pieces of Small Wall, (20, 59) to (33, 64)

On the map for Romans (3):

- (125, 152): 12 Broad Swordsman, 9 Cavalry, 9 Improved Bowman, 7 Sentry Tower, 6 House, 2 Barracks, Archery Range, Government Center, Market, Siege Workshop, Stable, Storage Pit, Temple
- (179, 20): 9 House, 9 Villager, 6 Farm, 4 Sentry Tower, 2 Granary, 2 Stable, 2 Storage Pit, Archery Range, Barracks, Government Center, Market, Siege Workshop, Temple, Town Center
- (125, 122): Storage Pit, Villager
- (155, 12): Storage Pit, Villager
- (144, 148): Sentry Tower
- 113 pieces of Medium Wall, (109, 6) to (190, 192)
- 45 pieces of Small Wall, (116, 155) to (132, 186)

On the map for Roman Army (4):

- (35, 147): 8 Phalanx, 4 Guard Tower, 2 Centurion
- (13, 169): 4 Guard Tower
- (54, 187): 3 Villager, Town Center
- (22, 130): 2 Guard Tower
- (59, 199): House
- 10 pieces of Medium Wall, (21, 129) to (23, 138)

On the map for Tribesmen (5):

- (108, 88): 12 Improved Bowman, 9 Short Swordsman, 4 Catapult, 4 Watch Tower
- (178, 150): 3 Short Swordsman
- (192, 163): 3 Short Swordsman
- (156, 185): 3 Short Swordsman

Gaia, meant for you and for no computer player:

- (160, 164): 4 Broad Swordsman
- (168, 187): 4 Broad Swordsman

Gaia, and owned by whoever captures it:

- (153, 50): Ruins
- (49, 42): Discovery

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Hannibal (1) | Iron Age | Dock, Market, Stable, Temple, Government Center |
| Tribesmen (2) | Tool Age to Iron Age | nothing |
| Romans (3) | Bronze Age to Iron Age | nothing |
| Roman Army (4) | Bronze Age to Iron Age | nothing |
| Tribesmen (5) | Tool Age to Iron Age | nothing |

The limits are these buildings and ages. By [the tree of the original](../README.md#technology), this goes with them:

- **You**, Hannibal (1): Only this is left. Buildings: Granary, Storage Pit, Barracks, Archery Range, Siege Workshop, House; people, ships, walls and towers: Small Wall, Sentry Tower, Medium Wall, Guard Tower, Watch Tower, Stone Thrower, Bowman, Improved Bowman, Ballista, Horse Archer, Elephant Archer, Clubman, Axeman, Short Swordsman, Broad Swordsman, Long Swordsman, Villager, Slinger; technologies: Leather Armor for Infantry, Leather Armor for Archers, Leather Armor for Cavalry, Scale Armor for Infantry, Scale Armor for Archers, Scale Armor for Cavalry, Toolworking, Bronze Shield, Metalworking, Iron Shield, Tower Shield.

No counterpart in Return of Rome:

- A Discovery: Return of Rome does not count it, so a trigger sees who comes near

## 3. Victory and defeat

**You win** when all of this is true:

- Hannibal at (33, 24) is brought into (0, 181) to (19, 199)
- the Armored Elephant at (27, 12) is brought into (0, 183) to (19, 199)
- the Armored Elephant at (27, 25) is brought into (0, 182) to (17, 199)

**You also win** when this is true: all enemies are defeated: Tribesmen (2), Romans (3), Roman Army (4), Tribesmen (5).

**You lose** when you are defeated, or when one of these reaches its goal:

- Tribesmen (2): Hannibal at (33, 24) is destroyed
- Romans (3): the Armored Elephant at (27, 25) is destroyed
- Roman Army (4): the Armored Elephant at (27, 12) is destroyed


Read from the original with the SHA-256 `66f583265cceff132649cf52c812de523dfb89557ebe6cb9231897e31b8d4a8f`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- An objective says from the start that Hannibal and both elephants must survive, and a message says why when one dies. The mission ends 8 seconds later, so that the message can be read ([our_words.json](../../src/ror_missions/our_words.json)).
- The Discovery becomes Ruins. No goal depends on it.
- **Your four villagers at (126, 184) are nobody's** until something of yours comes near, and a message says when they join. In the file they are yours from the start (our choice, 4394, as the Priests of Yamato). They stand inside a closed ring of twelve Small Walls of the Romans (3), as in the file. So they join you from outside, and come out only when the wall is opened.

## 4. Intended behaviour

Status: proposed

### Tribesmen (2), red, Choson

- **Goal** (shown): Kill Hannibal, and with that win.
- **Does** (shown): Mountain villages with eight villagers and four Axemen on your way.
- **Does** (assumed): General opponent of the Tool Age, small.
- **Does** (described, Full guide): Shoots at you with Catapults on the way down.
- **Settings** (assumed): first attack minute 6; size 3 to 6; target Hannibal's army; never far from its valleys.

### Romans (3), yellow, Roman

- **Goal** (shown): Kill the Armored Elephant that stands at (27, 25) at the start.
- **Does** (shown): Two strong bases in the plain with 30 soldiers and 11 villagers.
- **Does** (shown): Has heard of you, and prepares its defences. The longer you wait, the stronger it is.
- **Does** (assumed): General opponent that defends the plain first.
- **Does** (described, Full guide): A troop meets you a few seconds after you reach the first flags. Its Phalanxes are the greatest danger to Hannibal.
- **Settings** (assumed): first attack minute 15; size 4 to 12; target your army where it was seen; never up into the mountains.

### Roman Army (4), brown (here purple), Roman

- **Goal** (shown): Kill the other Armored Elephant, and hold the last pass and the corner where you must arrive.
- **Does** (shown): 10 Phalanxes and Centurions and ten Guard Towers on the last part of the way.
- **Does** (assumed): Guard, with new soldiers from its large stock. It has no building that trains, so it builds a Barracks first.
- **Does** (described, Wiki excerpt): Its towers stand in a row at the last pass. The War Elephants draw their fire, and Hannibal runs through.
- **Settings** (assumed): first attack none; size 4 to 10; target who comes near; never leaves the goal open.

### Tribesmen (5), orange, Choson

- **Goal** (assumed): Close the middle pass.
- **Does** (shown): 34 soldiers and Catapults in four groups, one large at (108, 88). No villager and no building that trains.
- **Does** (assumed): Guard.
- **Settings** (assumed): first attack none; size one group; target who comes near; never two groups together.

**Watch in the original:** whether all opponents hunt you over the whole map, and what freeing the scouts gives you.

## 5. Open doubts and known faults

- Hannibal and both elephants must arrive, and each of them has one opponent who wins by its death. So the loss of any one loses the mission.
- The three target areas are not quite the same size in the file.
- Your four villagers stand far away at (126, 184), behind a Roman wall.
- **Guards or hunters?** A player says that after an update all opponents chased him over the whole map. The full guide met only those on its way. We build guards until somebody has seen the hunt.
- The Tribesmen (2) and the Roman Army (4) build a Market, so that they can farm.
- The Tribesmen (2) and the Roman Army (4) can build a farm once as many villagers live as are wanted on the level, where that is under 8. Before, a farm took 8 villagers, so on some levels there was none.
- **When something joins you**, a message in the middle of the screen says so: "Broad Swordsmen have joined you" (2 groups). With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
