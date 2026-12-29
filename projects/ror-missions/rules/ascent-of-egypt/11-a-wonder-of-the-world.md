# A Wonder of the World

[Ascent of Egypt](../README.md), mission 11.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: fa91aa90fd7b646f -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Kingdom of Egypt (1) | blue | Egyptian | Bronze Age | 50 (ours 200) | 400, 250, 100, 100 |
| Canaanites (2) | red | Phoenician | Bronze Age | 50 (ours 200) | 2000, 3000, 2000, 0 |
| Canaanites (3) | yellow | Phoenician | Bronze Age | 50 (ours 200) | 0, 0, 0, 0 |
| Minoans (4) | brown (here purple) | Minoan | Bronze Age | 50 (ours 200) | 0, 0, 0, 0 |

- You: enemy of Canaanites (2); ally of Canaanites (3), Minoans (4)
- Canaanites (2): ally of Canaanites (3), Minoans (4)
- Canaanites (3): ally of Minoans (4)

On the map for **You**, Kingdom of Egypt (1):

- (104, 45): 5 House, 5 Improved Bowman, 2 Villager, 2 Watch Tower, Dock, Light Transport, Market, Stable, Town Center, Trade Boat
- (112, 24): 2 Farm, 2 Villager, Granary, House

On the map for Canaanites (2):

- (13, 20): 5 Bowman, 5 House, 4 Short Swordsman, 3 Fishing Boat, 3 Watch Tower, 2 Scout Ship, 2 Stone Thrower, Archery Range, Barracks, Dock, Light Transport, Market, Siege Workshop

On the map for Canaanites (3):

- (20, 107): 7 House, 2 Fishing Boat, Dock, Market, Storage Pit, Trade Boat

On the map for Minoans (4):

- (63, 114): 2 House, Dock, Fishing Boat, Market, Trade Boat

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Kingdom of Egypt (1) | Bronze Age to Iron Age | nothing |
| Canaanites (2) | Bronze Age to Iron Age | nothing |
| Canaanites (3) | Bronze Age to Iron Age | nothing |
| Minoans (4) | Bronze Age to Iron Age | nothing |

[A Wonder](../README.md#wonders) may be built by: **You**, Kingdom of Egypt (1).

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- own 1 Wonder

To defeat every enemy does not win by itself.

**You lose** when you are defeated.


Read from the original with the SHA-256 `fa1c38f5250d9dbea8bfb34098bf416b09965b5192cceef389d5e931d39f73b8`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **You** build the Wonder in a quarter of the time of Return of Rome: 875 seconds of one villager's work, and not 3500. AoE1 DE made it faster in this mission only, as the owner knows (2026-12-27: "only on this missions, build a lot faster"). Its file does not show by how much: the game's own number is 8000 everywhere. So the quarter is a guess.
- **The screen has one objective**, to build a Wonder. The owner, 2026-12-27: it "should just be 'build a wonder'". The Iron Age and the stock of 1000 wood, stone and gold, which the original lists below it, are in the hints.

## 4. Intended behaviour

Status: approved

### Canaanites (2), red, Phoenician

- **Goal** (shown): Keep you from the Wonder, and guard the gold in their corner.
- **Does** (shown): Starts rich, with 2000 food, 3000 wood and 2000 gold, a Siege Workshop, warships and a transport, but without a villager or a Town Center.
- **Does** (seen): Lands soldiers on your shore. The owner calls it one of the most oppressive parts of the mission.
- **Does** (described, Wiki excerpt): Sends Scout Ships first, and lands the first soldiers and Stone Throwers from minute 6 on. It has no villagers, so three or four landings are all it can pay for.
- **Does** (described, FAQ): After that it only closes your shore with ships.
- **You** (shown): Prepare defences first. Trade for gold instead of fighting for it.
- **Settings** (assumed): first attack minute 6; size 5 to 10 soldiers with 1 or 2 Stone Throwers, three or four times; target your shore and the buildings there; never the towns of its allies.

### Canaanites (3), yellow, Phoenician

- **Goal** (shown): Be a harbour for your trade. They are your ally.
- **Does** (shown): Has a Dock, a Market and boats, but no villager and no soldier.
- **Settings** (assumed): first attack none; size none; target none; never fights.

### Minoans (4), brown (here purple), Minoan

- **Goal** (shown): The same as the allied Canaanites: a harbour for your trade.
- **Settings** (assumed): first attack none; size none; target none; never fights.

**Watch in the original:** in which minute the first soldiers land, how many and where, and how often they come again.

## 5. Open doubts and known faults

- The Canaanites (2) are allies of both harbours, which are allies of you.
- **This mission needs a landing.** The owner saw it, and without it the mission loses its main danger. Our orders to transports landed nobody ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)). See [the list](../README.md#landings).
- In the game of 1997 the Canaanites had villagers and kept coming. In AoE1 DE they have none, as the file shows too.
- **The build lands since 2026-12-27**, after the owner played it: "wonder egypt missions also doesn't land troops". The owner's earlier word on these landings is that they are "one of the most oppresive parts of the mission", so they come again and again. They are not seen in this mission.
- **In the build** a voyage of the Canaanites takes up to 5 soldiers, one of them a Stone Thrower. On Moderate the first is in minute 6, on Standard minute 9 with 3 soldiers, on Hard minute 4.5 with shorter pauses. The voyages go on for the whole mission, as long as they have soldiers and a transport, which is more than the three or four of *Settings*. Their buildings pay for them, so each one that you destroy makes the landings rarer. A lost transport is built again, one at a time, and before that a lost Scout Ship is replaced only with 300 wood in stock.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it.
- **Resources from buildings** (our choice, [the rule](../README.md#resources-from-buildings)): the Canaanites get 42 food and 103 wood and 19 gold a minute on Moderate from their 13 standing buildings, 17 food and 44 wood and 7 gold on Standard and 55 food and 168 wood and 26 gold on Hard. Each building that falls takes its share with it.
