# Lord of the Euphrates

[Voices of Babylon](../README.md), mission 7.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 806e0ed1e8eed212 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|
| **You**, Babylonians (1) | Babylonian | Bronze Age | 50 | 200, 200, 200, 200 |
| Northern Aramaeans (2) | Babylonian | Bronze Age | 50 | 200, 200, 200, 200 |
| Western Aramaeans (3) | Assyrian | Bronze Age | 50 | 200, 200, 200, 200 |

- You: enemy of Northern Aramaeans (2), Western Aramaeans (3)
- Northern Aramaeans (2): ally of Western Aramaeans (3)

On the map for **You**, Babylonians (1):

- (75, 73): 6 Villager, 3 House, Barracks, Granary, Storage Pit, Town Center
- (61, 80): House

On the map for Northern Aramaeans (2):

- (105, 43): 4 Axeman, 4 House, 3 Villager, 2 Farm, 2 Fishing Boat, Barracks, Dock, Granary, Market, Storage Pit, Town Center
- (111, 29): Stable
- (103, 92): Watch Tower
- (98, 110): Watch Tower
- (119, 84): Watch Tower

On the map for Western Aramaeans (3):

- (16, 14): 6 House, 5 Axeman, 3 Villager, Archery Range, Barracks, Granary, Market, Siege Workshop, Stable, Storage Pit, Town Center
- (38, 33): 5 House, 3 Fishing Boat, 2 Light Transport, 2 Watch Tower, Dock, Scout Ship
- (23, 55): 3 House, Watch Tower
- (48, 1): 3 House
- (19, 44): Watch Tower
- 32 pieces of Medium Wall, (0, 8) to (31, 31)
- 24 pieces of Small Wall, (32, 23) to (43, 35)

Belongs to nobody:

- (119, 110): 4 Chariot Archer, 2 Chariot, 2 Stone Thrower
- (108, 1): Heavy Transport

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Babylonians (1) | Bronze Age to Iron Age | nothing |
| Northern Aramaeans (2) | Bronze Age to Iron Age | nothing |
| Western Aramaeans (3) | Bronze Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- Western Aramaeans (3) is defeated
- Northern Aramaeans (2) is defeated

**You also win** when this is true: all enemies are defeated: Northern Aramaeans (2), Western Aramaeans (3).

**You lose** when you are defeated.


Read from the original with the SHA-256 `7be4af70d9c1e420acd5e94398d9b141a500b17eee5c106eda41468550ebb89a`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: proposed

### Northern Aramaeans (2)

- **Goal** (shown): Take the land on your side of the river.
- **Does** (shown): A town with four Axemen, and three Watch Towers far out.
- **Does** (assumed): General opponent, the nearer one, who attacks first.
- **Settings** (assumed): first attack minute 10; size 4 to 10; target your town; never by ship.

### Western Aramaeans (3)

- **Goal** (shown): Hold the far side of the river and come over it.
- **Does** (shown): Towns behind walls, five Axemen, a Siege Workshop, a Dock and two transports.
- **Does** (assumed): General opponent, the later one.
- **You** (shown): Enemies come from all sides, so walls and towers come first. Look for the help that Assyria sent, in the desert and on the river.
- **Settings** (assumed): first attack minute 15; size 4 to 12; target your town and Dock; never leaves its walls without towers' cover.

**Watch in the original:** whether the Western Aramaeans use their transports.

## 5. Open doubts and known faults

- The transports ask for a landing, which our orders cannot do today ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)). Is there a crossing on foot?
