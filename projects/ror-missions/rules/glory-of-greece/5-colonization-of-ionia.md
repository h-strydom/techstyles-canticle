# Colonization of Ionia

[Glory of Greece](../README.md), mission 5.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 7f1a6af9fe6e819d -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Athenian Settlers (1) | blue | Greek | Bronze Age | 50 | 200, 200, 0, 100 |
| Luwians (2) | red | Hittite | Bronze Age | 50 | 200, 200, 0, 100 |
| Aegean Pirates (3) | yellow | Greek | Bronze Age | 50 | 200, 200, 0, 100 |
| Athens (4) | brown (here purple) | Greek | Bronze Age | 50 | 200, 200, 0, 100 |

- You: enemy of Luwians (2), Aegean Pirates (3); ally of Athens (4)
- Luwians (2): ally of Aegean Pirates (3); enemy of Athens (4)
- Aegean Pirates (3): enemy of Athens (4)

On the map for **You**, Athenian Settlers (1):

- (36, 32): 5 Short Swordsman, 4 House, 3 Scout Ship, 3 Villager, Barracks, Dock, Granary, Light Transport, Storage Pit, Town Center, Trade Boat

On the map for Luwians (2):

- (106, 99): 32 House, 4 Dock, 4 Stable, 3 Guard Tower, 2 Archery Range, 2 Government Center, 2 Market, Temple
- (128, 138): 6 House, 2 Guard Tower, Archery Range, Barracks, Government Center, Market, Siege Workshop, Stable
- (100, 76): Dock, Guard Tower
- (78, 94): Guard Tower
- (124, 111): Town Center
- (110, 123): Guard Tower

On the map for Aegean Pirates (3):

- (134, 28): 8 House, 3 Short Swordsman, 2 Dock, 2 Scout Ship, Barracks, Light Transport, Town Center
- (88, 27): 4 House, 2 Short Swordsman, Barracks, Dock, Watch Tower
- (35, 120): 4 House, Dock, Short Swordsman, Watch Tower
- (32, 85): 4 House, Barracks, Dock, Short Swordsman

On the map for Athens (4):

- (8, 19): 8 House, 3 Hoplite, 2 Dock, 2 Trade Workshop, Government Center, Granary, Market, Storage Pit, Temple, Town Center
- 44 pieces of Medium Wall, (0, 12) to (17, 28)

Gaia, meant for you and for no computer player:

- (8, 111): House, Priest

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Athenian Settlers (1) | Bronze Age to Iron Age | nothing |
| Luwians (2) | Bronze Age to Iron Age | nothing |
| Aegean Pirates (3) | Bronze Age to Iron Age | nothing |
| Athens (4) | Bronze Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- the Government Center of Luwians (2) at (134, 130) is destroyed
- the Government Center of Luwians (2) at (98, 120) is destroyed
- the Government Center of Luwians (2) at (130, 83) is destroyed

**You also win** when this is true: all enemies are defeated: Luwians (2), Aegean Pirates (3).

**You lose** when you are defeated.


Read from the original with the SHA-256 `6f5f84ecd2459ecc07ebdd50c7447ed54185df8e5da018cfa479624393dfdfd5`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **The House and the Priest of nobody** come to you when something of yours comes within 4 tiles. A trigger does it ([Gaia](../README.md#gaia)).

## 4. Intended behaviour

Status: proposed

### Luwians (2), red, Hittite

- **Goal** (shown): Keep their three Government Centers in Ionia.
- **Does** (shown): Large and spread out, but without a villager and without a soldier on the map. The objectives call them too weak to resist you, and warn that they may raid Greece.
- **Does** (assumed): Trains with its first resources, and defends the three centres.
- **Does** (described, Full guide): Lands soldiers in your camp, as long as you do not rule the sea.
- **Does** (described, Wiki excerpt): Has a huge town and very few soldiers at the start.
- **You** (shown): Be quick, and land with a strong navy.
- **Settings** (assumed): first attack minute 18; size 1 ship; target your coast, by ship; never leaves all three centres empty. They start with 200 food and 200 wood and gather nothing, so they can pay for one Scout Ship and four Clubmen.

### Aegean Pirates (3), yellow, Greek

- **Goal** (shown): Hold the islands and what grows on them.
- **Does** (shown): Four island camps, two Scout Ships and one transport. It has no villager.
- **Does** (assumed): Its ships attack whoever passes.
- **Does** (described, Wiki excerpt): A few Short Swordsmen and a Watch Tower guard most of its camps.
- **Does** (described, Full guide): Builds War Galleys from its Docks, and none when they are gone.
- **You** (shown): Take the islands for their resources.
- **Settings** (assumed): first attack minute 8; size 1 to 4 ships; target your fishing and trade boats; never the walls of Athens.

### Athens (4), brown (here purple), Greek

- **Goal** (shown): Trade with you. It is your ally.
- **Does** (shown): Sits behind its wall with two Docks and three Hoplites.
- **Does** (assumed): Defends itself, and does not go to war with you.
- **Settings** (assumed): first attack none; size none; target none; never leaves its city.

**Watch in the original:** whether the Luwians land soldiers, when, and how many.

## 5. Open doubts and known faults

- Three players without villagers can only spend what they start with. How long does their danger last?
- One guide tells of landings by the Luwians. Our orders to transports landed nobody ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)). See [the list](../README.md#landings).
- **The build lands nobody yet**, so the Luwians are much weaker than the guides say. The part of a script that lands soldiers is written, and comes in when the test `landing, again and again` is [good in the game](../../tries.md#landing).
- A gift of wood by a trigger would give them more ships. No level gives resources today ([difficulty](../README.md#difficulty)).
