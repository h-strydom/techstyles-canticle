# Mithridates

[The Rise of Rome](../README.md), mission 6.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 179b30333ae492c7 -->

## 1. Factions

Map: 200 x 200 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Romans (1) | blue | Roman | Iron Age | 50 (ours 200) | 200, 300, 0, 150 |
| Macedonia (2) | red | Macedonian | Bronze Age | 50 (ours 200) | 200, 200, 0, 150 |
| Pontus (3) | yellow | Palmyran | after the Iron Age | 50 (ours 200) | 200, 200, 0, 150 |
| Artaxiad Armenia (4) | brown (here purple) | Persian | Iron Age | 50 (ours 200) | 200, 200, 0, 150 |
| Romans (5) | orange | Minoan | Iron Age | 50 (ours 200) | 0, 0, 0, 0 |

- You: enemy of Macedonia (2), Pontus (3), Artaxiad Armenia (4); ally of Romans (5)
- Macedonia (2): ally of Pontus (3), Artaxiad Armenia (4); enemy of Romans (5)
- Pontus (3): ally of Artaxiad Armenia (4); enemy of Romans (5)
- Artaxiad Armenia (4): enemy of Romans (5)

On the map for **You**, Romans (1):

- (14, 162): 12 Long Swordsman, 4 Heavy Cavalry, 3 Heavy Transport, 3 Trireme, 3 Villager, 2 Ballista, 2 Scout
- (8, 182): 3 Trireme

On the map for Macedonia (2):

- (12, 17): 12 House, 8 Villager, 7 Composite Bowman, 4 Broad Swordsman, 4 Cavalry, 3 Storage Pit, 2 Hoplite, 2 Sentry Tower, 2 Stone Thrower, Archery Range, Barracks, Government Center, Granary, Market, Siege Workshop, Stable, Temple, Town Center
- (74, 181): 8 House, 3 Villager, 2 Dock, 2 Fishing Boat, 2 Hoplite, 2 Sentry Tower, Storage Pit, Town Center
- (11, 107): 2 Fishing Boat, Dock, Light Transport, War Galley
- (190, 18): 2 Sentry Tower
- (179, 26): Sentry Tower
- (25, 197): War Galley
- (51, 110): War Galley
- (76, 136): Dock
- 51 pieces of Medium Wall, (22, 34) to (82, 196)

On the map for Pontus (3):

- (177, 105): 18 House, 7 Villager, 4 Ballista Tower, 4 Farm, 2 Heavy Cavalry, 2 Stable, 2 Storage Pit, Archery Range, Barracks, Government Center, Granary, Market, Siege Workshop, Temple, Town Center, Wonder
- (106, 110): 4 Ballista Tower, 4 Heavy Cavalry, 4 House, Archery Range, Barracks, Siege Workshop, Stable
- (96, 152): 4 Heavy Cavalry, 4 House, 2 Ballista Tower, 2 Catapult, Archery Range, Barracks, Siege Workshop, Stable
- (128, 109): 6 War Galley
- (149, 84): 4 Fishing Boat
- (135, 137): 2 Ballista Tower, Cataphract
- (191, 71): 3 Ballista Tower
- (168, 81): 2 Dock, Ballista Tower
- (116, 143): 2 Ballista Tower
- (65, 172): 2 Heavy Cavalry
- spread out, (81, 19) to (188, 172): 9 Ballista Tower, Temple
- 2 pieces of Fortified Wall, (183, 70) to (184, 70)
- 339 pieces of Medium Wall, (80, 70) to (199, 168)

On the map for Artaxiad Armenia (4):

- (182, 180): 13 Villager, Town Center
- (155, 175): 2 Sentry Tower
- (171, 144): 2 Villager
- (85, 179): Sentry Tower
- (77, 192): Sentry Tower
- (161, 103): Ballista Tower
- (199, 99): Ballista Tower
- 9 pieces of Medium Wall, (152, 174) to (153, 185)

On the map for Romans (5):

- (191, 64): 7 Catapult Trireme

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Romans (1) | Iron Age | nothing |
| Macedonia (2) | Bronze Age to Iron Age | Town Center |
| Pontus (3) | Iron Age, with all its technologies | nothing |
| Artaxiad Armenia (4) | Iron Age | nothing |
| Romans (5) | Iron Age | nothing |

The limits are these buildings and ages. By [the tree of the original](../README.md#technology), this goes with them:

- Macedonia (2): Already standing, and counted as working: Town Center.

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- the Wonder of Pontus (3) at (184, 101) is destroyed

**You also win** when this is true: all enemies are defeated: Macedonia (2), Pontus (3), Artaxiad Armenia (4).

**You lose** when you are defeated.


Read from the original with the SHA-256 `a035f7bdd6ca33d358182b2487a6f6ed7dd0127599513e6c6236a108bf4afdd7`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: proposed

### Macedonia (2), red, Macedonian

- **Goal** (shown): Join the revolt of the Greeks against Rome.
- **Does** (shown): Two towns, one near your landing place, with 11 villagers. It may not build a Town Center.
- **Does** (assumed): General opponent, the first you meet.
- **Does** (described, Full guide): Its western town is weak, and falls to your first army.
- **Does** (assumed): Not a weak town in our build: only its western town is weak. It attacks.
- **Settings** (assumed): first attack minute 10; size 4 to 10; target your landing place; never by ship.

### Pontus (3), yellow, Palmyran

- **Goal** (shown): Keep its Wonder at (184, 101).
- **Does** (shown): Has every technology, a wall of 339 pieces, three forts in front of its city, and War Galleys.
- **Does** (assumed): General opponent that defends its forts, and uses its riders.
- **Does** (described, Wiki excerpt): Its ships come out against your fleet. A ship that shoots at a tower and leaves draws them after it.
- **You** (shown): Break its defences from the sea first, then land. Do not try to conquer everything.
- **Settings** (assumed): first attack minute 14; size 5 to 14; target your base; never leaves the Wonder without a guard.

### Artaxiad Armenia (4), brown (here purple), Persian

- **Goal** (shown): Help Pontus as an ally.
- **Does** (shown): 15 villagers and one Town Center, and a few towers. No soldier and no Barracks yet.
- **Does** (assumed): General opponent that grows for a long time first.
- **Settings** (assumed): first attack minute 22; size 5 to 14; target your base; never before Pontus attacked.

### Romans (5), orange, Minoan

- **Goal** (shown): Lie before the coast of Pontus with seven Catapult Triremes. They are your ally.
- **Does** (described, Wiki excerpt): Attacks the buildings of Pontus at the coast.
- **Settings** (assumed): first attack minute 0, which is the start; size 7 ships; target towers at the coast; never comes to your base.

## 5. Open doubts and known faults

- Pontus wins nothing by its Wonder in the file, because the mission is set to conquest.
- The Roman fleet is an ally that fights by itself, says the wiki. No guide commands it, and in the file it belongs to player 5. So it is not yours.
- The build lets the Roman fleet go for the towers and Docks of Pontus, as a script of its own. Where an opponent goes before he has seen you is a place on the coast, which we chose.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)).
- Pontus builds a lost Barracks, Stable or Dock again. Armenia builds a Market, so that it can farm.
- **You see what your ally sees only after you research Writing** at your Government Center ([the rule](../README.md#an-allys-sight)). Writing is off in your options and on again by a trigger.
