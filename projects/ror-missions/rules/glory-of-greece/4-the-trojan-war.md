# The Trojan War

[Glory of Greece](../README.md), mission 4.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 293a5f43c0511bfe -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Mycenaeans (1) | blue | Greek | Bronze Age | 50 (ours 200) | 300, 400, 300, 300 |
| Troy (2) | red | Hittite | Bronze Age | 50 (ours 200) | 300, 600, 300, 300 |
| Trojan Defenders (3) | yellow | Hittite | Stone Age | 50 (ours 200) | 0, 0, 0, 0 |

- Troy (2): ally of Trojan Defenders (3)
- **Not the same both ways:** You see Troy (2) as neutral, and Troy (2) sees you as enemy
- **Not the same both ways:** You see Trojan Defenders (3) as neutral, and Trojan Defenders (3) sees you as enemy

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| **You**, Mycenaeans (1) | Troy (2) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |
| **You**, Mycenaeans (1) | Trojan Defenders (3) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |

On the map for **You**, Mycenaeans (1):

- (17, 13): 4 Axeman, 4 House, 4 Villager, 3 Bowman, 3 Farm, Achilles, Ajax, Archery Range, Barracks, Granary, Market, Odysseus, Storage Pit, Watch Tower
- (37, 26): 5 Villager, 4 House, 2 Bowman, Town Center
- (44, 3): 2 House, Stable
- (27, 43): Dock

On the map for Troy (2):

- (78, 78): 18 House, 10 Sentry Tower, 7 Improved Bowman, 4 Villager, 3 Farm, 3 Stone Thrower, 2 Barracks, Archery Range, Government Center, Granary, Market, Siege Workshop, Stable, Temple, Town Center
- (33, 87): 3 Villager, 2 Farm, Granary, Sentry Tower, Storage Pit
- (71, 57): Dock
- 109 pieces of Medium Wall, (51, 64) to (95, 95)

On the map for Trojan Defenders (3):

- (80, 92): 8 Broad Swordsman, 4 Improved Bowman, 2 Stone Thrower, Hector, Paris
- (80, 8): 2 War Galley
- (64, 26): War Galley
- (28, 84): War Galley
- (46, 63): War Galley
- (29, 63): War Galley
- (55, 51): War Galley
- (78, 44): War Galley

Gaia, and owned by whoever captures it:

- (80, 95): Artifact

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Mycenaeans (1) | Bronze Age | nothing |
| Troy (2) | Bronze Age | nothing |
| Trojan Defenders (3) | Stone Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- Hector of Trojan Defenders (3) at (78, 94) is destroyed
- Paris of Trojan Defenders (3) at (82, 95) is destroyed
- hold the Artifact at (80, 95)

The file also counts conquest, but it gives you no enemy, so it does not say who would have to fall. Whether it wins with us is in [the rules](../README.md#comfort).

**You lose** when you are defeated, or when one of these reaches its goal:

- Troy (2): Mycenaeans (1) is defeated


Read from the original with the SHA-256 `475a8ae44816777a8374b31c456091f0e48d9732c749f45c4c5e7ce9952b3a6c`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- You see both opponents as neutral, and they see you as an enemy. Both sides are enemies here, because your units would not fight back in Return of Rome.

## 4. Intended behaviour

Status: proposed

### Troy (2), red, Hittite

- **Goal** (shown): Hold the city. It wins when you are defeated.
- **Does** (shown): Sits behind walls with ten Sentry Towers and three Stone Throwers, far across the sea.
- **Does** (assumed): General opponent that defends first.
- **Does** (described, Full guide and Hints guide): Sends its ships against you, and lands soldiers on your island. When its Docks are gone, both end.
- **You** (shown): Win the sea, take the resources of the islands, and land with a large army.
- **Settings** (assumed): first attack minute 15; size 2 to 6 ships, later also 5 to 10 soldiers from transports; target your Dock and your ships, later your town; never leaves the walls with its towers' guard.

### Trojan Defenders (3), yellow, Hittite

- **Goal** (shown): Protect Hector, Paris and the treasure.
- **Does** (shown): Twelve soldiers and two Stone Throwers stand with the heroes at (80, 92). Eight War Galleys lie spread over the sea.
- **Does** (shown): Cannot grow. It has no villager, no building and no resources.
- **Does** (described, Full guide and Campaign guide): The heroes come out as soon as you are near, so you can draw them into a fight.
- **You** (shown): Hector and Paris must both fall.
- **Settings** (assumed): first attack when a ship comes near; size 1 to 2 ships; target your ships; never moves the heroes out of the city. No script of ours leads them: the game does.

**Watch in the original:** whether Troy lands soldiers, in which minute, and how many. Whether the Trojan ships hunt or wait.

## 5. Open doubts and known faults

- You start with Achilles, Ajax and Odysseus. The file calls it no defeat when they fall.
- Two guides tell of landings here. Our orders to transports landed nobody ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)). See [the list](../README.md#landings).
- **The build lands nobody yet.** Troy sends only its ships. The part of a script that lands soldiers is written, and comes in when the test `landing, again and again` is [good in the game](../../tries.md#landing).
- Whether the ships of the Trojan Defenders stay where they are, and whether Hector and Paris come out, is left to the game.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it.
