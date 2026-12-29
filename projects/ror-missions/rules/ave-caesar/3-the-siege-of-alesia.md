# The Siege of Alesia

[Ave Caesar](../README.md), mission 3.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: e7192758ec91354a -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Julius Caesar (1) | blue | Roman | Iron Age | 50 (ours 200) | 200, 200, 0, 450 |
| Gallic Army (2) | red | Assyrian | Bronze Age | 50 (ours 200) | 1000, 700, 500, 150 |
| Gallic Army (3) | yellow | Assyrian | Bronze Age | 50 (ours 200) | 1200, 1200, 1200, 500 |
| Vercingetorix (4) | brown (here purple) | Greek | Bronze Age | 50 (ours 200) | 0, 0, 0, 0 |
| Gallic Army (5) | orange | Assyrian | Bronze Age | 50 (ours 200) | 2000, 1200, 1600, 500 |

- You: enemy of Gallic Army (2), Gallic Army (3), Vercingetorix (4), Gallic Army (5)
- Gallic Army (2): ally of Gallic Army (3), Vercingetorix (4), Gallic Army (5)
- Gallic Army (3): ally of Vercingetorix (4), Gallic Army (5)
- Vercingetorix (4): ally of Gallic Army (5)
- Win together with their allies: Gallic Army (2), Gallic Army (3), Vercingetorix (4), Gallic Army (5)

On the map for **You**, Julius Caesar (1):

- (58, 127): 4 Legion, 4 Villager, 3 Watch Tower, 2 Improved Bowman, Caesar, Town Center
- (77, 120): 8 House, 2 Watch Tower
- (67, 47): 2 Villager, Watch Tower
- (97, 40): 2 Improved Bowman, Watch Tower
- (51, 66): Improved Bowman, Watch Tower
- (35, 81): Improved Bowman, Watch Tower
- (86, 49): Improved Bowman, Watch Tower
- (108, 53): Improved Bowman, Watch Tower
- (111, 84): Improved Bowman, Watch Tower
- (76, 40): Improved Bowman, Watch Tower
- spread out, (23, 48) to (121, 121): 7 Watch Tower, 3 Improved Bowman
- 471 pieces of Small Wall, (21, 37) to (122, 135)

On the map for Gallic Army (2):

- (76, 77): 8 Cavalry, 6 Villager, 5 Watch Tower, 4 House, 2 Stable, Barracks, Storage Pit, Town Center
- 42 pieces of Small Wall, (65, 65) to (88, 87)

On the map for Gallic Army (3):

- (6, 34): 4 House, Town Center, Villager
- (10, 45): Sentry Tower
- (18, 35): Sentry Tower

On the map for Vercingetorix (4):

- (81, 81): 4 Heavy Horse Archer, 2 Catapult, Vercingetorix
- 20 pieces of Small Wall, (78, 78) to (84, 84)

On the map for Gallic Army (5):

- (139, 120): 3 House, 2 Villager, Town Center
- (143, 132): 2 House
- (120, 129): Sentry Tower
- (123, 117): Sentry Tower
- (130, 107): Sentry Tower

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Julius Caesar (1) | Iron Age | Temple |
| Gallic Army (2) | Bronze Age to Iron Age | nothing |
| Gallic Army (3) | Bronze Age to Iron Age | nothing |
| Vercingetorix (4) | Bronze Age to Iron Age | nothing |
| Gallic Army (5) | Bronze Age to Iron Age | nothing |

The limits are these buildings and ages. By [the tree of the original](../README.md#technology), this goes with them:

- **You**, Julius Caesar (1): Also gone. People, ships, walls and towers: Priest, Legion; technologies: Monotheism, Fanaticism, Mysticism, Zealotry, Polytheism, Medicine, Sacrifice.

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- Vercingetorix of Vercingetorix (4) at (81, 81) is destroyed

**You also win** when this is true: all enemies are defeated: Gallic Army (2), Gallic Army (3), Vercingetorix (4), Gallic Army (5).

**You lose** when you are defeated, or when one of these reaches its goal:

- Gallic Army (2): Caesar at (57, 122) is destroyed
- Gallic Army (3): Caesar at (57, 122) is destroyed
- Vercingetorix (4): Caesar at (57, 122) is destroyed
- Gallic Army (5): Caesar at (57, 122) is destroyed


Read from the original with the SHA-256 `158e113d644d3d2e2b768c9fa9c468e6b0e0cbbeb272d528736db80212a03d35`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- The Flares stand where the original has them. Return of Rome has a flare of its own.

## 4. Intended behaviour

Status: proposed

### Gallic Army (2), red, Assyrian

- **Goal** (shown): Hold Alesia and break out. All four win when Caesar dies.
- **Does** (shown): The town in the middle, inside your ring of walls, with eight Cavalry and six villagers.
- **Does** (assumed): General opponent that attacks the ring from inside.
- **Settings** (assumed): first attack minute 8; size 4 to 10; target the nearest part of your ring; never attacks where its allies stand.

### Gallic Army (3), yellow, Assyrian

- **Goal** (shown): Break the siege from outside.
- **Does** (shown): A small town in one corner with one villager and much of everything.
- **Does** (assumed): General opponent that grows fast from its stock.
- **Does** (described, Wiki excerpt): Comes from the west with Cavalry and swordsmen.
- **You** (shown): Close the ring before they are many.
- **Settings** (assumed): first attack minute 10; size 5 to 15; target your ring from outside; never waits for its allies.

### Vercingetorix (4), brown (here purple), Greek

- **Goal** (shown): Stay alive in the middle of Alesia.
- **Does** (shown): Stands behind his own small wall with four riders and two Catapults, without any resources.
- **Does** (described, Full guide): His own wall holds him like a cage, so shooters reach him and he cannot flee.
- **Settings** (assumed): first attack none; size none; target who enters his wall; never leaves it.

### Gallic Army (5), orange, Assyrian

- **Goal** (shown): Break the siege from the other side.
- **Does** (shown): The same as (3), in the opposite corner and richer.
- **Does** (described, Wiki excerpt and Campaign guide): Comes from the east with Bowmen, Ballistas, Horse Archers and Stone Throwers. In the first minutes four Legions and Caesar can destroy its town.
- **Settings** (assumed): first attack minute 13; size 5 to 15; target your ring from outside; never waits for its allies.

**Watch in the original:** how often the outer armies come, and whether both come at once. The hint warns of a siege from several sides.

## 5. Open doubts and known faults

- Your ring of 471 wall pieces has gaps. The objectives tell you to finish it. The gaps must be the original's.
- What the Flares do in the original is not known. We guess that they only mark places. Does a player see them?
- The red Gallic Army builds a lost Barracks or Stable again, and a Market, so that it can farm.
- The red Gallic Army can build a farm once as many villagers live as are wanted on the level, where that is under 8. Before, a farm took 8 villagers, so on some levels there was none.
