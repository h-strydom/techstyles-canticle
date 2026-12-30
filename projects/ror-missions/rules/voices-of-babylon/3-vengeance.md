# Vengeance

[Voices of Babylon](../README.md), mission 3.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 1e05a24bfd0b6f34 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Babylonians (1) | blue | Babylonian | Bronze Age | 50 (ours 200) | 650, 500, 200, 450 |
| Babylon (2) | red | Babylonian | Iron Age | 50 (ours 200) | 0, 0, 0, 0 |
| Hittite Looters (3) | yellow | Hittite | Bronze Age | 50 (ours 200) | 0, 0, 0, 0 |
| Hittite Army (4) | brown (here purple) | Hittite | Bronze Age | 50 (ours 200) | 500, 500, 0, 500 |

- You: ally of Babylon (2); enemy of Hittite Looters (3), Hittite Army (4)
- Babylon (2): enemy of Hittite Looters (3), Hittite Army (4)
- Hittite Looters (3): ally of Hittite Army (4)

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| Babylon (2) | Hittite Looters (3) | enemy | ally | Babylon is only the houses of your ally. It and the Looters leave each other alone. |
| Hittite Looters (3) | Babylon (2) | enemy | ally | Babylon is only the houses of your ally. It and the Looters leave each other alone. |

On the map for **You**, Babylonians (1):

- (12, 27): 4 Composite Bowman, 4 Villager
- (10, 101): 3 Composite Bowman
- (22, 101): 3 Composite Bowman

On the map for Babylon (2):

- (76, 8): 5 House, 3 Farm, Granary
- (96, 28): 5 House, 3 Farm, Granary
- (61, 31): 4 House, Farm
- (58, 76): 3 House, 2 Farm
- (9, 99): 2 House, Archery Range, Government Center
- (29, 97): 3 House, Temple
- (42, 50): 4 House
- (43, 111): 3 House
- (53, 116): 3 House
- (115, 12): 2 House
- (79, 57): Farm
- 142 pieces of Fortified Wall, (4, 87) to (33, 117)

On the map for Hittite Looters (3):

- (17, 101): 6 Broad Swordsman, 5 Chariot, 3 Chariot Archer, 2 Stone Thrower
- (44, 51): 3 Broad Swordsman, 2 Chariot
- (42, 115): 2 Chariot, Chariot Archer, Stone Thrower
- (19, 82): Chariot, Stone Thrower
- (96, 31): 2 Chariot
- (78, 7): 2 Chariot
- (58, 79): 2 Broad Swordsman
- (60, 35): 2 Broad Swordsman
- (4, 84): Chariot Archer

On the map for Hittite Army (4):

- (99, 72): 5 House, 5 Villager, 2 Sentry Tower, Archery Range, Barracks, Granary, Town Center

Gaia, meant for you and for no computer player:

- (98, 8): 3 Broad Swordsman, 2 Composite Bowman
- (59, 51): 3 Composite Bowman, Scout

Gaia, and owned by whoever captures it:

- (19, 94): Ruins

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Babylonians (1) | Bronze Age to Iron Age | nothing |
| Babylon (2) | Iron Age | nothing |
| Hittite Looters (3) | Bronze Age to Iron Age | nothing |
| Hittite Army (4) | Bronze Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- hold the Ruins at (19, 94)
- Hittite Army (4) is defeated

**You also win** when this is true: all enemies are defeated: Hittite Looters (3), Hittite Army (4).

**You lose** when you are defeated.


