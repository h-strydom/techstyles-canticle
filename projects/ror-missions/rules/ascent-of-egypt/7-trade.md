# Trade

[Ascent of Egypt](../README.md), mission 7.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: c30519c6909a1045 -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Kingdom of Egypt (1) | blue | Egyptian | Tool Age | 50 (ours 200) | 200, 200, 0, 200 |
| Minoans (2) | red | Minoan | Bronze Age | 50 (ours 200) | 100, 50, 0, 200 |
| Canaanites (3) | yellow | Phoenician | Stone Age | 50 (ours 200) | 100, 50, 0, 200 (ours 320, 400, 0, 200) |
| Libyans (4) | brown (here purple) | Hittite | Tool Age | 50 (ours 200) | 0, 0, 0, 0 |

- You: ally of Minoans (2); neutral towards Canaanites (3), Libyans (4)
- Minoans (2): neutral towards Canaanites (3), Libyans (4)
- Canaanites (3): neutral towards Libyans (4)

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| **You**, Kingdom of Egypt (1) | Libyans (4) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |
| Libyans (4) | **You**, Kingdom of Egypt (1) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |
| **You**, Kingdom of Egypt (1) | Canaanites (3) | neutral | ally | You can choose peace with them. Neutral soldiers fight on sight, so you are allies until war. |
| Canaanites (3) | **You**, Kingdom of Egypt (1) | neutral | ally | You can choose peace with them. Neutral soldiers fight on sight, so you are allies until war. |
| Minoans (2) | Canaanites (3) | neutral | ally | Computer players who should live in peace are allies, because neutral soldiers fight on sight. |
| Canaanites (3) | Minoans (2) | neutral | ally | Computer players who should live in peace are allies, because neutral soldiers fight on sight. |
| Minoans (2) | Libyans (4) | neutral | ally | Computer players who should live in peace are allies, because neutral soldiers fight on sight. |
| Libyans (4) | Minoans (2) | neutral | ally | Computer players who should live in peace are allies, because neutral soldiers fight on sight. |
| Canaanites (3) | Libyans (4) | neutral | ally | Computer players who should live in peace are allies, because neutral soldiers fight on sight. |
| Libyans (4) | Canaanites (3) | neutral | ally | Computer players who should live in peace are allies, because neutral soldiers fight on sight. |
| **You**, Kingdom of Egypt (1) | Canaanites (3) | neutral | enemy later | War begins in the mission, by a trigger. The original has none, because a neutral player is attacked as he is. |
| Canaanites (3) | **You**, Kingdom of Egypt (1) | neutral | enemy later | War begins in the mission, by a trigger. The original has none, because a neutral player is attacked as he is. |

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

The file also counts conquest, but it gives you no enemy, so it does not say who would have to fall. Whether it wins with us is in [the rules](../README.md#comfort).

**You lose** when you are defeated.


Read from the original with the SHA-256 `e2f65e0fc051a416e62f1b2b4bfcaf44939dff30e4cefd12aa3623073cf099e9`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **A stronger start.** The owner, 2026-12-28, of the enemies who start about as poor as those of Colonization of Ionia: "Yes, all but Greece 1". The Canaanites get 5 villagers, a Storage Pit and a Granary more, and 220 food and 350 wood by a trigger. All of it stands on free ground, and nothing of the original moves.
- The Canaanites and the Libyans are neutral to everybody. In [a rehearsal](../../tries.md#what-the-rehearsal-showed) of Return of Rome neutral soldiers fought on sight. So the Libyans are your enemies from the start here. The Canaanites are your ally, until you make them neutral or an enemy in the window for diplomacy. They also turn against you themselves: their script begins the war a minute before their first attack leaves, because an ally does not fight. The three others are allies of each other.
- **A hint of ours** says how war begins: "To go to war with the Canaanites, open Diplomacy and set them to Neutral or Enemy." The original does not have it.

## 4. Intended behaviour

Status: approved

### Minoans (2), red, Minoan

- **Goal** (shown): Trade. They are your ally, and the trade with their two Docks is the best on the map.
- **Does** (assumed): General opponent that stays at home: it fishes, trades and defends itself.
- **You** (shown): The objectives warn that partners may stop the trade and attack.
- **You** (shown): Leave the Docks of a partner standing, even when you fight him.
- **Settings** (assumed): first attack none; size 2 to 5; target who attacks it; never starts a fight.

### Canaanites (3), yellow, Phoenician

- **Goal** (shown): Grow from the Stone Age. They are a trade partner who may turn.
- **Does** (described, Wiki excerpt): Has a small army and a few buildings in the west, near gold. It is likely to turn against you.
- **Does** (assumed): Gathers and grows slowly before that.
- **Does** (assumed): Gets better only a little, as this mission teaches: Leather Armor for soldiers from minute 30. The owner, 2026-12-27: "2nd greek missions as well, they should scale up, the waves feel great but they need to technologically advance. Also do a scan for other missions".
- **You** (shown): Trade with them by sea.
- **Settings** (assumed): first attack minute 20; size 5 to 8; target your Dock and your outer buildings; never before the first quarter of an hour.

### Libyans (4), brown (here purple), Hittite

- **Goal** (shown): Rule the sea. Five Scout Ships lie at five places.
- **Does** (shown): Has only a Dock, two Stone Throwers and two Bowmen, with no resources and no villager. What it loses is gone. In the build its Dock brings it wood since 2026-12-27, so it builds new ships (section 5).
- **Does** (described, Wiki excerpt and Hints guide): Hunts trade ships with its own ships.
- **You** (shown): Warships of your own make the trade safe.
- **Settings** (assumed): first attack minute 8; size 1 to 3 ships; target trade ships and fishing boats; never all five ships at once.

## 5. Open doubts and known faults

- There are two gold mines on the whole map, so gold comes from trade.
- In the old version Return of Rome's computer players traded only with allies.
- One guide expects soldiers from ships as well, 10 to 15 at a time. Which player lands them it does not say. Our orders to transports landed nobody ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)). See [the list](../README.md#landings).
- The owner saw no real attack in his games, but he wins fast. He accepted what the wiki says: the Libyans hunt trade ships, and the Canaanites can turn against you later.
- On Hard the first attack of the Canaanites leaves in minute 16 and not in 15, because the war begins a minute before it.
- The build does not let the Minoans fish or trade yet. They have a town and defend it, and you can trade with their Docks.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it.
- **Resources from buildings** (our choice, [the rule](../README.md#resources-from-buildings)): the Libyans get 54 wood a minute on Moderate from their 1 standing building, 28 wood on Standard and 90 wood on Hard. Each building that falls takes its share with it.
