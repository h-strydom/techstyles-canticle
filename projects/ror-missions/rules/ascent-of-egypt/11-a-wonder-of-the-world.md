# A Wonder of the World

[Ascent of Egypt](../README.md), mission 11.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 3a07123f28ab523b -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Kingdom of Egypt (1) | blue | Egyptian | Bronze Age | 50 | 400, 250, 100, 100 |
| Canaanites (2) | red | Phoenician | Bronze Age | 50 | 2000, 3000, 2000, 0 |
| Canaanites (3) | yellow | Phoenician | Bronze Age | 50 | 0, 0, 0, 0 |
| Minoans (4) | brown (here purple) | Minoan | Bronze Age | 50 | 0, 0, 0, 0 |

- You: enemy of Canaanites (2); ally of Canaanites (3), Minoans (4)
- Canaanites (2): ally of Canaanites (3), Minoans (4)
- Canaanites (3): ally of Minoans (4)

On the map for **You**, Kingdom of Egypt (1):

- (104, 45): 5 House, 5 Improved Bowman, 2 Villager, 2 Watch Tower, Dock, Light Transport, Market, Stable, Town Center, Trade Boat
- (112, 24): 2 Farm, 2 Villager, Granary, House

On the map for Canaanites (2):

- (13, 20): 5 Bowman, 5 House, 4 Short Swordsman, 3 Fishing Boat, 3 Watch Tower, 2 Scout Ship, 2 Stone Thrower, Archery Range, Barracks, Dock, Light Transport, Market, Siege Workshop

On the map for Canaanites (3):

- (20, 107): 7 House, 2 Fishing Boat, Dock, Market, Storage Pit, Trade Boat

On the map for Minoans (4):

- (63, 114): 2 House, Dock, Fishing Boat, Market, Trade Boat

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Kingdom of Egypt (1) | Bronze Age to Iron Age | nothing |
| Canaanites (2) | Bronze Age to Iron Age | nothing |
| Canaanites (3) | Bronze Age to Iron Age | nothing |
| Minoans (4) | Bronze Age to Iron Age | nothing |

[A Wonder](../README.md#wonders) may be built by: **You**, Kingdom of Egypt (1).

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- own 1 Wonder

To defeat every enemy does not win by itself.

**You lose** when you are defeated.


Read from the original with the SHA-256 `fa1c38f5250d9dbea8bfb34098bf416b09965b5192cceef389d5e931d39f73b8`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: proposed

### Canaanites (2), red, Phoenician

- **Goal** (shown): Keep you from the Wonder, and guard the gold in their corner.
- **Does** (shown): Starts rich, with 2000 food, 3000 wood and 2000 gold, a Siege Workshop, warships and a transport, but without a villager or a Town Center.
- **Does** (shown): Attacks early, with soldiers who land on your shore and with ships.
- **You** (shown): Prepare defences first. Trade for gold instead of fighting for it.
- **Settings** (assumed): first attack minute 8; size 4 to 10; target your shore and your Dock; never the towns of its allies.

### Canaanites (3), yellow, Phoenician

- **Goal** (shown): Be a harbour for your trade. They are your ally.
- **Does** (shown): Has a Dock, a Market and boats, but no villager and no soldier.
- **Settings** (assumed): first attack none; size none; target none; never fights.

### Minoans (4), brown (here purple), Minoan

- **Goal** (shown): The same as the allied Canaanites: a harbour for your trade.
- **Settings** (assumed): first attack none; size none; target none; never fights.

**Watch in the original:** when the first landing comes, how many land and where. Whether the two harbours trade.

## 5. Open doubts and known faults

- The hint says that soldiers land. Our orders to transports did not land anybody ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)). Without a landing this mission loses its main danger.
- The Canaanites (2) are allies of both harbours, which are allies of you.
- Is a Canaanite army that nobody can feed only as large as its first resources? It has no villager.
