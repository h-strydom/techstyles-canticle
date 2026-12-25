# Coup

[Yamato, Empire of the Rising Sun](../README.md), mission 6.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: e1bde3956a532de9 -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Prince Naka no Oe (1) | blue | Yamato | Tool Age | 50 | 200, 200, 0, 100 |
| Soga (2) | red | Yamato | Iron Age | 50 | 200, 200, 0, 100 |
| Fujiwara (3) | yellow | Yamato | Tool Age | 50 | 200, 200, 0, 100 |

- You: ally of Soga (2), Fujiwara (3)
- **Not the same both ways:** Soga (2) sees Fujiwara (3) as ally, and Fujiwara (3) sees Soga (2) as enemy

On the map for **You**, Prince Naka no Oe (1):

- (62, 23): 4 House, Market, Town Center
- (57, 34): 2 Villager, Granary
- (73, 14): 2 Villager, Storage Pit

On the map for Soga (2):

- (40, 36): 33 House, 15 Composite Bowman, 7 Trade Workshop, 4 Stone Thrower, 2 Archery Range, 2 Barracks, 2 Granary, 2 Guard Tower, 2 Storage Pit, 2 Temple, Government Center, Market, Stable, Town Center
- 2 pieces of Fortified Wall, (42, 13) to (46, 13)
- 44 pieces of Medium Wall, (37, 14) to (50, 27)

On the map for Fujiwara (3):

- (81, 64): 4 House, 3 Villager, 2 Sentry Tower, Dock, Town Center
- 6 pieces of Medium Wall, (70, 76) to (82, 90)

Gaia, meant for you and for no computer player:

- (77, 87): 4 House, Granary, Town Center

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Prince Naka no Oe (1) | Tool Age to Iron Age | nothing |
| Soga (2) | Iron Age | nothing |
| Fujiwara (3) | Tool Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- the Government Center of Soga (2) at (44, 13) is destroyed

The file also counts conquest, but it gives you no enemy. Who would have to fall is not known, so this way to win is not built before somebody has seen it in the original.

**You lose** when you are defeated.


Read from the original with the SHA-256 `3c763b9b9ea9b6dabc79051dff6f6f971e70348bc654689586eef48c971a86e7`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- Not settled: how the Soga ask for gifts and turn on you. See the doubts.

## 4. Intended behaviour

Status: proposed

### Soga (2), red, Yamato

- **Goal** (shown): Keep their power over the throne. They are your ally in name, and suspicious.
- **Does** (shown): Holds the capital right beside you, with 15 Archers and four Stone Throwers, and is two ages ahead of you.
- **Does** (shown): Can be kept quiet with gifts, until you are strong enough.
- **Does** (assumed): Turns against you when no gift comes for a while. A message warns the player before.
- **You** (shown): Give gifts, trade for gold with the Fujiwara, or move to the empty town beside them at (77, 87).
- **Settings** (assumed): first attack minute 12, later after each gift; size 5 to 15; target your town; never attacks the Fujiwara first.

### Fujiwara (3), yellow, Yamato

- **Goal** (shown): Trade with you and shelter you. They hate the Soga.
- **Does** (shown): A small town with a Dock and three villagers that stays in the Tool Age.
- **Does** (assumed): General opponent of the Soga that mostly defends.
- **Settings** (assumed): first attack none; size 2 to 5; target Soga soldiers near its town; never attacks you.

**Watch in the original:** what the Soga do when you give nothing, how much is enough, how often they want it, and what the player sees and hears. Try once with gifts, once without, and once with an early move.

## 5. Open doubts and known faults

- **Known fault of the old version:** the Soga never ask for tribute. The mission file has no condition and no message about it, so the original does it in some other way.
- You may not attack an ally by accident. When do you become enemies: by your choice, by your first attack, or by theirs?
- Return of Rome has a trigger condition for tribute. That it counts gifts to a computer player must be tried.
