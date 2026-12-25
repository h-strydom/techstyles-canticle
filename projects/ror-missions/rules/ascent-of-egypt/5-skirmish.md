# Skirmish

[Ascent of Egypt](../README.md), mission 5.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: aef017b9853db090 -->

## 1. Factions

Map: 72 x 72 tiles. Places are (x, y).

| Player | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|
| **You**, Your Tribe (1) | Egyptian | Stone Age | 50 | 0, 0, 0, 0 |
| Egyptian Raiders (2) | Egyptian | Stone Age | 50 | 200, 200, 200, 200 |

- You: neutral towards Egyptian Raiders (2)

On the map for **You**, Your Tribe (1):

- (20, 22): 4 Axeman, 3 Bowman

On the map for Egyptian Raiders (2):

- (64, 54): 2 Axeman, Bowman
- (54, 52): 2 Bowman
- (45, 46): Axeman

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Your Tribe (1) | Stone Age | Market, Archery Range, Stable, Temple, Government Center |
| Egyptian Raiders (2) | Stone Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- Egyptian Raiders (2) is defeated

The file also counts conquest, but it gives you no enemy. Who would have to fall is not known, so this way to win is not built before somebody has seen it in the original.

**You lose** when you are defeated.


Read from the original with the SHA-256 `de6fdcc09f0e0e1b4491b8354d53772f0af469bb990be9c5ba64e3d081abd4d2`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- You and the Raiders are neutral in the file. Both are enemies from the start here, because neutral units do not fight in Return of Rome.

## 4. Intended behaviour

Status: proposed

### Egyptian Raiders (2)

- **Goal** (shown): Raid the villages behind you.
- **Does** (shown): Six soldiers in three groups, one behind the other, and no base. The nearest is a single Axeman.
- **Does** (assumed): Guard. Each group fights when you come near, so that you can take them one by one.
- **You** (shown): Keep your seven soldiers together, shoot from high ground, and aim at one man at a time.
- **Settings** (assumed): first attack none; size 1 to 3; target your soldiers in sight; never all three groups at once.

**Watch in the original:** whether the groups wait or walk towards you, and whether they help each other.

## 5. Open doubts and known faults

- The file calls the player neutral on both sides, while the objectives ask you to destroy them. In the original, soldiers without orders must have attacked. Watch who starts.
