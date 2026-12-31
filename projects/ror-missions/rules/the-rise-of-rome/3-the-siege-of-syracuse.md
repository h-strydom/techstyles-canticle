# The Siege of Syracuse

[The Rise of Rome](../README.md), mission 3.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 48564de6fd322300 -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Romans (1) | blue | Roman | Iron Age | 50 (ours 200) | 200, 400, 200, 500 |
| Syracuse (2) | red | Carthaginian | after the Iron Age | 50 (ours 200) | 1000, 3000, 1000, 150 |
| Syracuse (3) | yellow | Macedonian | after the Iron Age | 50 (ours 200) | 0, 0, 0, 0 |
| Olympieum (4) | brown (here purple) | Greek | Tool Age | 50 (ours 200) | 0, 0, 0, 0 |

- You: enemy of Syracuse (2), Syracuse (3), Olympieum (4)
- Syracuse (2): ally of Syracuse (3), Olympieum (4)
- Syracuse (3): ally of Olympieum (4)

On the map for **You**, Romans (1):

- (107, 139): 6 House, 6 Legion, 3 Villager, 2 Catapult, 2 Dock, 2 Heavy Transport, Temple, Town Center
- (68, 125): 7 Catapult Trireme, 5 Trireme, 2 Fishing Boat
- (119, 128): Storage Pit

On the map for Syracuse (2):

- (77, 89): 4 House, Stable
- (78, 45): 4 House, Stable
- (81, 28): 4 House
- (50, 65): 4 Fishing Boat
- (46, 13): 4 Heavy Cavalry
- (73, 19): 4 Heavy Cavalry
- (56, 25): 2 Heavy Cavalry, Stable
- (30, 76): 2 Fire Galley, Trireme
- (8, 135): 2 Trade Boat
- (13, 11): 2 Armored Elephant
- spread out, (5, 1) to (136, 79): 2 Fire Galley, 2 Sentry Tower, Archery Range, Dock, Trireme

On the map for Syracuse (3):

- (67, 53): 22 Composite Bowman, 21 House, 20 Ballista Tower, 16 Legion, 6 Elephant Archer, 4 Ballista, 4 Helepolis, 4 Phalanx, 3 Government Center, 3 Trireme, 2 Armored Elephant, 2 Farm, 2 Fire Galley, 2 Market, 2 Storage Pit, 2 Temple, Archimedes, Catapult, Dock, Granary, Siege Workshop
- (98, 24): 5 Elephant Archer, 3 Ballista Tower, 2 Catapult, 2 Helepolis
- (11, 126): 3 Trade Boat
- (50, 63): 2 Fishing Boat
- (15, 16): Ballista Tower
- (33, 39): Ballista Tower
- (27, 102): Mirror Tower
- (92, 70): Mirror Tower
- (92, 88): Mirror Tower
- (53, 103): Mirror Tower
- spread out, (68, 12) to (75, 64): Ballista Tower, Mirror Tower
- 416 pieces of Fortified Wall, (41, 8) to (101, 97)

On the map for Olympieum (4):

- (4, 129): 3 Axeman, 3 House, 2 Dock, Watch Tower

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Romans (1) | Iron Age | nothing |
| Syracuse (2) | Iron Age, with all its technologies | nothing |
| Syracuse (3) | Iron Age, with all its technologies | nothing |
| Olympieum (4) | Tool Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- own 10 Legion inside (74, 31) to (93, 48)

**You also win** when this is true: all enemies are defeated: Syracuse (2), Syracuse (3), Olympieum (4).

**You lose** when you are defeated, or when one of these reaches its goal:

- Syracuse (2): Archimedes of Syracuse (3) at (83, 39) is destroyed
- Syracuse (3): Archimedes of Syracuse (3) at (83, 39) is destroyed


Read from the original with the SHA-256 `e1b2415a74584d71fd4143536aa39c7e947c4c6f6d479758e65adf85e0f08cca`.

<!-- End of the facts. The rest is written by hand. -->

### Won and lost otherwise than the file says

- **To defeat all enemies does not win** (our choice, 4394). To defeat everybody takes the death of Archimedes, and that loses. Only the ten Legions win.

### Differences from the original

- The Flares stand where the original has them. Return of Rome has a flare of its own.

## 4. Intended behaviour

Status: proposed

### Syracuse (2), red, Carthaginian

- **Goal** (shown): Keep Archimedes alive and in the city. It wins when he dies, because you need him.
- **Does** (shown): 12 riders and elephants, some ships, and resources for more. It has no villager.
- **Does** (assumed): Trains with what it has, and meets a landing with its riders.
- **Does** (described, Full guide): Attacks your camp by sea, again and again.
- **Settings** (assumed): first attack minute 10 by sea; size 2 to 4 ships, and 4 to 10 riders when you land; target your Docks, later your landing place; never lands soldiers.

### Syracuse (3), yellow, Macedonian

- **Goal** (shown): Hold the city with the inventions of Archimedes.
- **Does** (shown): 416 pieces of wall, 26 Ballista Towers, five Mirror Towers, and about 55 soldiers. It cannot train more.
- **Does** (assumed): Guard.
- **Does** (described, Wiki excerpt): A Catapult of the city on the cliff at the forum can kill Archimedes by accident. Then you have lost.
- **You** (shown): Send many at a Mirror Tower at once. Be careful with Catapults, because their stones can kill Archimedes.
- **Settings** (assumed): first attack none; size one post; target who comes near; never moves Archimedes.

### Olympieum (4), brown (here purple), Greek

- **Goal** (assumed): None. A weak village on the way.
- **Does** (shown): Three Axemen and one Watch Tower.
- **Settings** (assumed): first attack none; size 1 to 3; target who comes near; never leaves its village.

**Watch in the original:** whether Archimedes moves, and in which minute the first ships of the city attack you.

## 5. Open doubts and known faults

- The objectives name Archimedes as a Priest. He must not be converted or healed away by accident.
- You need ten Legions in the forum. After an upgrade, units keep their old number in Return of Rome ([F-0010](../../../../research/findings/F-0010-upgraded-units-keep-their-id.md)), so the count must see all kinds of Legion.
- What the Flares do in the original is not known. We guess that they only mark places. Does a player see them?
- The build has the riders of Syracuse (2) help each other within 45 tiles, on every level: when somebody of yours comes within 10 tiles of where riders or their Stables stand, those who do nothing come, and they stay where they helped ([neighbours.py](../../src/ror_missions/neighbours.py)). So after some visits a place may be left empty. A fight elsewhere calls nobody. No script sees that you have landed. Not seen in the game.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it.
- **Resources from buildings** (our choice, [the rule](../README.md#resources-from-buildings)): the Syracuse get 68 wood a minute on Moderate from their 19 standing buildings, 30 wood on Standard and 120 wood on Hard. Each building that falls takes its share with it.
