# The Invasion of Britain

[Ave Caesar](../README.md), mission 2.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 6b4ed37edc08492d -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Julius Caesar (1) | blue | Roman | after the Iron Age | 50 (ours 200) | 500, 500, 200, 200 |
| Veneti (2) | red | Carthaginian | Iron Age | 50 (ours 200) | 200, 50, 0, 0 |
| Cassivellaunus (3) | yellow | Phoenician | Iron Age | 50 (ours 200) | 500, 200, 200, 150 |
| Brigantes (4) | brown (here purple) | Phoenician | Bronze Age | 50 (ours 200) | 500, 500, 1000, 300 |
| Picts (5) | orange | Greek | Tool Age | 50 (ours 200) | 5000, 5000, 5000, 5000 |

- You: enemy of Veneti (2), Cassivellaunus (3), Brigantes (4), Picts (5)
- Veneti (2): ally of Cassivellaunus (3), Brigantes (4), Picts (5)
- Cassivellaunus (3): ally of Brigantes (4), Picts (5)
- Brigantes (4): ally of Picts (5)

On the map for **You**, Julius Caesar (1):

- (12, 132): 16 Legion, 8 Centurion, 6 Improved Bowman, 6 Trireme, 4 Heavy Transport, 4 Juggernaught, 2 Ballista, 2 Catapult, 2 Priest, Caesar

On the map for Veneti (2):

- (139, 131): 15 Improved Bowman, 9 Cavalry, 5 Sentry Tower, 4 House, 4 Villager, 2 Dock, 2 Fishing Boat, 2 Heavy Transport, Barracks, Fire Galley, Storage Pit, Town Center
- (9, 88): 3 Fire Galley
- (124, 102): Fire Galley
- 1 pieces of Medium Wall, (122, 125) to (122, 125)
- 92 pieces of Small Wall, (107, 117) to (143, 139)

On the map for Cassivellaunus (3):

- (26, 36): 16 Broad Swordsman, 8 House, 6 Farm, 4 Sentry Tower, 3 Villager, 2 Archery Range, 2 Priest, Barracks, Catapult, Government Center, Stable, Storage Pit, Town Center
- (53, 91): 5 Sentry Tower, 4 Chariot Archer, 3 Chariot, 2 Scythe Chariot, Catapult, Guard Tower
- (19, 70): Chariot, Chariot Archer, Sentry Tower
- (50, 60): Catapult, Sentry Tower
- (58, 78): 2 Scythe Chariot
- (10, 2): Temple
- (85, 111): Catapult
- (99, 96): Chariot
- (41, 68): Scythe Chariot
- (8, 65): Sentry Tower
- (37, 50): Sentry Tower
- 182 pieces of Small Wall, (12, 10) to (53, 67)

On the map for Brigantes (4):

- (84, 26): 7 Watch Tower, 6 Chariot Archer, 2 House, Barracks, Priest, Storage Pit, Temple, Villager
- (86, 9): 2 House, 2 Villager, Priest, Town Center
- (60, 24): 2 Chariot Archer
- (67, 8): Watch Tower

On the map for Picts (5):

- (136, 10): 4 Axeman, 4 House, 2 Scout, Barracks, Town Center, Villager
- (115, 61): 3 Axeman, Scout
- (129, 34): 2 Villager, Storage Pit
- (94, 62): Barracks
- (90, 11): Stable

Gaia, and owned by whoever captures it:

- (95, 49): Ruins
- (25, 29): Ruins
- (118, 59): Ruins

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Julius Caesar (1) | Iron Age, with all its technologies | Granary, Storage Pit, Dock, Barracks |
| Veneti (2) | Iron Age | nothing |
| Cassivellaunus (3) | Iron Age | Market |
| Brigantes (4) | Bronze Age to Iron Age | nothing |
| Picts (5) | Tool Age to Iron Age | nothing |

The file also names, without effect: **You**, Julius Caesar (1): Market, Archery Range, Stable, Temple, Government Center, Siege Workshop, already out by what is switched off before it.

