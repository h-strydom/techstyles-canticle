# Jinshin War

[Yamato, Empire of the Rising Sun](../README.md), mission 7.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 77882df3aa0c26a7 -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Prince Ōama (1) | blue | Yamato | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |
| Emperor Kobun (2) | red | Choson | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |
| Asuka (3) | yellow | Choson | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |

- You: enemy of Emperor Kobun (2); ally of Asuka (3)
- Emperor Kobun (2): enemy of Asuka (3)

On the map for **You**, Prince Ōama (1):

- (64, 10): 20 House, 8 Cavalry, 5 Villager, 3 Sentry Tower, 3 Trade Workshop, 2 Farm, Archery Range, Barracks, Government Center, Granary, Market, Siege Workshop, Stable, Town Center
- (85, 10): Storage Pit
- 91 pieces of Fortified Wall, (45, 0) to (77, 23)

On the map for Emperor Kobun (2):

- (130, 41): 22 House, 6 Guard Tower, 5 Horse Archer, 3 Trade Workshop, 3 Villager, 2 Barracks, Archery Range, Government Center, Market, Siege Workshop, Stable, Town Center
- (129, 101): 6 House, 5 Horse Archer, 4 Villager, Archery Range, Stable, Town Center
- (76, 117): 4 Horse Archer, Stone Thrower
- (64, 105): 3 Horse Archer, Stone Thrower
- 72 pieces of Fortified Wall, (128, 56) to (143, 86)

On the map for Asuka (3):

- (62, 118): 17 House, 8 Broad Swordsman, 8 Trade Workshop, 5 Guard Tower, 3 Villager, 2 Barracks, Government Center, Market, Temple, Town Center
- 83 pieces of Fortified Wall, (50, 108) to (72, 136)

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Prince Ōama (1) | Iron Age | nothing |
| Emperor Kobun (2) | Iron Age | nothing |
| Asuka (3) | Iron Age | Stable, Siege Workshop, Academy |

The limits are these buildings and ages. By [the tree of the original](../README.md#technology), this goes with them:

- Asuka (3): Also gone. People, ships, walls and towers: Helepolis, Stone Thrower, Ballista, Scout, Cavalry, Heavy Cavalry, Hoplite, Cataphract.

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- the Government Center of Emperor Kobun (2) at (142, 68) is destroyed

**You also win** when this is true: all enemies are defeated: Emperor Kobun (2).

**You lose** when you are defeated, or when one of these reaches its goal:

- Emperor Kobun (2): the Government Center of Asuka (3) at (62, 121) is destroyed


Read from the original with the SHA-256 `04acd6af132a14a3e61d3d75f743066e79542064c1193689b6c671a9bf80a66d`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **Writing** is off in your options and on again by a trigger right after the start ([the rule](../README.md#an-allys-sight)). You see what Asuka sees only after you research it at your Government Center.

## 4. Intended behaviour

Status: proposed

### Emperor Kobun (2), red, Choson

- **Goal** (shown): Destroy the Government Center of Asuka. That is his victory.
- **Does** (shown): Two groups of riders with a Stone Thrower each stand beside Asuka at the start. A second town far from his capital gathers resources.
- **Does** (shown): Attacks Asuka from the start.
- **Does** (described, Wiki excerpt and Full guide): Rides around with Horse Archers. As soon as they have found you, most attacks go to you, with Horse Archers and Catapults.
- **You** (shown): Raid his second town, and help Asuka.
- **Settings** (assumed): first attack minute 2 with the two groups; size 4 to 12; target Asuka, and from the moment he has seen a building of yours, you, and at the latest from minute 12 (18 on Standard, 9 on Hard) you, seen or not, and from then on every third wave goes to Asuka again; never both at once.

### Asuka (3), yellow, Choson

- **Goal** (shown): Hold out until it can fight for itself. It is your ally.
- **Does** (shown): A walled town with eight Broad Swordsmen and three villagers, under attack.
- **Does** (shown): When its villagers and buildings live, it trains troops of its own later.
- **Does** (described, Wiki excerpt and Full guide): Beats off the first attack alone, and needs no help. After that it does not attack by itself. It trains Priests, and its soldiers walk about the map.
- **Settings** (assumed): first attack none; size none; target enemies who come near; never attacks you, and never leaves on its own.

**Watch in the original:** when red Horse Archers first come to your town.

## 5. Open doubts and known faults

- His waves ride to Asuka, more than 100 tiles from your town, and he sends no scout. So he might never see you. The minute in which he knows you all the same is our choice. So is that every third wave after it, or after he has seen you, goes to Asuka, so that to keep its Government Center stays a goal.
- The Emperor builds a lost Barracks, Archery Range, Stable or Siege Workshop again, as a general opponent does.
- The Emperor loses his victory when he cannot reach the centre of Asuka behind its wall. Is there an opening ([try 5](../../tries.md))?
- The hint of the mission says that Asuka can grow strong and help you. The guides saw it only wander about. Before, we had it attack the second town of the Emperor from minute 20 on.
- **At second 0** (computed from the places in the file, not seen in the game): Horse Archers of the Emperor stand within 7 tiles of four Broad Swordsmen of Asuka, the nearest 5.3 tiles away, and nearer to its buildings. So they probably fight at once, and not from minute 2. The mission says that Asuka is under attack. We leave the places as the file has them.
- **Seen in the game on 2026-12-28:** it can be won and lost, without a script error.
