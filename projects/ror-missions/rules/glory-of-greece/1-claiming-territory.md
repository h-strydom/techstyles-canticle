# Claiming Territory

[Glory of Greece](../README.md), mission 1.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: bfda04de122a3f27 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Mycenaeans (1) | blue | Greek | Stone Age | 50 (ours 200) | 400, 400, 0, 200 |
| Pelasgians (2) | red | Greek | Tool Age | 50 (ours 200) | 150, 200, 0, 200 |
| Danaans (3) | yellow | Greek | Stone Age | 50 (ours 200) | 100, 50, 0, 50 |
| Achaeans (4) | brown (here purple) | Greek | Stone Age | 50 (ours 200) | 100, 50, 0, 50 |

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

### Won and lost otherwise than the file says

- **To defeat all enemies does not win.** Only the Farms do: five of yours, and none of the Pelasgians left. The owner, 2026-12-27: "a mission that you are required to build something, or build something specifically somewhere shouldn't be winnable by conquest". The file counts it.

### Differences from the original

- **On Hard the Danaans and the Achaeans go for food farther away** (#4353). They may not farm. After two minutes without new food, three villagers go to food that their people have seen, and while they have seen none, one walks around the town to look, two when four or more stand idle. A place is given up after 40 seconds at the most, or once they stand. Beside food more than 10 tiles from anywhere to bring it, a Granary or Storage Pit is built. Easy and Moderate never do (the owner: "Yes, on Hard only"). Seen in the game on 2026-12-31 on Hard, to 6:26: a scout left at 2:05, bushes were found at 4:23, and by 5:28 seven gathered and a Granary stood.
- **On Hard the Danaans reach the Tool Age** (#4353, the owner, 2026-12-31: "Yes, on Hard only"). They pay for it once their villagers and soldiers are there, then learn the Battle Axe, build an Archery Range and train up to 7 Bowmen. A Bowman is trained only while all Clubmen stand, so no attack loses one. Easy and Moderate are as they were.

## 4. Intended behaviour

Status: proposed

### Pelasgians (2), red, Greek

- **Goal** (shown): Hold their farmland. They are the strongest people here.
- **Does** (shown): Stands ready for an attack, with towers, five Clubmen and five Farms, one age ahead of you.
- **Does** (assumed): General opponent. It builds lost Farms again.
- **Does** (seen): Goes for you, as every opponent does. When it runs into the Achaeans, the two fight. The owner, 2026-12-26: "All enemies focus you, but if they do run into each other they should fight."
- **Does** (described, Forum): First fights the Achaeans, and turns to you when they are beaten. The build does not follow that. At the release in 2018 it sent 3 to 5 soldiers about every minute.
- **Does** (described, Full guide): Builds its Farms again, but not its military buildings. When those are gone, no new soldiers come.
- **You** (shown): Attack only when you are ready, and burn every Farm.
- **Settings** (assumed): first attack minute 14; size 4 to 10; target your Farms and villagers; never leaves its Farms without soldiers.

### Danaans (3), yellow, Greek

- **Goal** (shown): Keep their place and its resources.
- **Does** (assumed): General opponent of the Stone Age, small and slow. The wall at (58, 89) to (65, 98) is its border.
- **Does** (described, Full guide and Campaign guide): Offers almost no resistance to an early attack.
- **You** (shown): You may have to remove them first to get room for a town.
- **Does** (assumed): On Hard, reaches the Tool Age, and its attacks get those who shoot.
- **Settings** (assumed): first attack minute 16; size 2 to 6; target your nearest building; never far beyond its wall before that.

### Achaeans (4), brown (here purple), Greek

- **Goal** (shown): Keep their place and its resources.
- **Does** (assumed): General opponent of the Stone Age. Everybody is its enemy, also the other two.
- **Does** (described, Forum): Usually falls to the Pelasgians. When it lives, it reaches the Bronze Age and becomes dangerous.
- **You** (shown): The same as the Danaans: a rival for a good place, not a goal.
- **Settings** (assumed): first attack minute 16; size 2 to 6; target your nearest building and villager; never by ship.

## 5. Open doubts and known faults

- When the Pelasgians build a Farm again after you burned all, the goal is open again until it is gone.
- The Achaeans stop at the Tool Age, as the file says, though a player tells of their Bronze Age.