The limits are these buildings and ages. By [the tree of the original](../README.md#technology), this goes with them:

- **You**, Julius Caesar (1): All technologies are given from the start, and whether that opens some of this again is not known. Only this is left. Buildings: House; people, ships, walls and towers: Villager.
- Cassivellaunus (3): Also gone. Buildings: Farm, Government Center, Temple; people, ships, walls and towers: Chariot Archer, Chariot, Scythe Chariot; technologies: Wheel, Coinage, Plow, Artisanship, Irrigation, Domestication, Woodworking, Gold Mining, Stone Mining, Craftsmanship.

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- hold the Ruins at (118, 59)
- hold the Ruins at (95, 49)
- hold the Ruins at (25, 29)

To defeat every enemy does not win by itself.

**You lose** when you are defeated, or when one of these reaches its goal:

- Veneti (2): Caesar at (12, 130) is destroyed
- Cassivellaunus (3): Caesar at (12, 130) is destroyed
- Brigantes (4): Caesar at (12, 130) is destroyed
- Picts (5): Caesar at (12, 130) is destroyed


Read from the original with the SHA-256 `e9a8ac2ac994d6df80073750d6caa62716454b8ab9bbbdf11eee94fa4499237e`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- The Flares stand where the original has them. Return of Rome has a flare of its own.
- **Without a Transport** ([the rule](../README.md#losing-something-that-you-need)): the mission is lost when your four are gone, both Priests are dead, you have no ship of war (a ship may be able to take Ruins near the water, our guess), and nobody of yours stands on Britain while a Ruin is not yours. While a Priest or a ship lives, the message says only that no Transport is left.

## 4. Intended behaviour

Status: proposed

### Veneti (2), red, Carthaginian

- **Goal** (shown): Kill Caesar. All four tribes win with that.
- **Does** (shown): A walled town with 24 soldiers, and five Fire Galleys on the water.
- **Does** (assumed): Its ships attack your fleet at the crossing. The town defends itself.
- **Settings** (assumed): first attack minute 3; size 1 to 3 ships; target your transports; never lands soldiers.

### Cassivellaunus (3), yellow, Phoenician

- **Goal** (shown): Hold the Ruins at (25, 29), and throw you back into the sea.
- **Does** (shown): The strongest tribe, with chariots and Catapults at the coast, and 16 Broad Swordsmen in a walled town.
- **Does** (assumed): Meets a landing with chariots, which always go in front. Then a general opponent.
- **Does** (described, Full guide and Wiki excerpt): Has many Chariots and Priests. The Priests can convert Caesar.
- **Settings** (assumed): first attack minute 1, and not before he has seen you; size 4 to 12; target your siege weapons; never gives up the Ruins.

### Brigantes (4), brown (here purple), Phoenician

- **Goal** (shown): Hold the north, near the Ruins at (95, 49).
- **Does** (shown): A small town with eight Chariot Archers and eight Watch Towers.
- **Does** (assumed): General opponent that always goes for Chariot Archers.
- **Does** (described, Full guide): Its town is weak behind its towers.
- **Does** (assumed): Not a weak town in our build: the town lies behind its towers, and it attacks.
- **Settings** (assumed): first attack minute 15; size 3 to 8; target who holds the Ruins; never leaves the towers empty.

### Picts (5), orange, Greek

- **Goal** (shown): Hold the far north, near the Ruins at (118, 59).
- **Does** (shown): Few, two ages behind, and very rich: 5000 of everything.
- **Does** (assumed): Trains without pause, many and weak.
- **Does** (described, Full guide): The weakest of the four when you come early.
- **Does** (assumed): Not a weak town in our build: its soldiers are cheap ones, but it trains many and attacks in large waves.
- **Settings** (assumed): first attack minute 12; size 5 to 15; target who holds the Ruins; never with good weapons.

**Watch in the original:** whether the tribes take the Ruins back.

## 5. Open doubts and known faults

- You cannot build anything that trains, so what you bring is all you have. Protect the siege weapons, and win units with your two Priests.
- Ten kinds of buildings are off for you. A Town Center and an Academy are not. Without villagers of your own that only matters after a conversion.
- Return of Rome gives Ruins to who came by last.
- What the Flares do in the original is not known. We guess that they only mark places. Does a player see them?
- The wiki says that the mission ends as soon as all three Ruins are yours at one time. That is what the file says.
- Is Caesar lost when a Priest converts him? One guide won him back with its own Priest, so it is no defeat.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it.
- The Veneti and the Picts build a Market, so that they can farm. Cassivellaunus, the Brigantes and the Picts build a lost Barracks again. Cassivellaunus may not build a Market.
- Cassivellaunus gets Broad Sword from a trigger at the start, because 16 Broad Swordsmen stand in his town. So a lost one comes back as one, whatever his script manages to research.
- The Veneti, Brigantes and Picts can build a farm once as many villagers live as are wanted on the level, where that is under 8. Before, a farm took 8 villagers, so on some levels there was none.
