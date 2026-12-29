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

### Differences from the original

- Hint 5 says to destroy Upper Egypt, which is you. It says Lower Egypt here: a plain slip of the original.
- **A stronger start.** The owner, 2026-12-28, of the enemies who start about as poor as those of Colonization of Ionia: "Yes, all but Greece 1". Lower Egypt gets 5 villagers, a Storage Pit, a Granary and 3 Farms more, and 200 wood by a trigger. Their food is what they win by, so none is given. The race stays as long as approved: their food keeps the pace of the next section but one, and the added people go into soldiers and buildings. All of it stands on free ground, and nothing of the original moves.
- You see Lower Egypt as neutral, and they see you as an enemy. Both are enemies here, because it is not certain that your units would fight back in Return of Rome. The owner saw that neutral units did not, and in [a rehearsal](../../tries.md#what-the-rehearsal-showed) they did.
- **You** may build walls and towers as far as the original allows them, which in the Tool Age is Small Wall and Watch Tower. You have 100 stone and the map has none, so it is enough for 20 pieces of Small Wall and for no Watch Tower (150). The owner, 2026-12-28: "Allow them, as in the original". This is newer than his words of the day before, "No walls/tower upgrades in farming missions".
- **You** do not see Gold Mining and Stone Mining at the Storage Pit, as in the older version: this map has no gold and no stone.

## 4. Intended behaviour

Status: approved

### Lower Egypt (2), red, Egyptian

- **Goal** (shown): Gather 2000 food before you hold the Ruins and 800 food. That is its victory.
- **Does** (shown): Starts across the river as strong as you, with 3 villagers and 4 Axemen, and has more food, wood and stone.
- **Does** (seen): Splits what it gathers between the race and its attacks. It always pays for the soldiers of its next attack, and saves what is beyond them. The owner, 2026-12-26: "they should also find a split between saving up resources and attacking the player".
- **Does** (shown): Tries to weaken you, but you need not destroy it.
- **Does** (described, Hints guide and FAQ): Attacks again and again, with groups of several Axemen.
- **Does** (assumed): Its army does not get better with time, as that of [other enemies](../README.md#general-opponent) does: this mission teaches the race for food. The owner, 2026-12-27: "2nd greek missions as well, they should scale up, the waves feel great but they need to technologically advance. Also do a scan for other missions".
- **You** (shown): Build a Market and Farms. Whoever is slow loses to 2000 food.
- **You** (seen): A line on the screen tells how far Lower Egypt is: its food of 2000 in steps of 100, up and down (seen in version 758). The owner, 2026-12-26: "We need a indicator showing how far along they are towards the 2000 food". The number is a variable of our triggers that follows its food ([progress.py](../../src/ror_missions/progress.py)), because a line shows only some stocks of a player, and food is not known to be one of them.
- **Settings** (assumed): first attack minute 10; size 3 to 8; target your villagers; never saves so much for its goal that it cannot pay for its next attack. It has a farm for each of its farmers. It trains up to 12 villagers on Moderate (8 on Standard, 18 on Hard), of whom 5 farm and the rest cut wood (#4333).

**Watch in the original:** when it reaches 2000 food, whether it takes the Ruins, and how often it attacks.

## 5. Open doubts and known faults

- The old version ended without warning when Lower Egypt had its 2000 food. The goal of the opponent must be shown to the player.
- There is no gold and no stone on this map, so units that cost gold cannot be trained by either side for long.
- In the owner's playtests of the old version it once stopped farming, and later attacked too little.
- The wiki calls it an error of the game that the player suddenly loses when the 800 food take too long. That is the victory of Lower Egypt at 2000 food, which nobody announces.
- **The pace.** When nobody disturbs it, it has 2000 food at about minute 60 on Standard, 41 on Moderate and 30 on Hard, on the timer of the game. The pace begins with the mission and runs evenly to the last minute, so that your line says how long is left.
- **Its farmers stay** (#4333). The owner, 2026-12-29: "Keeps on removing all villagers off food." Before, all of them cut wood whenever it was ahead of the pace. Now, at most once a minute, one farmer goes to the wood when it is more than 50 food ahead, and one comes back when it is 50 behind. At least half of its farmers always stay: on Moderate 5 farm at most and 3 at least (Standard 3 and 2, Hard 7 and 4, by our sum). So it has fewer farmers than before, and fewer villagers: with 9 Farms and half of them always worked it would have had its food in about 20 minutes. Below the pace it pays the soldiers of its next wave first. Above it, it trains the villagers and soldiers that it lacks. With an eighth of its goal missing it keeps nothing back until the last minute. Who loses farmers falls behind.
- **Its wood** has little use. When more than 2500 lies, it builds Houses up to 14 and Barracks up to 3. By our sum it then stays under 5000. That a villager brings 18 wood a minute is our assumption.
