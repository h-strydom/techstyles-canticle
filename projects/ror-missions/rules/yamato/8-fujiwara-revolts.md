# Fujiwara Revolts

[Yamato, Empire of the Rising Sun](../README.md), mission 8.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: c8d7786616225ff1 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Emperor Shomu (1) | blue | Yamato | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |
| Fujiwara (2) | red | Shang | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |

- You: enemy of Fujiwara (2)

On the map for **You**, Emperor Shomu (1):

- (101, 27): 12 House, 8 Villager, 3 Cavalry, 3 Farm, 3 Improved Bowman, 3 Short Swordsman, 2 Scout Ship, 2 Storage Pit, Archery Range, Barracks, Dock, Government Center, Granary, Market, Priest, Sentry Tower, Stable, Temple, Town Center
- (92, 38): Sentry Tower
- 49 pieces of Fortified Wall, (88, 11) to (119, 41)

On the map for Fujiwara (2):

- (23, 101): 12 House, 10 Villager, 3 Chariot Archer, Archery Range, Barracks, Government Center, Market, Siege Workshop, Stable, Town Center
- (59, 42): 5 House, 2 Broad Swordsman, Guard Tower
- (39, 34): 4 House, Broad Swordsman, Dock, Fishing Ship, Guard Tower
- (7, 38): 4 House, Broad Swordsman, Dock, Fishing Ship, Guard Tower
- (63, 109): 4 House, 2 Broad Swordsman, Guard Tower
- (104, 58): 3 House, 2 Broad Swordsman, Guard Tower, Storage Pit
- (84, 92): 4 House, Dock, Guard Tower
- (29, 57): 3 Broad Swordsman, Guard Tower
- (23, 20): 4 War Galley
- (80, 67): Guard Tower
- spread out, (20, 9) to (106, 96): 4 Guard Tower
- 126 pieces of Medium Wall, (3, 31) to (110, 119)

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Emperor Shomu (1) | Iron Age | nothing |
| Fujiwara (2) | Iron Age | Dock |

[A Wonder](../README.md#wonders) may be built by: **You**, Emperor Shomu (1), Fujiwara (2).

The limits are these buildings and ages. By [the tree of the original](../README.md#technology), this goes with them:

- Fujiwara (2): Already standing, and counted as working: Dock.

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- Fujiwara (2) has no Siege Workshop left
- Fujiwara (2) has no Dock left
- Fujiwara (2) has no Stable left
- Fujiwara (2) has no Archery Range left
- Fujiwara (2) has no Barracks left
- Fujiwara (2) has no Town Center left

**You also win** when this is true: all enemies are defeated: Fujiwara (2).

**You also win** when this is true: a Wonder stands for 2000 years.

**You lose** when you are defeated.

The standard rules count for the others as well: an opponent wins when a Wonder stands for 2000 years.


Read from the original with the SHA-256 `417f9865ea0f37800c207e3c0a67cd2599c836a2d17b8ee234bcaa678d0dad37`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **A kind of building that was gone once stays counted, and six of six wins** (the owner, 2026-12-30: "the building count doesn't work, you end up needing to defeat them"). In the original all six must be gone at the same time. The Fujiwara build theirs again, so only conquest won. Seen to work in the game with 1130.
- **Each of the six kinds has its own objective with a counter** (ticket 4386; the owner, 2026-12-31: "Docks, market goverment centre don't count, but the victory condition does work now."). One counter over the six kinds did not move when one of the three Docks fell, and named nothing. A line above them says that no other building counts, so Market and Government Center have no line. Not seen in the game.
- **On Hard the Fujiwara pause 180 seconds between waves, 15 more than before.** Since every wave has soldiers who shoot, they train Chariot Archers for it, and their 40 villagers on Hard, the most that they get, do not bring the price of a wave in 165 seconds. Moderate and Easy keep their pauses. Not seen in the game.

## 4. Intended behaviour

Status: proposed

### Fujiwara (2), red, Shang

- **Goal** (shown): Hold the revolt on the other side of the strait.
- **Does** (shown): One main town with ten villagers behind walls, seven guarded villages, and four War Galleys. It may not build a new Dock.
- **Does** (described, Full guide): Sends waves of soldiers against your fortress from early on. Its main town in the south is poorly guarded meanwhile.
- **Does** (seen): Never builds a Wonder.
- **Does** (described, Wiki excerpt): Builds its Town Center and military buildings again, and may give up when most of its economy is gone.
- **You** (shown): Build a base across the strait. The river in the west leads behind its defences.
- **Settings** (assumed): first attack minute 10; size 5 to 14; target your fortress, or your base on its side; never takes soldiers out of the villages.

**Watch in the original:** how the soldiers of red come to your fortress: on foot, or by ship?

## 5. Open doubts and known faults

- To win, six kinds of buildings must all be gone: Town Center, Barracks, Archery Range, Stable, Siege Workshop and Dock. The player of the original only hears "destroy the revolt", so our objectives name the six kinds and count what of each is gone. The counter of the Docks goes from 0 to 3, the others from 0 to 1.
- It can build most of these again as long as a villager lives.
- The standard rules of the file let an opponent win by a Wonder too, and the table in the [README](../README.md#wonders) lists the Fujiwara for that. The owner says that they never try it. So their AI builds none.
- His answer can also mean that he won before they began one. No guide tells of a Wonder here either, so we keep it.
- Your fortress and the main town of the Fujiwara are one land, so their waves walk. They resign nowhere in our build, although the wiki says that they may.
- **Seen in the game on 2026-12-28:** it can be won and lost, without a script error.
