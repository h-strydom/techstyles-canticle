# Skirmish

[Ascent of Egypt](../README.md), mission 5.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: a3b3ca24394d8808 -->

## 1. Factions

Map: 72 x 72 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Your Tribe (1) | blue | Egyptian | Stone Age | 50 (ours 200) | 0, 0, 0, 0 |
| Egyptian Raiders (2) | red | Egyptian | Stone Age | 50 (ours 200) | 200, 200, 200, 200 |

- You: neutral towards Egyptian Raiders (2)

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| **You**, Your Tribe (1) | Egyptian Raiders (2) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |
| Egyptian Raiders (2) | **You**, Your Tribe (1) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |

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

- You and the Raiders are neutral in the file. Both are enemies from the start here, because it is not certain how neutral units behave in Return of Rome. The owner saw that they did not fight here, and in [a rehearsal](../../tries.md#what-the-rehearsal-showed) on a map of ours they did. The Raiders had the order to stand their ground, as in the original. The owner played it and took it back: "the enemy has no AI, but their units shouldn't be on standground" (2026-12-27).

## 4. Intended behaviour

Status: approved

### Egyptian Raiders (2), red, Egyptian

- **Goal** (shown): Raid the villages behind you.
- **Does** (shown): Six soldiers in three groups, one behind the other, and no base. The nearest is a single Axeman.
- **Does** (seen): Each group waits where it is, and goes for you as soon as it sees you, as soldiers do in Return of Rome. No script leads them. The owner, 2026-12-27: "the enemy has no AI, but their units shouldn't be on standground".
- **You** (shown): Keep your seven soldiers together, shoot from high ground, and aim at one man at a time.
- **Settings** (assumed): first attack none; size 1 to 3; target whoever it sees; never looks for you on its own.

## 5. Open doubts and known faults

- In AoE1 DE the owner saw the Raiders stand still. Here they do not, by the owner's word.
