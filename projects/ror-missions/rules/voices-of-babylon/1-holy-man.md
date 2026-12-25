# Holy Man

[Voices of Babylon](../README.md), mission 1.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 4d2e9c14e9c4eb78 -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|
| **You**, Babylonians (1) | Babylonian | Stone Age | 50 | 50, 320, 0, 0 |
| Sumerians (2) | Sumerian | Stone Age | 50 | 500, 2000, 200, 200 |
| Akkadians (3) | Babylonian | Stone Age | 50 | 200, 200, 200, 200 |

- You: neutral towards Sumerians (2), Akkadians (3)
- Sumerians (2): neutral towards Akkadians (3)

On the map for **You**, Babylonians (1):

- (4, 88): Priest

On the map for Sumerians (2):

- (17, 19): 4 Axeman, 3 House, 3 Villager, Barracks, Town Center

On the map for Akkadians (3):

- (83, 81): 3 House, 3 Villager, Town Center

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Babylonians (1) | Stone Age to Bronze Age | nothing |
| Sumerians (2) | Stone Age to Bronze Age | nothing |
| Akkadians (3) | Stone Age to Bronze Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- Akkadians (3) is defeated
- Sumerians (2) is defeated

The file also counts conquest, but it gives you no enemy. Who would have to fall is not known, so this way to win is not built before somebody has seen it in the original.

**You lose** when you are defeated.


Read from the original with the SHA-256 `ff70b3bc6a4a1ca5af816c7ca0e1caa867f5b2683c4c01a6fd2b0d14e8538acc`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- Everybody is neutral. Both towns go to war with you when you attack them or convert somebody, because neutral units do not fight in Return of Rome.

## 4. Intended behaviour

Status: proposed

### Sumerians (2)

- **Goal** (shown): Stay free of Babylon.
- **Does** (shown): The stronger town, with four Axemen, a Barracks and much wood.
- **Does** (assumed): General opponent that starts nothing. After your first attack it fights back.
- **You** (shown): Leave it for later.
- **Settings** (assumed): first attack 5 minutes after you attack it; size 3 to 8; target your Priest and your new town; never before you attack.

### Akkadians (3)

- **Goal** (shown): Stay free of Babylon.
- **Does** (shown): The weaker town in the east, with three villagers and no soldier and no Barracks.
- **Does** (assumed): Grows slowly. Its villagers defend themselves.
- **You** (shown): Convert its villagers first. They are your way to a base.
- **Settings** (assumed): first attack 8 minutes after you attack it; size 2 to 5; target your Priest and your new town; never before you attack.

**Watch in the original:** whether anybody attacks the lonely Priest before he does anything, and what a town does when a villager is converted.

## 5. Open doubts and known faults

- You start with a single Priest. When he dies before the first villager, nothing is left and you are defeated.
