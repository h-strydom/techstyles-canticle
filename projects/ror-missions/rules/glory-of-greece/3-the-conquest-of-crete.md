# The Conquest of Crete

[Glory of Greece](../README.md), mission 3.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 9c85785f2240ffb0 -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Mycenaeans (1) | blue | Greek | Bronze Age | 50 (ours 200) | 300, 250, 100, 100 |
| Pelasgians (2) | red | Greek | Bronze Age | 50 (ours 200) | 150, 100, 100, 50 |
| Minoans (3) | yellow | Minoan | Bronze Age | 50 (ours 200) | 500, 500, 500, 100 |
| Minoan Scouts (4) | brown (here purple) | Minoan | Bronze Age | 50 (ours 200) | 200, 500, 500, 0 (ours 600, 500, 500, 0) |

- You: enemy of Pelasgians (2), Minoans (3), Minoan Scouts (4)
- Pelasgians (2): ally of Minoans (3), Minoan Scouts (4)
- Minoans (3): ally of Minoan Scouts (4)

On the map for **You**, Mycenaeans (1):

- (143, 28): 4 Cavalry
- (124, 9): 4 Composite Bowman

On the map for Pelasgians (2):

- (128, 114): 7 House, 4 Villager, 3 Sentry Tower, Barracks, Dock, Market, Town Center
- (84, 124): 6 House, 2 Dock, 2 Sentry Tower, Villager
- (126, 80): 3 Hoplite, Sentry Tower, Siege Workshop
- (94, 74): 3 Hoplite, Government Center, Granary
- (85, 102): Sentry Tower
- (106, 103): Sentry Tower
- (109, 76): Storage Pit
- 123 pieces of Medium Wall, (79, 68) to (138, 124)

On the map for Minoans (3):

- (116, 10): 17 Improved Bowman, 12 House, 5 Priest, 5 Sentry Tower, 4 Short Swordsman, 3 Villager, 2 Cavalry, Temple, Town Center
- (88, 32): 10 Improved Bowman, 6 Sentry Tower, 4 House, 4 Short Swordsman
- (85, 5): 6 House, 6 Improved Bowman, 2 Priest, 2 Sentry Tower, 2 Short Swordsman
- (49, 14): 4 Sentry Tower, 2 Improved Bowman, 2 Short Swordsman
- (64, 33): 4 Improved Bowman, 2 Short Swordsman
- (132, 42): 3 Improved Bowman, 2 Short Swordsman
- (116, 32): Sentry Tower
- (61, 1): Sentry Tower
- (136, 53): Sentry Tower
- 19 pieces of Medium Wall, (103, 0) to (103, 20)
- 8 pieces of Small Wall, (126, 0) to (128, 2)

On the map for Minoan Scouts (4):

- (10, 43): 14 House, 6 Improved Bowman, 4 Sentry Tower, 2 Archery Range, Market, Town Center, Villager
- (50, 108): 3 Improved Bowman, 3 Short Swordsman, Sentry Tower
- (71, 66): 3 Short Swordsman, 2 Improved Bowman, Sentry Tower
- (53, 74): 2 Improved Bowman, 2 Short Swordsman, Sentry Tower
- (43, 88): 3 Short Swordsman, Ballista, Sentry Tower
- (35, 38): 5 Short Swordsman
- (3, 67): 2 Improved Bowman, Sentry Tower, Short Swordsman
- (45, 56): 2 Improved Bowman, Sentry Tower
- (26, 61): 3 Short Swordsman
- (114, 53): 3 Short Swordsman
- (69, 45): 3 Short Swordsman

Gaia, meant for you and for no computer player:

- (11, 114): 16 House, 10 Villager, 8 Hoplite, 4 Improved Bowman, 4 Priest, 2 Farm, 2 Guard Tower, Archery Range, Barracks, Dock, Government Center, Granary, Market, Siege Workshop, Stable, Storage Pit, Temple, Town Center, Trade Workshop
- (96, 88): 3 Improved Bowman, Cavalry
- (22, 14): 3 Improved Bowman, Cavalry
- (33, 72): 3 Improved Bowman
- (62, 83): 2 Cavalry
- (39, 128): Guard Tower
- (28, 108): Guard Tower
- 69 pieces of Fortified Wall, (0, 96) to (37, 130)

