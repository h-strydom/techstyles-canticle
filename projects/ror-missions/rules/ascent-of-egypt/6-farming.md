# Farming

[Ascent of Egypt](../README.md), mission 6.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 86607bedf9d4dce1 -->

## 1. Factions

Map: 72 x 72 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Upper Egypt (1) | blue | Egyptian | Tool Age | 50 (ours 200) | 100, 100, 100, 100 |
| Lower Egypt (2) | red | Egyptian | Tool Age | 50 (ours 200) | 200, 200, 0, 200 (ours 200, 400, 0, 200) |

- **Not the same both ways:** You see Lower Egypt (2) as neutral, and Lower Egypt (2) sees you as enemy

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| **You**, Upper Egypt (1) | Lower Egypt (2) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |

On the map for **You**, Upper Egypt (1):

- (31, 58): 3 Clubman, 3 House, 3 Villager, Barracks, Granary, Town Center

On the map for Lower Egypt (2):

- (45, 13): 4 Axeman, 3 House, 3 Villager, Barracks, Dock, Town Center

Gaia, and owned by whoever captures it:

- (9, 13): Ruins

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Upper Egypt (1) | Tool Age | nothing |
| Lower Egypt (2) | Tool Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- hold the Ruins at (9, 13)
- 800 food at one moment

To defeat every enemy does not win by itself.

**You lose** when you are defeated, or when one of these reaches its goal:

- Lower Egypt (2): 2000 food at one moment


Read from the original with the SHA-256 `5c872a005a0a548d69b3c3f7e82c7c3b43848a0803d9e58c28fc535befbbe452`.

<!-- End of the facts. The rest is written by hand. -->

### Won and lost otherwise than the file says

- **Lower Egypt cannot win by its food** ([changes.json](../../src/ror_missions/changes.json)). The owner, 2026-12-29: "just remove that defeat condition". A hint of ours says so, because the story names the race. Before, it won with 2000 food, and three ways to hold its food to the approved minutes failed in the game.

### Differences from the original

- Hint 5 says to destroy Upper Egypt, which is you. It says Lower Egypt here: a plain slip of the original.
- **A stronger start.** The owner, 2026-12-28, of the enemies who start about as poor as those of Colonization of Ionia: "Yes, all but Greece 1". Lower Egypt gets 5 villagers, a Storage Pit, a Granary and 3 Farms more, and 200 wood by a trigger. All of it stands on free ground, and nothing of the original moves.
- You see Lower Egypt as neutral, and they see you as an enemy. Both are enemies here, because it is not certain that your units would fight back in Return of Rome. The owner saw that neutral units did not, and in [a rehearsal](../../tries.md#what-the-rehearsal-showed) they did.
- **You** may build walls and towers as far as the original allows them, which in the Tool Age is Small Wall and Watch Tower. You have 100 stone and the map has none, so it is enough for 20 pieces of Small Wall and for no Watch Tower (150). The owner, 2026-12-28: "Allow them, as in the original". This is newer than his words of the day before, "No walls/tower upgrades in farming missions".
- **You** do not see Gold Mining and Stone Mining at the Storage Pit, as in the older version: this map has no gold and no stone.

## 4. Intended behaviour

Status: approved

### Lower Egypt (2), red, Egyptian

- **Goal** (shown): In the original it wins with 2000 food. Here it does not, and only your defeat ends the mission for it.
- **Does** (shown): Starts across the river as strong as you, with 3 villagers and 4 Axemen, and has more food, wood and stone.
- **Does** (assumed): Its farmers farm all mission long, and it uses its food as its attacks and villagers need it. The rest lies unused.
- **Does** (shown): Tries to weaken you, but you need not destroy it.
- **Does** (described, Hints guide and FAQ): Attacks again and again, with groups of several Axemen.
- **Does** (assumed): Its army does not get better with time, as that of [other enemies](../README.md#general-opponent) does. Its attacks keep to the settings below, and do not come more often than they say. The owner, 2026-12-27: "2nd greek missions as well, they should scale up, the waves feel great but they need to technologically advance. Also do a scan for other missions".
- **You** (shown): Build a Market and Farms.
- **Settings** (assumed): first attack minute 10; size 3 to 8; target your villagers; never takes a farmer off his Farm, with 16 villagers on Moderate, 60 of each 100 on food and a Farm for each of those.

**Watch in the original:** whether it takes the Ruins, and how often it attacks.

## 5. Open doubts and known faults

- There is no gold and no stone on this map, so units that cost gold cannot be trained by either side for long.
- In the owner's playtests of the old version it once stopped farming, and later attacked too little.
