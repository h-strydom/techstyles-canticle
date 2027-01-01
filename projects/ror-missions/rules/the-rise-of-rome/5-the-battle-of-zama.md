# The Battle of Zama

[The Rise of Rome](../README.md), mission 5.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: d74493044f4952f7 -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Scipio (1) | blue | Roman | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |
| Carthage (2) | red | Carthaginian | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |
| Carthage (3) | yellow | Carthaginian | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |
| Numidians (4) | brown (here purple) | Assyrian | Tool Age | 50 (ours 200) | 200, 200, 0, 100 |

- You: enemy of Carthage (2), Carthage (3); ally of Numidians (4)
- Carthage (2): ally of Carthage (3)
- **Not the same both ways:** Carthage (2) sees Numidians (4) as neutral, and Numidians (4) sees Carthage (2) as enemy
- **Not the same both ways:** Carthage (3) sees Numidians (4) as neutral, and Numidians (4) sees Carthage (3) as enemy

On the map for **You**, Scipio (1):

- (95, 132): 12 Long Swordsman, 7 House, 5 Cavalry, 3 Trireme, 3 Villager, 2 Ballista, 2 Scout, Catapult, Heavy Transport, Priest, Scipio

On the map for Carthage (2):

- (73, 33): 14 Phalanx, 11 House, 11 Market, 9 Guard Tower, 7 Centurion, 6 Armored Elephant, 5 Temple, 5 Town Center, 4 Ballista Tower, 4 Priest, 2 Dock, Government Center
- (120, 22): 7 Trireme, 2 Catapult Trireme, Ballista Tower, Dock, Guard Tower, Market
- (75, 86): 4 Guard Tower, 2 Armored Elephant, 2 Phalanx
- (107, 14): Temple, Town Center
- 301 pieces of Fortified Wall, (66, 12) to (131, 89)

On the map for Carthage (3):

- (90, 47): 115 House, 7 Archery Range, 5 Barracks, 5 Stable, 3 Siege Workshop, 2 Government Center, Market
- (35, 74): 8 House, 5 Villager, 3 War Elephant, 2 Hoplite, Archery Range, Barracks, Granary, Guard Tower, Town Center
- (36, 26): 4 House, Barracks
- (25, 94): 2 House, Guard Tower, Hoplite
- (83, 5): 4 House
- (55, 24): 3 Villager, Town Center
- (69, 15): Archery Range, Siege Workshop
- (54, 54): House
- (114, 62): Stable
- (32, 59): Stable
- (70, 6): Stable
- 22 pieces of Medium Wall, (29, 94) to (44, 100)

On the map for Numidians (4):

- (13, 26): 4 House, Stable
- (34, 1): 4 House, Stable
- (92, 141): 4 House
- (21, 121): 3 House

Gaia, meant for you and for no computer player:

- (32, 4): 5 Heavy Horse Archer
- (12, 28): 5 Heavy Horse Archer
- (19, 122): 3 Heavy Horse Archer

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Scipio (1) | Iron Age | nothing |
| Carthage (2) | Iron Age | nothing |
| Carthage (3) | Iron Age | nothing |
| Numidians (4) | Tool Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- the Dock of Carthage (2) at (121, 31) is destroyed
- the Dock of Carthage (2) at (108, 35) is destroyed
- the Dock of Carthage (2) at (101, 30) is destroyed
- Scipio at (92, 134) is brought into (120, 53) to (124, 60)

To defeat every enemy does not win by itself.

**You lose** when you are defeated.


Read from the original with the SHA-256 `518076fa42b8b91a8629a826c07209b3f4ae883a148ee46339ccfce1eb9947eb`.

<!-- End of the facts. The rest is written by hand. -->

### Won and lost otherwise than the file says

- You lose at once when Scipio dies. The wiki says so (known from a search excerpt), one guide calls his life necessary, and the owner agrees. The file names no such defeat.

### Differences from the original

- An objective says from the start that Scipio must survive, and a message says why when he dies. The mission ends 8 seconds later, so that the message can be read ([our_words.json](../../src/ror_missions/our_words.json)).

## 4. Intended behaviour

Status: proposed

### Carthage (2), red, Carthaginian

- **Goal** (shown): Hold the harbour with its three Docks, and the forum of the city.
- **Does** (shown): Walls, towers, 23 Phalanxes and Centurions, eight Armored Elephants, and warships. No villager, so it lives from the 200 food it has.
- **Does** (assumed): Guard, with ships that attack in the harbour.
- **Does** (described, Wiki excerpt): Four Priests stand at the forum, and can convert Scipio.
- **You** (shown): Priests turn a battle against elephants and Phalanxes.
- **Settings** (assumed): first attack none; size one post, 1 to 3 ships; target who comes near; never leaves the walls.

### Carthage (3), yellow, Carthaginian

- **Goal** (shown): Train Hannibal's armies in the city, fed by the camps in the west.
- **Does** (shown): Eight villagers in two camps. Many Barracks, Stables and Archery Ranges stand in the city.
- **Does** (assumed): General opponent that always goes for elephants and Hoplites.
- **Does** (described, Wiki excerpt): New Centurions and Armored Elephants come to the city from the north-west.
- **You** (shown): Destroy the camps in the west, and the armies stop.
- **Settings** (assumed): first attack minute 9; size 4 to 14; target your camp; never trains when its camps are gone.

### Numidians (4), brown (here purple), Assyrian

- **Goal** (shown): Give you Heavy Horse Archers when you reach their camps. They are your ally.
- **Does** (shown): Four small camps with two Stables.
- **Does** (described, Wiki excerpt): The riders at its camps become yours when you reach them.
- **Settings** (assumed): first attack none; size none; target none; never fights.

## 5. Open doubts and known faults

- The Heavy Horse Archers at the camps are Gaia in the file, and meant for you. Carthage must not get them.
- **Known fault of the old version:** when Scipio died, the mission went on and could not be won. The owner's repair called it a defeat, and was never published. It was right.
- New Centurions and Armored Elephants come by triggers: one of each every 4 minutes, up to 8 of a kind, at (60, 22). The Centurions stop with the camp at (55, 24), the elephants with that at (35, 74). Times, numbers and places are our guesses.
- Carthage (3) builds a Barracks or Stable again when none is left, as long as it has villagers.
- **When something joins you**, a message in the middle of the screen says so: "Heavy Horse Archers have joined you" (3 groups). With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
- **You see what your ally sees only after you research Writing** at your Government Center ([the rule](../README.md#an-allys-sight)). Writing is off in your options and on again by a trigger.
