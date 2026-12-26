# Claiming Territory

[Glory of Greece](../README.md), mission 1.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 9740a5df02127000 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Mycenaeans (1) | blue | Greek | Stone Age | 50 | 400, 400, 0, 200 |
| Pelasgians (2) | red | Greek | Tool Age | 50 | 150, 200, 0, 200 |
| Danaans (3) | yellow | Greek | Stone Age | 50 | 100, 50, 0, 50 |
| Achaeans (4) | brown (here purple) | Greek | Stone Age | 50 | 100, 50, 0, 50 |

- You: enemy of Pelasgians (2), Danaans (3), Achaeans (4)
- Pelasgians (2): ally of Danaans (3); enemy of Achaeans (4)
- Danaans (3): enemy of Achaeans (4)

On the map for **You**, Mycenaeans (1):

- (12, 74): 6 Clubman, 4 Villager

On the map for Pelasgians (2):

- (39, 17): 5 Clubman, 5 Farm, 5 House, 3 Villager, 2 Watch Tower, Barracks, Granary, Town Center
- (64, 21): Market
- (24, 37): Storage Pit

On the map for Danaans (3):

- (25, 96): 3 Clubman, 3 House, 3 Villager, Town Center
- (65, 93): Watch Tower
- 30 pieces of Small Wall, (58, 89) to (65, 98)

On the map for Achaeans (4):

- (83, 52): 4 House, 3 Villager, 2 Clubman, Barracks, Town Center

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Mycenaeans (1) | Stone Age to Tool Age | nothing |
| Pelasgians (2) | Tool Age | nothing |
| Danaans (3) | Stone Age to Tool Age | nothing |
| Achaeans (4) | Stone Age to Tool Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- Pelasgians (2) has no Farm left
- own 5 Farm

**You also win** when this is true: all enemies are defeated: Pelasgians (2), Danaans (3), Achaeans (4).

**You lose** when you are defeated.


Read from the original with the SHA-256 `0397fb705e9bc08a20e7f69330ecfc96f532b5e0dcfeba01653cd51a297ea2c8`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: proposed

### Pelasgians (2), red, Greek

- **Goal** (shown): Hold their farmland. They are the strongest people here.
- **Does** (shown): Stands ready for an attack, with towers, five Clubmen and five Farms, one age ahead of you.
- **Does** (assumed): General opponent. It builds lost Farms again.
- **Does** (described, Forum): First fights the Achaeans, and turns to you when they are beaten. At the release in 2018 it sent 3 to 5 soldiers about every minute.
- **Does** (described, Full guide): Builds its Farms again, but not its military buildings. When those are gone, no new soldiers come.
- **You** (shown): Attack only when you are ready, and burn every Farm.
- **Settings** (assumed): first attack minute 14; size 4 to 10; target the Farms, villagers and buildings of the Achaeans, until they are defeated or have no villager and no Town Center, then your Farms and villagers; never leaves its Farms without soldiers.

### Danaans (3), yellow, Greek

- **Goal** (shown): Keep their place and its resources.
- **Does** (assumed): General opponent of the Stone Age, small and slow. The wall at (58, 89) to (65, 98) is its border.
- **Does** (described, Full guide and Campaign guide): Offers almost no resistance to an early attack.
- **You** (shown): You may have to remove them first to get room for a town.
- **Settings** (assumed): first attack minute 16; size 2 to 6; target your nearest building; never far beyond its wall before that.

### Achaeans (4), brown (here purple), Greek

- **Goal** (shown): Keep their place and its resources.
- **Does** (assumed): General opponent of the Stone Age. Everybody is its enemy, also the other two.
- **Does** (described, Forum): Usually falls to the Pelasgians. When it lives, it reaches the Bronze Age and becomes dangerous.
- **You** (shown): The same as the Danaans: a rival for a good place, not a goal.
- **Settings** (assumed): first attack minute 16; size 2 to 6; target the nearest enemy, also a computer player; never by ship.

## 5. Open doubts and known faults

- When the Pelasgians build a Farm again after you burned all, the goal is open again until it is gone.
- The build sends the waves of the Pelasgians against the Achaeans first, as the forum tells it. So they reach you later than minute 14, unless you or they have finished the Achaeans. Nobody has seen in the game whether a script of ours can attack another computer player ([try 25](../../tries.md#what-the-tests-answer)).
- The Achaeans stop at the Tool Age, as the file says, though a player tells of their Bronze Age.
- The Achaeans send their waves against whoever is nearest. Until they see somebody, a wave walks to your camp and waits there.
- Only against you does a wave fight what comes within 7 tiles, and break a wall that stops it. Against another computer player it goes for its target and leaves the rest to the game.
