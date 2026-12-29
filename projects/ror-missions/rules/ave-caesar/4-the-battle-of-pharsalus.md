# The Battle of Pharsalus

[Ave Caesar](../README.md), mission 4.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 4b30c091cd711af3 -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Julius Caesar (1) | blue | Roman | Iron Age | 50 (ours 200) | 200, 500, 0, 200 |
| Metellus Scipio (2) | red | Roman | Iron Age | 50 (ours 200) | 200, 200, 200, 0 |
| Pompey (3) | yellow | Roman | Iron Age | 50 (ours 200) | 500, 500, 200, 200 |

- You: enemy of Metellus Scipio (2), Pompey (3)
- Metellus Scipio (2): ally of Pompey (3)
- Win together with their allies: Metellus Scipio (2), Pompey (3)

On the map for **You**, Julius Caesar (1):

- (138, 101): 4 Long Swordsman, 4 Villager, 2 Hoplite, 2 Stone Thrower, Caesar, Scout

On the map for Metellus Scipio (2):

- (15, 133): 10 House, 6 Villager, 4 Chariot, 3 Stable, 2 Farm, 2 Sentry Tower, Government Center, Granary, Market, Temple, Town Center
- (53, 76): 6 Sentry Tower, 2 Archery Range, 2 Fishing Boat, 2 Hoplite, 2 Improved Bowman, Academy, Dock, House
- (26, 94): 6 Villager, 4 Sentry Tower, 2 Siege Workshop, 2 Stone Thrower
- (65, 112): 3 Sentry Tower, 2 Long Swordsman, Barracks, Scout
- (76, 64): 2 War Galley, Sentry Tower
- (5, 91): Sentry Tower
- (64, 97): Sentry Tower
- 223 pieces of Fortified Wall, (3, 56) to (71, 143)
- 22 pieces of Medium Wall, (38, 57) to (44, 71)

On the map for Pompey (3):

- (55, 37): 10 Sentry Tower
- (99, 41): 9 Sentry Tower
- (93, 13): 2 Barracks, 2 Villager, Granary, Sentry Tower, Stable
- (124, 9): 3 Villager, Siege Workshop, Town Center
- (48, 7): 2 Villager, Storage Pit
- 102 pieces of Fortified Wall, (36, 8) to (102, 46)

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Julius Caesar (1) | Iron Age | nothing |
| Metellus Scipio (2) | Iron Age | nothing |
| Pompey (3) | Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- Pompey (3) is defeated

**You also win** when this is true: all enemies are defeated: Metellus Scipio (2), Pompey (3).

**You lose** when you are defeated, or when one of these reaches its goal:

- Metellus Scipio (2): Caesar at (132, 101) is destroyed
- Pompey (3): Caesar at (132, 101) is destroyed


Read from the original with the SHA-256 `3b72decb98f4c32b6dc51d020ea322a8be062fac0d985c775a29b43884040eb7`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: proposed

### Metellus Scipio (2), red, Roman

- **Goal** (shown): Help Pompey. Both win when Caesar dies.
- **Does** (shown): Holds a large walled land in the west with 12 villagers and few soldiers.
- **Does** (shown): Gives up when Pompey is defeated.
- **Does** (described, Campaign guide): Attacks you after some minutes with Ballistas and Catapults, and breaks your wall at the river. It often leaves the gold there untouched for long.
- **Settings** (assumed): first attack minute 12; size 4 to 12; target your wall at the river, then your camp; never without siege weapons.

### Pompey (3), yellow, Roman

- **Goal** (shown): Destroy Caesar.
- **Does** (shown): A camp behind walls with 20 Sentry Towers, seven villagers and no soldier yet.
- **Does** (assumed): General opponent. It leaves you alone for longer if you leave it alone.
- **You** (shown): Do not provoke him early. Explore, because your first camp has few resources.
- **Settings** (assumed): first attack minute 15; size 4 to 14; target your camp; never leaves the towers behind him without a guard.

**Watch in the original:** whether Pompey (yellow) comes at all before you attack him.

## 5. Open doubts and known faults

- The objectives say that you should not provoke Pompey. Two guides had attacks only from Scipio, and he came by himself.
- Metellus Scipio builds a lost Barracks, Stable, Academy, Archery Range or Siege Workshop again.
