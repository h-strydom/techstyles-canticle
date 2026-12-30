# The Third Macedonian War

[Enemies of Rome](../README.md), mission 2.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 605652f436a234f9 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Macedonia (1) | blue | Macedonian | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Larissa (2) | red | Greek | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |
| Roman Army (3) | yellow | Roman | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Roman Army (4) | brown (here purple) | Roman | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Greeks (5) | orange | Greek | Tool Age | 50 (ours 200) | 200, 200, 0, 100 |
| Larissa Garrison (6) | green | Greek | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |

- You: enemy of Larissa (2), Roman Army (3), Roman Army (4), Larissa Garrison (6); ally of Greeks (5)
- Larissa (2): ally of Roman Army (3), Roman Army (4), Greeks (5), Larissa Garrison (6)
- Roman Army (3): ally of Roman Army (4), Greeks (5), Larissa Garrison (6)
- Roman Army (4): ally of Greeks (5), Larissa Garrison (6)
- Greeks (5): ally of Larissa Garrison (6)

On the map for **You**, Macedonia (1):

- (10, 61): 6 Hoplite, 6 House, 3 Villager, 2 Cavalry, 2 Watch Tower, Granary, Scout, Storage Pit, Town Center

On the map for Larissa (2):

- (97, 54): 59 House, 13 Market, 9 Barracks, 8 Guard Tower, 4 Stable, 4 Temple, 3 Archery Range, 2 Ballista Tower, 2 Siege Workshop, Government Center, Granary
- (112, 14): Storage Pit, Town Center, Villager
- (87, 105): Town Center, Villager
- (99, 6): Granary
- (58, 52): Ballista Tower
- (57, 65): Ballista Tower
- (111, 104): Storage Pit
- (72, 111): Storage Pit
- 210 pieces of Fortified Wall, (72, 28) to (117, 87)

On the map for Roman Army (3):

- (13, 109): 8 House, 5 Short Swordsman, 4 Barracks, 3 Villager, Market, Town Center
- 40 pieces of Small Wall, (26, 104) to (36, 118)

On the map for Roman Army (4):

- (19, 9): 8 House, 4 Barracks, 4 Slinger, 3 Villager, 2 Scout, Market, Stable, Town Center
- 41 pieces of Small Wall, (32, 0) to (42, 14)

On the map for Greeks (5):

- (73, 2): House, Priest
- (93, 56): Temple
- 26 pieces of Medium Wall, (50, 56) to (62, 60)
- 36 pieces of Small Wall, (49, 3) to (63, 113)

On the map for Larissa Garrison (6):

- (104, 38): 8 Hoplite
- (99, 57): 6 Hoplite, Cataphract
- (84, 56): 3 Hoplite
- (95, 84): 2 Hoplite
- (72, 58): 2 Hoplite
- (98, 76): 2 Hoplite

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Macedonia (1) | Bronze Age to Iron Age | nothing |
| Larissa (2) | Iron Age | nothing |
| Roman Army (3) | Bronze Age to Iron Age | nothing |
| Roman Army (4) | Bronze Age to Iron Age | nothing |
| Greeks (5) | Tool Age to Iron Age | nothing |
| Larissa Garrison (6) | Iron Age | nothing |

The file also names, without effect: **You**, Macedonia (1): Temple, which this people never has.

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- the Government Center of Larissa (2) at (97, 54) is destroyed

**You also win** when this is true: all enemies are defeated: Larissa (2), Roman Army (3), Roman Army (4), Larissa Garrison (6).

**You lose** when you are defeated.


Read from the original with the SHA-256 `3aeb50a7a13768932542975c2605cda05a7b44ecb0bf50bb8a1dfc248439dde6`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: proposed

### Larissa (2), red, Greek

- **Goal** (shown): Protect its Government Center.
- **Does** (shown): A city behind strong walls with twelve towers and two villagers outside.
- **Does** (assumed): Defends, and trains slowly.
- **Does** (described, Wiki excerpt): Trains mostly Cavalry, Ballistas and Priests.
- **Does** (described, Full guide): Raids your camp from the side, over the bridges.
- **Settings** (assumed): first attack minute 18; size 3 to 8; target your camp, over the bridges; never empties the city.

### Roman Army (3), yellow, Roman

- **Goal** (shown): Destroy your camp before you grow. It landed on one side of you.
- **Does** (shown): Four Barracks, five Short Swordsmen and three villagers.
- **Does** (assumed): General opponent that always goes for swordsmen.
- **Does** (described, Full guide): Its camp in the southern corner falls to your first six Hoplites and two riders.
- **Does** (described, Forum): Later waves of Ballistas, Priests and Cavalry come. Whoever does not strike first has a hard time.
- **You** (shown): Your first Hoplites are stronger than all that the Romans have at the start. Let them protect the camp while you build defences.
- **Settings** (assumed): first attack minute 7; size 4 to 12; target your camp; never with ships.

### Roman Army (4), brown (here purple), Roman

- **Goal** (shown): The same, from the other side.
- **Does** (shown): Four Barracks, a Stable, four Slingers and three villagers.
- **Does** (assumed): General opponent.
- **Does** (described, Wiki excerpt): Uses Slingers and Scouts, and trains Axemen.
- **Settings** (assumed): first attack minute 9; size 4 to 12; target your camp; never with ships.

### Greeks (5), orange, Greek

- **Goal** (assumed): None. A priest, a house, a Temple and some walls. Your ally.
- **Settings** (assumed): first attack none; size none; target none; never fights.

### Larissa Garrison (6), green, Greek

- **Goal** (shown): Man the posts inside and before the city.
- **Does** (shown): 23 Hoplites and one Cataphract in six groups.
- **Does** (assumed): Guard.
- **Does** (described, Wiki excerpt): Stays at its posts unless somebody provokes it.
- **You** (shown): Behind the Romans lies a way to the weaker sides of the city.
- **Settings** (assumed): first attack none; size one group; target who comes near; never leaves the city.

**Watch in the original:** whether the two Roman armies attack together.

## 5. Open doubts and known faults

None known.
- Larissa builds a lost Archery Range or Siege Workshop again, and a lost Temple for its Priests.
- Larissa and the Roman Armies can build a farm once as many villagers live as are wanted on the level, where that is under 8. Before, a farm took 8 villagers, so on some levels there was none.
- **You do not see what your ally sees,** and he not what you see (our choice, 4394, as in Capture).