Read from the original with the SHA-256 `b154f17cdb254acb519ba059e3d9574ace00dce0b9a22cbc4a2cbc9c8351238f`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **You begin with four Composite Bowmen.** The file gives you six more in the ruined city, among the Looters, where they died after 23 seconds in Return of Rome. The wiki names the four and your villagers as what you begin with. So the six wait there as nobody's, as the other scattered soldiers of this mission do, and are yours when you come to them. The game gives a soldier of nobody to whoever finds him, but not surely where a Looter stands as near, so a trigger gives you each of the two groups when a villager, a soldier or a Priest of yours is within 4 tiles. Your flags there do not count.
- **The Looters and Babylon leave each other alone.** In the file they are at war, and in Return of Rome they burned the villages: "Babylon defeated" stood on the screen after 66 seconds. No source says how this went in AoE1 DE, so this is our choice. They are your enemy as in the file.
- **The Hittite Army attacks you with ships.** The person asked for it on 2026-12-29: "purple never attacks with it's ships or lands", "let it attack with ships at least". A guide says that it practically never comes, and this word replaces it. The first ships come at minute 15 on Moderate, 2 to 6 of them, every 6 minutes; later and fewer on Easy, sooner and more on Hard. It builds two Docks and has 16 villagers. From minute 22 on Moderate it also sets soldiers ashore, 4 to 8 by level with bowmen among them, every 8 minutes, on a beach 16 tiles from your camp that keeps clear of the Looters. The person wrote "ships or lands", so both. "Patrol its island with units": 3 soldiers on Easy, 4 on Moderate and 5 on Hard, one who shoots among them, walk a round past its camp, its shores and its villagers the whole time, fight what they meet, and come home when its town is attacked. Its guards stay where they are.

## 4. Intended behaviour

Status: proposed

### Babylon (2), red, Babylonian

- **Goal** (shown): None. These are the ruined villages and the fallen city, on your side.
- **Does** (shown): Owns houses and farms, and nobody lives there. The Looters stand among them.
- **Settings** (assumed): first attack none; size none; target none; never acts.

### Hittite Looters (3), yellow, Hittite

- **Goal** (shown): Plunder the land and the city.
- **Does** (shown): 32 soldiers and siege weapons in nine groups, each at a village or in the ruins of the city. Nothing to train more.
- **Does** (assumed): Guard. Each group fights whoever of yours it can see from its place. It leaves the villages alone, by our choice.
- **You** (shown): Clear one place after the other, and find your own scattered Archers.
- **Settings** (assumed): first attack none; size one group; target what comes near; never leaves its places.

### Hittite Army (4), brown (here purple), Hittite

- **Goal** (shown): Hold the camp until it goes home with the loot.
- **Does** (shown): A camp with five villagers, two towers and no soldier yet.
- **Does** (assumed): General opponent, the only one that grows.
- **Does** (described, Wiki excerpt): Has few soldiers. Sentry Towers and Scout Ships guard the camp.
- **Does** (described, Full guide): Practically never attacks your island. Later it trains Hoplites.
- **Does** (assumed): Its army does not get better with time, because it has few soldiers.
- **You** (shown): Burn the camp. Win the river first.
- **Does** (assumed): Attacks your shore with ships, more of them each time. A patrol of its soldiers walks round its own island.
- **Settings** (assumed): first attack minute 15; size 2 to 6; target your Docks, boats and warships, and from minute 22 a few soldiers set ashore below the walls of Babylon at (36, 93) or in the west at (18, 41): where it has seen something of you, and in turn, the west first, when that is so for both or neither (nobody in the west met the landing at Babylon in the game on 2026-12-30); never lands in your camp.

**Watch in the original:** whether the Looters burn the villages, and whether they come to your camp.

## 5. Open doubts and known faults

- The Hittite Army builds a lost Barracks or Archery Range again, as a general opponent does.
- Seen on 2026-12-27 in Return of Rome: the Looters shot the six Composite Bowmen beside them at once, and burned the villages.
- To hold the Ruins means that nobody else came by last. Looters stand close to them.
- The guide on Hardest says that nearly nothing comes, and for a time it stayed at home. Since 2026-12-29 it attacks with ships, by the user's word.
- It has no Dock and no ship on the map at the start, so the first wave needs a Dock that it builds. Not seen in the game.
- **Seen in the game on 2026-12-27:** the Looters leave the six waiting Bowmen and the villages alone; all six join in the second your men arrive.
- **When something joins you**, a message in the middle of the screen says so: "Composite Bowmen have joined you", "Soldiers have joined you" (2 groups). With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
