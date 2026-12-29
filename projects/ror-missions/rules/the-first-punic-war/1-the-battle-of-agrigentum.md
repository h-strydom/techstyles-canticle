# The Battle of Agrigentum

[The First Punic War](../README.md), mission 1.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 594379d0ec18ead7 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Carthaginians (1) | blue | Carthaginian | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Romans (2) | red | Roman | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Romans (3) | yellow | Roman | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |

- You: enemy of Romans (2), Romans (3)
- Romans (2): ally of Romans (3)

On the map for **You**, Carthaginians (1):

- (86, 82): 11 House, 8 Hoplite, 5 Villager, 3 Farm, 3 Watch Tower, 2 Dock, 2 Fishing Boat, 2 Granary, 2 Scout Ship, Archery Range, Barracks, Government Center, Light Transport, Market, Stable, Storage Pit, Temple, Town Center, War Elephant
- (111, 74): House, Storage Pit
- 72 pieces of Medium Wall, (71, 61) to (104, 97)

On the map for Romans (2):

- (26, 46): 8 House, 8 Short Swordsman, 5 Sentry Tower, 3 Barracks, 3 Villager, 2 Dock, Government Center, Granary, Market, Scout, Stable, Storage Pit, Temple, Town Center
- 69 pieces of Medium Wall, (11, 39) to (36, 66)

On the map for Romans (3):

- (88, 8): 12 Short Swordsman, 8 House, 4 Sentry Tower, 3 Barracks, 3 Villager, 2 Dock, Government Center, Granary, Market, Scout, Stable, Temple, Town Center
- 82 pieces of Medium Wall, (68, 0) to (97, 23)

Gaia, meant for you and for no computer player:

- (15, 5): 6 Cavalry

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Carthaginians (1) | Bronze Age to Iron Age | nothing |
| Romans (2) | Bronze Age to Iron Age | nothing |
| Romans (3) | Bronze Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- the Government Center of Romans (3) at (80, 7) is destroyed
- the Government Center of Romans (2) at (27, 54) is destroyed

**You also win** when this is true: all enemies are defeated: Romans (2), Romans (3).

**You lose** when you are defeated, or when one of these reaches its goal:

- Romans (2): the Government Center at (86, 76) is destroyed
- Romans (3): the Government Center at (86, 76) is destroyed


Read from the original with the SHA-256 `308dbb379bfccd770ad2c1a8f7f91a3f64d671e91dcbe036583453196e35b48a`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: proposed

### Romans (2), red, Roman

- **Goal** (shown): Destroy your Government Center. That alone loses the mission for you.
- **Does** (shown): A walled town with eight Short Swordsmen, three Barracks and five Sentry Towers.
- **Does** (assumed): General opponent that always goes for swordsmen.
- **Does** (described, Wiki excerpt): The weaker of the two, in an open town. It also builds ships.
- **Does** (assumed): Not a weak town in our build: only its town is open. It attacks in waves as large as those of the other.
- **Settings** (assumed): first attack minute 10; size 4 to 12; target your Government Center; never leaves its own without a guard.

### Romans (3), yellow, Roman

- **Goal** (shown): The same, from the other side.
- **Does** (shown): A walled town with 12 Short Swordsmen and three Barracks.
- **Does** (assumed): General opponent that always goes for swordsmen.
- **Does** (described, Wiki excerpt): Lives on an island of its own, and trains Stone Throwers too.
- **You** (shown): Only the two Government Centers count. Reach the Numidian riders in the west, who will help you.
- **Settings** (assumed): first attack minute 13; size 4 to 12; target your Government Center; never leaves its own without a guard.

**Watch in the original:** whether both armies come at one time, and whether they come by land or by sea.

## 5. Open doubts and known faults

- Your Government Center at (86, 76) is the object with the number 0 in the file. A reader that takes 0 for "none" misses the defeat.
- On Hardest, eight Hoplites and one War Elephant destroyed both Government Centers in one march, says the full guide. So both are weak for some minutes, and that belongs to the mission.
- The full guide marched to yellow on foot, and the wiki calls its land an island. If yellow comes over the water, it must land.
- Yellow stands on the same land as you, by the ground of the file, so it comes on foot. Red sends two warships from minute 14.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)).
- Both Roman towns build a lost Barracks again, and the red one also a lost Dock.
- **When something joins you**, a message in the middle of the screen says so: "Cavalry have joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
