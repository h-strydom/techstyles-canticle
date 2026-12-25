# Jinshin War

[Yamato, Empire of the Rising Sun](../README.md), mission 7.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: f8411d6aef48c5ec -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|
| **You**, Prince Ōama (1) | Yamato | Iron Age | 50 | 200, 200, 0, 100 |
| Emperor Kobun (2) | Choson | Iron Age | 50 | 200, 200, 0, 100 |
| Asuka (3) | Choson | Iron Age | 50 | 200, 200, 0, 100 |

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
| **You**, Prince Ōama (1) | Iron Age | Wonder |
| Emperor Kobun (2) | Iron Age | Wonder |
| Asuka (3) | Iron Age | Stable, Siege Workshop, Wonder |

The file also names, without effect: Asuka (3): Academy, already out by what is switched off before it.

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

None known.

## 4. Intended behaviour

Status: proposed

### Emperor Kobun (2)

- **Goal** (shown): Destroy the Government Center of Asuka. That is his victory.
- **Does** (shown): Two groups of riders with a Stone Thrower each stand beside Asuka at the start. A second town far from his capital gathers resources.
- **Does** (shown): Attacks Asuka from the start.
- **Does** (assumed): General opponent with Horse Archers. It sends most attacks at Asuka and a few at you.
- **You** (shown): Raid his second town, and help Asuka.
- **Settings** (assumed): first attack minute 2 with the two groups; size 4 to 12; target Asuka's Government Center; never attacks you with more than a third.

### Asuka (3)

- **Goal** (shown): Hold out until it can fight for itself. It is your ally.
- **Does** (shown): A walled town with eight Broad Swordsmen and three villagers, under attack.
- **Does** (shown): When its villagers and buildings live, it trains troops of its own later.
- **Does** (assumed): General opponent of the Emperor that defends for the first 15 minutes.
- **Settings** (assumed): first attack minute 20; size 4 to 8; target the Emperor's second town; never attacks you.

**Watch in the original:** how long Asuka lives without your help, and how strong it becomes with it.

## 5. Open doubts and known faults

- The Emperor loses his victory when he cannot reach the centre of Asuka behind its wall. Is there an opening ([try 5](../../tries.md))?
