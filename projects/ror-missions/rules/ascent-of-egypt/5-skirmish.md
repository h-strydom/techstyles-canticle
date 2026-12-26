# Skirmish

[Ascent of Egypt](../README.md), mission 5.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 3175a656f3ff1698 -->

## 1. Factions

Map: 72 x 72 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Your Tribe (1) | blue | Egyptian | Stone Age | 50 | 0, 0, 0, 0 |
| Egyptian Raiders (2) | red | Egyptian | Stone Age | 50 | 200, 200, 200, 200 |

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
| **You**, Your Tribe (1) | Stone Age | nothing |
| Egyptian Raiders (2) | Stone Age to Iron Age | nothing |

The file also names, without effect: **You**, Your Tribe (1): Market, Archery Range, Stable, Temple, Government Center, already out by the age.

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- Egyptian Raiders (2) is defeated

**You lose** when you are defeated.


Read from the original with the SHA-256 `de6fdcc09f0e0e1b4491b8354d53772f0af469bb990be9c5ba64e3d081abd4d2`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- You and the Raiders are neutral in the file. Both are enemies from the start here, because it is not certain how neutral units behave in Return of Rome. The owner saw that they did not fight here, and in [a rehearsal](../../tries.md#what-the-rehearsal-showed) on a map of ours they did. The Raiders get the order to stand their ground, because enemies in Return of Rome would run at you. Whether they obey is a [test of the suite](../../tries.md#what-the-tests-answer), `stands still`.

## 4. Intended behaviour

Status: proposed

### Egyptian Raiders (2), red, Egyptian

- **Goal** (shown): Raid the villages behind you.
- **Does** (shown): Six soldiers in three groups, one behind the other, and no base. The nearest is a single Axeman.
- **Does** (seen): Does not move at all. Each group stands where it is, and waits.
- **Does** (assumed): Hits back when somebody attacks it.
- **You** (shown): Keep your seven soldiers together, shoot from high ground, and aim at one man at a time.
- **Settings** (assumed): first attack none; size 1 to 3; target who hits it; never takes a step towards you.

**Watch in the original:** whether a man who is hit fights back, and whether his neighbours help him.

## 5. Open doubts and known faults

- That the Raiders stand still rests on the owner's play of AoE1 DE. It fits the file, where both sides are neutral. Before, we guessed that they attack who comes near.
