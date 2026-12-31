# Xenophon's March

[Glory of Greece](../README.md), mission 7.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 17fa2db67a990c16 -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Greek Mercenaries (1) | blue | Greek | after the Iron Age | 50 (ours 200) | 120, 350, 100, 0 |
| Persia (2) | red | Persian | after the Iron Age | 50 (ours 200) | 0, 0, 0, 0 |
| Persia (3) | yellow | Persian | after the Iron Age | 50 (ours 200) | 0, 0, 0, 0 |
| Persia (4) | brown (here purple) | Persian | after the Iron Age | 50 (ours 200) | 0, 0, 0, 0 |
| Persia (5) | orange | Persian | after the Iron Age | 50 (ours 200) | 0, 0, 0, 0 |

- Persia (2): ally of Persia (3), Persia (4), Persia (5)
- Persia (3): ally of Persia (4), Persia (5)
- Persia (4): ally of Persia (5)
- **Not the same both ways:** You see Persia (2) as neutral, and Persia (2) sees you as enemy
- **Not the same both ways:** You see Persia (3) as neutral, and Persia (3) sees you as enemy
- **Not the same both ways:** You see Persia (4) as neutral, and Persia (4) sees you as enemy
- **Not the same both ways:** You see Persia (5) as neutral, and Persia (5) sees you as enemy

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| **You**, Greek Mercenaries (1) | Persia (2) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |
| **You**, Greek Mercenaries (1) | Persia (3) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |
| **You**, Greek Mercenaries (1) | Persia (4) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |
| **You**, Greek Mercenaries (1) | Persia (5) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |

On the map for **You**, Greek Mercenaries (1):

- (3, 137): 8 Phalanx, 4 Villager, 2 Ballista, Priest
- (137, 3): 4 House, Government Center, Market

On the map for Persia (2):

- (35, 25): 7 Broad Swordsman, 3 House, 2 War Elephant, Barracks, Stable, Town Center

On the map for Persia (3):

- (44, 130): 6 Broad Swordsman, 4 House, 3 Horse Archer, 2 Composite Bowman, Archery Range, Barracks, Sentry Tower, Stable, Town Center
- (44, 64): 4 Composite Bowman, 2 House, Sentry Tower

On the map for Persia (4):

- (131, 137): 5 House, 4 Broad Swordsman, 4 Cavalry, Barracks, Stable, Town Center
- (81, 130): 6 Broad Swordsman, Guard Tower
- 14 pieces of Fortified Wall, (69, 118) to (131, 128)

On the map for Persia (5):

- (86, 74): 11 House, 7 Long Swordsman, 6 Guard Tower, 4 Cavalry, Barracks, Government Center, Granary, Market, Stable, Storage Pit, Temple, Town Center, Xerxes
- (89, 61): 2 Guard Tower, Dock
- (106, 12): 2 Trireme
- (123, 41): 2 Trireme
- (105, 49): 2 Trireme
- (60, 94): Siege Workshop, Stone Thrower
- (125, 55): Trireme
- (87, 27): Trireme
- (129, 115): Guard Tower
- 66 pieces of Fortified Wall, (65, 78) to (92, 91)

Gaia, meant for you and for no computer player:

- (56, 141): 4 Centurion, 2 Heavy Catapult, General

Gaia, and owned by whoever captures it:

- (68, 81): Artifact

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Greek Mercenaries (1) | Iron Age, with all its technologies | Granary, Market, Government Center |
| Persia (2) | Iron Age, with all its technologies | nothing |
| Persia (3) | Iron Age, with all its technologies | nothing |
| Persia (4) | Iron Age, with all its technologies | nothing |
| Persia (5) | Iron Age, with all its technologies | nothing |

The limits are these buildings and ages. By [the tree of the original](../README.md#technology), this goes with them:

- **You**, Greek Mercenaries (1): All technologies are given from the start, and whether that opens some of this again is not known. Also gone. People, ships, walls and towers: Ballista Tower, Small Wall, Sentry Tower, Medium Wall, Fortified Wall, Guard Tower, Watch Tower. Already standing, and counted as working: Market, Government Center.

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- the Artifact at (68, 81) is brought to the Government Center at (139, 1)
- hold the Artifact at (68, 81)

The file also counts conquest, but it gives you no enemy, so it does not say who would have to fall. Whether it wins with us is in [the rules](../README.md#comfort).

**You lose** when you are defeated, or when one of these reaches its goal:

- Persia (5): 4 Villager of Greek Mercenaries (1) destroyed


Read from the original with the SHA-256 `6fc7f777065ba1dd3b2606b33c8a60c2cd4bdea4c9c52abd066138817ab7794c`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- An objective counts how many of the four villagers of the start still live, of whom at least one must survive, and a message says why when the fourth dies. The mission ends 8 seconds later, so that the message can be read ([our_words.json](../../src/ror_missions/our_words.json)). Villagers whom you train later do not count.
- You see all four Persians as neutral, and they see you as enemies. Both sides are enemies here, because your units would not fight back in Return of Rome.

## 4. Intended behaviour

Status: proposed

### Persia (2), red, Persian

- **Goal** (shown): Stop you on one of the roads.
- **Does** (shown): A small town with nine soldiers, no villager and no resources.
- **Does** (assumed): Guard.
- **Settings** (assumed): first attack none; size all nine; target who comes near; never leaves its valley.

### Persia (3), yellow, Persian

- **Goal** (shown): Stop you on the road from your camp.
- **Does** (shown): A town with 11 soldiers near your start, and an outpost with four Archers.
- **Does** (assumed): Guard.
- **Settings** (assumed): first attack none; size one post; target who comes near; never both posts together.

### Persia (4), brown (here purple), Persian

- **Goal** (shown): Stop you on another road.
- **Does** (shown): A town with Cavalry and a post behind a wall.
- **Does** (assumed): Guard, whose Cavalry follows you a little.
- **Does** (described, Hints guide): Comes out and attacks when you break its walls.
- **Settings** (assumed): first attack none; size one post; target who comes near; never both posts together.

### Persia (5), orange, Persian

- **Goal** (shown): Kill four of your villagers. That is its victory, and you start with four.
- **Does** (shown): Holds the city with the Artifact, with King Xerxes, 11 soldiers, towers, and eight Triremes on the river.
- **Does** (assumed): Guards the city, and its ships guard the water. When villagers come near, it goes for them first.
- **Does** (described, Forum): After an update of 2019 its Triremes attack your far town and Government Center in the north, in some games within the first minutes. Then the mission is lost before you arrive.
- **You** (shown): Bring the Artifact to your Government Center across the water. Supplies are short, so build only what you need.
- **Settings** (assumed): first attack none; size one post, or 1 to 2 ships; target villagers first; never empties the city.

**Watch in the original:** whether villagers whom you train later count as lost ones too. Here only the four of the start count.

## 5. Open doubts and known faults

- The loss of the four villagers of the start loses the mission. An objective counts those who live. Not seen in the game.
- The name of Xerxes for this king is the file's.
- In the original the orange Triremes can destroy your far Government Center, and you cannot prevent it. We leave that out. The owner calls it a good improvement, and it stands in the [comfort list](../../comfort.md).
- **No opponent has a script.** All four Persians are guards: they fight what comes near, and that the game does by itself. So none of them goes for your villagers first, and the Cavalry follows only as far as the game makes it.
- Their Triremes never attack the far Government Center, because nothing sends them.
- **When something joins you**, a message in the middle of the screen says so: "Soldiers have joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
