# The Battle of Kadesh

[Reign of the Hittites](../README.md), mission 3.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: c3152450c7cc9474 -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Hittites (1) | blue | Hittite | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Re Division (2) | red | Egyptian | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Ramesses (3) | yellow | Egyptian | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |

- You: enemy of Re Division (2), Ramesses (3)
- Re Division (2): ally of Ramesses (3)

On the map for **You**, Hittites (1):

- (82, 60): 12 House, 6 Villager, 5 Chariot, 5 Chariot Archer, 4 Bowman, 4 Farm, 4 Short Swordsman, 3 Guard Tower, 3 War Galley, 2 Archery Range, 2 Barracks, 2 Fishing Boat, 2 Stable, Dock, Government Center, Granary, Market, Muwatalli, Scout, Storage Pit, Temple, Town Center
- (90, 79): 2 Villager, Storage Pit
- 117 pieces of Fortified Wall, (72, 31) to (95, 66)
- 12 pieces of Medium Wall, (84, 17) to (84, 30)

On the map for Re Division (2):

- (38, 76): 10 Villager, 9 Chariot, 4 Watch Tower, 2 Archery Range, 2 Stable, Market, Town Center, War Chest
- (17, 80): 2 Dock, 2 Fishing Boat, 2 War Galley

On the map for Ramesses (3):

- (30, 15): 11 Chariot Archer, 10 House, 8 Villager, 7 Guard Tower, 3 Archery Range, 2 Barracks, 2 Dock, 2 Fishing Boat, 2 Priest, 2 Stable, 2 War Galley, Government Center, Granary, Market, Ramesses, Siege Workshop, Temple, Town Center, War Chest
- 87 pieces of Medium Wall, (9, 6) to (34, 27)

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Hittites (1) | Bronze Age | nothing |
| Re Division (2) | Bronze Age to Iron Age | nothing |
| Ramesses (3) | Bronze Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- the War Chest of Ramesses (3) at (17, 9) is brought into (75, 31) to (95, 66)
- the War Chest of Re Division (2) at (36, 79) is brought into (75, 31) to (95, 66)

**You also win** when this is true: all enemies are defeated: Re Division (2), Ramesses (3).

**You lose** when you are defeated.


Read from the original with the SHA-256 `13ac13254eeee5ac1b2799196064032829507832260b856210055046c67887ce`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: approved

### Re Division (2), red, Egyptian

- **Goal** (assumed): Hold its open camp, where its War Chest stands without a wall.
- **Does** (shown): Starts with 9 Chariots, 10 villagers, and no House, Granary or Storage Pit, so it is strong at once and must build before it grows.
- **Does** (assumed): General opponent that begins early with the Chariots it has.
- **Does** (assumed): Its army does not get better with time, because it stays weak. The owner, 2026-12-27: "2nd greek missions as well, they should scale up, the waves feel great but they need to technologically advance. Also do a scan for other missions".
- **You** (shown): An early attack with your own Chariots can cripple it, and gives you that part of the map.
- **Does** (assumed): Weak town. It keeps the shares of its settings.
- **Settings** (assumed): first attack minute 6; size 6 to 9; target your villagers outside the walls; never leaves the War Chest without a guard.

### Ramesses (3), yellow, Egyptian

- **Goal** (shown): Take Kadesh back, and keep its War Chest inside its own walls.
- **Does** (shown): Has a grown town with 11 Chariot Archers, a Siege Workshop and the hero Ramesses.
- **Does** (assumed): Attacks the walls of Kadesh with Stone Throwers and an escort.
- **You** (shown): Archers on your side of the wall hold its troops off. You must still go out for resources.
- **Settings** (assumed): first attack minute 15; size 11 to 16; target the walls and towers of Kadesh; never sends the hero away.

**Watch in the original:** whether siege weapons come, and when. Whether the hero Ramesses marches with the army.

**Proposed, and not approved yet.** The wiki and guides add this. Nothing of it is built before the owner accepts it.

- Re Division (2) (described, Full guide and Wiki excerpt): It is weakly defended, and a rush with your first soldiers takes its War Chest.
- Ramesses (3) (described, Full guide): He comes to your island on foot through the shallows. His army is mostly Archers, Priests and simple infantry, with Chariots that live longer than yours.

## 5. Open doubts and known faults

- Can siege weapons open a wall on our order, and do others follow through the gap ([try 5](../../tries.md))?
- By our calculation the wall of Kadesh has an opening. Does the original wall have it too, or do we miss a piece?
- The old version called it a defeat when a War Chest is destroyed. The file does not.
- No guide tells of siege weapons before the walls of Kadesh. The approved behaviour has them, because Ramesses has a Siege Workshop.
