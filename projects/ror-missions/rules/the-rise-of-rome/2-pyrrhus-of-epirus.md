# Pyrrhus of Epirus

[The Rise of Rome](../README.md), mission 2.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 3dca859a1e4041d4 -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Romans (1) | blue | Roman | Tool Age | 50 (ours 200) | 200, 600, 200, 200 |
| Army of Pyrrhus (2) | red | Macedonian | after the Iron Age | 50 (ours 200) | 0, 1000, 0, 0 |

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

Gaia, and owned by whoever captures it:

- (43, 57): Ruins

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Romans (1) | Tool Age to Iron Age | nothing |
| Army of Pyrrhus (2) | Iron Age, with all its technologies | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- Army of Pyrrhus (2) is defeated

**You lose** when you are defeated, or when one of these reaches its goal:

- Army of Pyrrhus (2): the Town Center at (82, 125) is destroyed; and the Town Center at (132, 97) is destroyed


Read from the original with the SHA-256 `c055f5cb73f305adfbabf666156a569bcb9d1bc9796b863a6957b3100398f25d`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- The Flares stand where the original has them. Return of Rome has a flare of its own.

## 4. Intended behaviour

Status: proposed

### Army of Pyrrhus (2), red, Macedonian

- **Goal** (shown): Destroy your two Town Centers. When both are gone, it has won.
- **Does** (shown): Has every technology, War and Archer Elephants, Centurions, Cataphracts and warships with five Heavy Transports. Its food is 0, and twelve villagers work.
- **Does** (assumed): Moves slowly, always with elephants and Centurions.
- **Does** (described, Full guide and Wiki excerpt): Comes by land and by sea. Triremes and Catapult Triremes begin after a few minutes. Heavy Transports land strong soldiers, and one ship full of them can cost you a town.
- **You** (shown): Defend first and grow. Attack from two sides, so that the slow army walks to the wrong one.
- **Settings** (assumed): first attack minute 10 by land, warships from minute 6 and a transport from minute 14; size 2 to 5 ships, 4 to 12 soldiers, 8 to a transport; target the nearer Town Center, then the other; never leaves its slow units behind.

**Watch in the original:** which Town Center it attacks first, in which minute the first transport lands, and how many soldiers it brings.

## 5. Open doubts and known faults

- What the Flares do in the original is not known. We guess that they only mark places. Does a player see them?
- **This mission needs a landing.** Our orders to transports landed nobody in earlier tests ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)). The build has a landing all the same, which no run in the game has shown yet. See [the list](../README.md#landings).
- His waves by land aim only at what they reach on foot. The build lands on the free beach nearest to your largest town, 8 men at a time on Moderate. How many a Heavy Transport holds in Return of Rome, and whether a script unloads it, is to be seen.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)).
- Pyrrhus builds a lost Barracks, Stable or Dock again. When all his transports are sunk he builds a new one, and while he has none, a warship is trained only with 300 wood (our choice, so that the transport gets its wood).
- **The first landing** comes at minute 14 on Moderate and not at minute 9 (our choice, 4394): you start in the Tool Age, and the owner had landings too early in Yamato.
