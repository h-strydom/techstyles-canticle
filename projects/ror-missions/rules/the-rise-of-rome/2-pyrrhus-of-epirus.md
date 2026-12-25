# Pyrrhus of Epirus

[The Rise of Rome](../README.md), mission 2.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: d3e7ac30b6a2a74d -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|
| **You**, Romans (1) | Roman | Tool Age | 50 | 200, 600, 200, 200 |
| Army of Pyrrhus (2) | Macedonian | after the Iron Age | 50 | 0, 1000, 0, 0 |

- You: enemy of Army of Pyrrhus (2)

On the map for **You**, Romans (1):

- (82, 125): 6 Improved Bowman, 5 Scout Ship, 5 Watch Tower, 3 Dock, 2 Villager, Archery Range, Fishing Boat, Granary, House, Storage Pit, Town Center
- (132, 97): 6 House, 4 Short Swordsman, 2 Farm, 2 Villager, 2 Watch Tower, Barracks, Granary, Priest, Scout, Stable, Town Center
- (137, 118): 2 Villager, Storage Pit
- (90, 80): 3 Scout Ship
- (118, 128): 2 House
- (108, 118): Dock, Fishing Boat
- (44, 138): 2 Scout Ship
- (91, 95): Watch Tower
- (140, 66): Watch Tower
- (128, 73): Watch Tower

On the map for Army of Pyrrhus (2):

- (23, 38): 18 House, 10 Villager, 8 Centurion, 6 Armored Elephant, 6 Ballista Tower, 6 Elephant Archer, 4 Cataphract, 2 Granary, 2 Scout, 2 Stone Thrower, Archery Range, Barracks, Government Center, Market, Siege Workshop, Stable, Storage Pit, Town Center
- (44, 75): 3 Catapult Trireme, 2 Trireme, Ballista Tower, Dock, Heavy Transport
- (56, 48): 2 Heavy Transport, Ballista Tower
- (33, 90): 2 Trireme, Ballista Tower
- (19, 61): 2 Villager, Granary
- (66, 39): Dock, Heavy Transport
- (8, 90): Ballista Tower, Trireme
- (21, 77): Heavy Transport
- (13, 74): Ballista Tower
- (23, 87): Ballista Tower
- (2, 69): Ballista Tower
- 24 pieces of Fortified Wall, (41, 7) to (97, 58)
- 228 pieces of Medium Wall, (0, 0) to (97, 88)

Belongs to nobody:

- (43, 57): Ruins

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Romans (1) | Tool Age to Iron Age | nothing |
| Army of Pyrrhus (2) | Iron Age, with all its technologies | Wonder |

No counterpart in Return of Rome:

- The Flares, whose use is not known: left out

## 3. Victory and defeat

**You win** when this is true:

- Army of Pyrrhus (2) is defeated

**You also win** when this is true: all enemies are defeated: Army of Pyrrhus (2).

**You lose** when you are defeated, or when one of these reaches its goal:

- Army of Pyrrhus (2): the Town Center at (82, 125) is destroyed; and the Town Center at (132, 97) is destroyed


Read from the original with the SHA-256 `c055f5cb73f305adfbabf666156a569bcb9d1bc9796b863a6957b3100398f25d`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- The Flares are left out. Return of Rome has nothing like them.

## 4. Intended behaviour

Status: proposed

### Army of Pyrrhus (2)

- **Goal** (shown): Destroy your two Town Centers. When both are gone, it has won.
- **Does** (shown): Has every technology, War and Archer Elephants, Centurions, Cataphracts and warships with five Heavy Transports. Its food is 0, and twelve villagers work.
- **Does** (assumed): Moves slowly, always with elephants and Centurions.
- **You** (shown): Defend first and grow. Attack from two sides, so that the slow army walks to the wrong one.
- **Settings** (assumed): first attack minute 10; size 4 to 12; target the nearer Town Center, then the other; never leaves its slow units behind.

**Watch in the original:** which Town Center it attacks first, whether the transports land soldiers, and whether it splits its army.

## 5. Open doubts and known faults

- If the transports land soldiers in the original, we cannot copy that yet ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)).
- What the Flares do in the original is not known. We guess that they only mark places. Does a player see them?
