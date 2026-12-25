# Trade

[Ascent of Egypt](../README.md), mission 7.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 16e82afc8c870ff5 -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Kingdom of Egypt (1) | blue | Egyptian | Tool Age | 50 | 200, 200, 0, 200 |
| Minoans (2) | red | Minoan | Bronze Age | 50 | 100, 50, 0, 200 |
| Canaanites (3) | yellow | Phoenician | Stone Age | 50 | 100, 50, 0, 200 |
| Libyans (4) | brown (here purple) | Hittite | Tool Age | 50 | 0, 0, 0, 0 |

- You: ally of Minoans (2); neutral towards Canaanites (3), Libyans (4)
- Minoans (2): neutral towards Canaanites (3), Libyans (4)
- Canaanites (3): neutral towards Libyans (4)

On the map for **You**, Kingdom of Egypt (1):

- (78, 18): 3 House, 3 Villager, Granary, Storage Pit, Town Center
- (67, 4): 2 Axeman, Watch Tower
- (64, 24): Dock

On the map for Minoans (2):

- (25, 87): 5 House, 3 Villager, 2 Bowman, 2 Dock, Market, Town Center
- (7, 84): Storage Pit

On the map for Canaanites (3):

- (6, 8): 6 House, 3 Bowman, 3 Villager, Barracks, Dock, Town Center, Watch Tower

On the map for Libyans (4):

- (5, 40): 2 Bowman, 2 Stone Thrower, Dock
- (45, 89): 2 Scout Ship
- (19, 37): Scout Ship
- (19, 57): Scout Ship
- (90, 84): Scout Ship

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Kingdom of Egypt (1) | Tool Age to Bronze Age | Temple, Siege Workshop, Academy |
| Minoans (2) | Bronze Age | nothing |
| Canaanites (3) | Stone Age to Bronze Age | nothing |
| Libyans (4) | Tool Age to Iron Age | nothing |

The limits are these buildings and ages. By [the tree of the original](../README.md#technology), this goes with them:

- **You**, Kingdom of Egypt (1): Also gone. People, ships, walls and towers: Priest, Stone Thrower, Hoplite; technologies: Mysticism, Astrology, Polytheism.

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- 500 stone at one moment
- 500 gold at one moment

The file also counts conquest, but it gives you no enemy. Who would have to fall is not known, so this way to win is not built before somebody has seen it in the original.

**You lose** when you are defeated.


Read from the original with the SHA-256 `e2f65e0fc051a416e62f1b2b4bfcaf44939dff30e4cefd12aa3623073cf099e9`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- The Canaanites and the Libyans are neutral to everybody. As long as they are neutral, their ships and soldiers would not fight in Return of Rome. The Libyans are enemies from the start here, because warships that wait for trade ships are their only sign in the mission. The Canaanites stay neutral until one of you attacks.

## 4. Intended behaviour

Status: proposed

### Minoans (2), red, Minoan

- **Goal** (shown): Trade. They are your ally, and the trade with their two Docks is the best on the map.
- **Does** (assumed): General opponent that stays at home: it fishes, trades and defends itself.
- **Does** (shown): Could become jealous. The objectives warn that partners may stop the trade and attack.
- **You** (shown): Leave the Docks of a partner standing, even when you fight him.
- **Settings** (assumed): first attack none; size 2 to 5; target your trade ships; never as long as you are allies.

### Canaanites (3), yellow, Phoenician

- **Goal** (shown): Grow from the Stone Age. They are a trade partner who may turn.
- **Does** (assumed): General opponent, the one who can walk to you.
- **You** (shown): Trade with them by sea.
- **Settings** (assumed): first attack minute 20; size 3 to 8; target your Dock and your outer buildings; never before the first quarter of an hour.

### Libyans (4), brown (here purple), Hittite

- **Goal** (shown): Catch trade ships. Five Scout Ships lie at five places of the sea.
- **Does** (shown): Has only a Dock, two Stone Throwers and two Bowmen, with no resources and no villager. What it loses is gone.
- **You** (shown): Build warships and clear the sea.
- **Settings** (assumed): first attack when a ship of yours comes near; size 1 to 5; target trade ships and fishing boats; never on land.

**Watch in the original:** whether the Canaanites or the Minoans ever turn against you, when, and what sets it off. Whether the Libyan ships hunt or wait.

## 5. Open doubts and known faults

- In the file nobody is an enemy of anybody, and no alliance changes later. The original can only get its fights from how neutral players behave there. This mission needs watching most of all in this campaign.
- There are two gold mines on the whole map, so gold comes from trade.
- In the old version Return of Rome's computer players traded only with allies.