Gaia, and owned by whoever captures it:

- (127, 1): Artifact

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Mycenaeans (1) | Bronze Age | nothing |
| Pelasgians (2) | Bronze Age | nothing |
| Minoans (3) | Bronze Age | nothing |
| Minoan Scouts (4) | Bronze Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- hold the Artifact at (127, 1)
- the Temple of Minoans (3) at (124, 1) is destroyed

To defeat every enemy does not win by itself.

**You lose** when you are defeated.


Read from the original with the SHA-256 `0b432fcc0dcb62d45cc4fac9bcaed73ccd282751a501251b141c68f76dd7b9c6`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **The town of nobody comes to you as a whole**, with its walls and people, when something of yours comes within 4 tiles of it. A trigger does it ([Gaia](../README.md#gaia)). The owner, 2026-12-27: "you should only get the base when you get there, you needs to actually run your units back".
- **Your flag beside that town, at (9, 90), belongs to nobody here.** The town was yours in the first second, probably because of it: it stands one tile outside the areas of our trigger, and nothing else of yours is near.

## 4. Intended behaviour

Status: proposed

### Pelasgians (2), red, Greek

- **Goal** (shown): Help the Minoans. They are the people of the land who support them.
- **Does** (assumed): Defends its walled towns, as a general opponent that comes late.
- **You** (shown): Go carefully after your escape, and look for friends first.
- **Settings** (assumed): first attack minute 25; size 4 to 10; target your new base; never before you have a base.

### Minoans (3), yellow, Minoan

- **Goal** (shown): Kill you at the start, and keep the Artifact and the Temple.
- **Does** (shown): Many Archers and Priests stand around your first soldiers. Later it holds the Temple in the corner.
- **Does** (assumed): Hunts you only as far as its own towers. After that it is a general opponent that defends.
- **Does** (described, Hints guide): Uses many Stone Throwers later on.
- **You** (shown): Run at once. Come back with the troops who join you.
- **Settings** (assumed): first attack none; size all who see you; target your first soldiers; never leaves the Temple empty. Their archers fight from the first second, and no wave of theirs leaves.

### Minoan Scouts (4), brown (here purple), Minoan

- **Goal** (assumed): Close the roads of the island.
- **Does** (shown): Ten small posts, each with 2 to 6 soldiers and often a tower. One town with a single villager.
- **Does** (assumed): Guard at every post.
- **Does** (described, Full guide): Defends its corner with a few towers and soldiers only, and falls to your first army.
- **You** (shown): Pass or beat one post at a time.
- **Settings** (assumed): first attack none; size one post; target who comes near; never two posts together. The town trains villagers, and keeps 3 Improved Bowmen around it, as many as stand there at the start, the same on every level. The other posts are never replaced.
- **Difficulty** (assumed): it starts with 400 food more than the file says, on every level. No berries grow near it, and without that gift it had too few villagers to begin a farm.

**Watch in the original:** how the escape works. The hint speaks of helpers who are not on the first screen. Who chases you, and how far?

## 5. Open doubts and known faults

- The first nine soldiers are the only ones you own. Ten villagers, four Priests, four Cavalry and a Town Center are Gaia and wait for you.
- The Pelasgians send nothing before you have a Town Center, and then not before minute 25. A trigger tells their script.
- **The town of nobody** is yours by a trigger, if the game does not give it to you itself ([Gaia](../README.md#gaia)). It was seen in the game, and too early, because of the flag. That it waits now has not been seen.
- The Minoans train Stone Throwers from what they gather, and everybody may have 200 in our build. So their army can grow beyond that of the original. Nothing holds their soldiers to their towers but a short way of 12 tiles to help each other.
- **The owner, 2026-12-27:** the town that you find was Egyptian and of the wrong age, and purple had not enough to start and hold an economy. Since then the buildings of the town are made anew as yours when you get there, Greek and of the Bronze Age, and only its Farms and walls change hands as before ([Gaia](../README.md#gaia)). Purple has a town with a gift. Neither is seen in this mission.
- To defeat all three enemies does not win in the original. With us it does, as [comfort](../README.md#comfort), so purple's town and villagers count with the rest.
- **When something joins you**, a message in the middle of the screen says so: "A town has joined you", "Soldiers have joined you" (2 groups), "Improved Bowmen have joined you", "Cavalry have joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
