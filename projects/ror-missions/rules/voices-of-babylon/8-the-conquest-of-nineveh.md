# The Conquest of Nineveh

[Voices of Babylon](../README.md), mission 8.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: b8661fb9993dfd82 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Babylonians (1) | blue | Babylonian | Iron Age | 50 | 2000, 2500, 2000, 400 |
| Nineveh (2) | red | Assyrian | Iron Age | 50 | 0, 2500, 2500, 2500 |
| Nimrud (3) | yellow | Assyrian | Bronze Age | 50 | 1000, 1000, 1000, 1000 |
| Assyrian Defenders (4) | brown (here purple) | Assyrian | Iron Age | 50 | 0, 0, 0, 0 |

- You: enemy of Nineveh (2), Nimrud (3), Assyrian Defenders (4)
- Nineveh (2): ally of Nimrud (3), Assyrian Defenders (4)
- Nimrud (3): ally of Assyrian Defenders (4)

On the map for **You**, Babylonians (1):

- (16, 110): 9 House, 6 Scout Ship, 6 Villager, 3 Light Transport, 2 Farm, 2 Guard Tower, Archery Range, Barracks, Dock, Government Center, Granary, Market, Siege Workshop, Stable, Storage Pit, Temple, Town Center
- (38, 93): Guard Tower

On the map for Nineveh (2):

- (109, 26): 27 Guard Tower, 23 House, 11 Long Swordsman, 11 Priest, 9 Improved Bowman, 7 Ballista, 7 Composite Bowman, 7 Horse Archer, 6 Catapult, 6 Farm, 5 Phalanx, 5 Trireme, 4 Chariot Archer, 4 Dock, 4 Heavy Cavalry, 3 Catapult Trireme, 2 Granary, 2 Hoplite, 2 Short Swordsman, 2 Siege Workshop, 2 Town Center, 2 War Galley, Archery Range, Barracks, Government Center, Market, Stable, Storage Pit, Temple, Villager
- (82, 73): 14 Guard Tower, 4 Ballista, 3 Heavy Cavalry, 3 Hoplite, 3 Horse Archer, 3 Priest, 2 Dock, 2 House, 2 Trireme, Catapult Trireme, Storage Pit
- (31, 74): Catapult Trireme, Trireme, War Galley
- (98, 91): Trireme
- (51, 52): Catapult Trireme
- (51, 75): Catapult Trireme
- 143 pieces of Fortified Wall, (58, 0) to (119, 73)

On the map for Nimrud (3):

- (14, 44): 17 House, 6 Improved Bowman, 3 Broad Swordsman, 3 Composite Bowman, 3 Farm, 3 Guard Tower, 3 Short Swordsman, 3 Villager, 2 Cavalry, Archery Range, Barracks, Chariot Archer, Government Center, Granary, Market, Siege Workshop, Stable, Stone Thrower, Temple, Town Center
- (23, 10): 3 Composite Bowman, Catapult, Guard Tower, House, Storage Pit
- 40 pieces of Fortified Wall, (0, 0) to (40, 55)

On the map for Assyrian Defenders (4):

- (74, 72): 2 Heavy Catapult
- (90, 70): 2 Heavy Catapult
- (81, 111): Sentry Tower
- (62, 6): Sentry Tower
- (42, 10): Sentry Tower
- (94, 102): Sentry Tower

Gaia, meant for you and for no computer player:

- (108, 115): 6 Heavy Horse Archer, 3 Heavy Catapult, 3 Juggernaught

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Babylonians (1) | Iron Age | nothing |
| Nineveh (2) | Iron Age | nothing |
| Nimrud (3) | Bronze Age to Iron Age | nothing |
| Assyrian Defenders (4) | Iron Age | nothing |

[A Wonder](../README.md#wonders) may be built by: Nineveh (2).

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- 1 Wonder of Nineveh (2) destroyed

To defeat every enemy does not win by itself.

**You lose** when you are defeated.


Read from the original with the SHA-256 `1a0e3357a7172cecaba394245822aea2a4f45d5a024858d7f16dfc8858e5dea4`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: proposed

### Nineveh (2), red, Assyrian

- **Goal** (shown): Build a Wonder and keep it. The only way for you to win is to destroy it.
- **Does** (shown): The strongest city of the campaign: 41 Guard Towers, a wall of 143 pieces, and about 90 soldiers, Priests and siege weapons. It has one villager on the map, and no food.
- **Does** (assumed): Builds the Wonder early and inside the walls. If it falls short of builders, it trains some first.
- **You** (shown): Take resource places early. Use Catapults on the walls, and meet the soldiers that the Medes send.
- **Settings** (assumed): first attack minute 15; size 5 to 12; target your mines and your Dock; never spends what the Wonder needs.

### Nimrud (3), yellow, Assyrian

- **Goal** (shown): Fight beside Nineveh. It is the grown town nearer to you.
- **Does** (assumed): General opponent.
- **Settings** (assumed): first attack minute 10; size 4 to 12; target your town; never builds a Wonder.

### Assyrian Defenders (4), brown (here purple), Assyrian

- **Goal** (shown): Guard the ways to Nineveh with four towers and four Heavy Catapults.
- **Does** (shown): Cannot grow, because it has no resources.
- **Does** (assumed): Guard.
- **Settings** (assumed): first attack none; size 2; target who comes near; never leaves its posts.

**Watch in the original:** when the Wonder is begun and when it stands, where it stands, and what happens when you kill the builder.

## 5. Open doubts and known faults

- **Known fault of the old version:** the first one was won in the first second, because Nineveh owns no Wonder at the start. The next one waited for a Wonder that nobody builds, so that nobody could win. A build must do both: count only a Wonder that stood, and make Nineveh build it.
- When the one villager dies, Nineveh has no food in stock to train another, only its farms. Then there is no Wonder and no victory. How does the original solve that?
- A Wonder costs 1000 wood, stone and gold in the original, and Nineveh has 2500 of each. The price in Return of Rome must be compared.
