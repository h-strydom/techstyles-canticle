# The Battle of the Metaurus

[The Rise of Rome](../README.md), mission 4.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 5a5ca79d17ad5776 -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Romans (1) | blue | Roman | Bronze Age | 50 (ours 200) | 400, 400, 200, 150 |
| Hannibal (2) | red | Carthaginian | Bronze Age | 50 (ours 200) | 50, 200, 100, 400 |
| Hasdrubal (3) | yellow | Carthaginian | Bronze Age | 50 (ours 200) | 200, 200, 200, 400 |

- You: enemy of Hannibal (2), Hasdrubal (3)
- Hannibal (2): ally of Hasdrubal (3)

On the map for **You**, Romans (1):

- (34, 84): 10 Short Swordsman, 9 House, 5 Villager, 2 Farm, 2 Scout, Archery Range, Barracks, Granary, Market, Storage Pit, Town Center
- 34 pieces of Small Wall, (15, 81) to (23, 93)

On the map for Hannibal (2):

- (63, 114): 5 Villager, 4 House, Hoplite, Sentry Tower, Stable, Town Center
- (119, 115): 2 Villager, Town Center
- (105, 115): 2 Dock

On the map for Hasdrubal (3):

- (74, 6): 4 House, 3 Villager, Barracks, Scout, Town Center
- (29, 72): 5 Short Swordsman, 3 Bowman
- (10, 128): 4 Short Swordsman
- (61, 5): Archery Range, Stable
- (66, 23): 2 Sentry Tower
- (10, 31): 2 Short Swordsman
- (47, 11): Sentry Tower
- (91, 29): Sentry Tower
- (51, 25): Sentry Tower
- (22, 16): Short Swordsman
- (6, 43): Short Swordsman

Gaia, meant for you and for no computer player:

- (17, 120): 2 Farm, 2 House, Granary, Market
- (12, 5): 2 House, Storage Pit
- (126, 35): 2 House, Granary

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Romans (1) | Bronze Age to Iron Age | nothing |
| Hannibal (2) | Bronze Age to Iron Age | nothing |
| Hasdrubal (3) | Bronze Age to Iron Age | nothing |

[A Wonder](../README.md#wonders) may be built by: **You**, Romans (1), Hannibal (2), Hasdrubal (3).

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- Hasdrubal (3) is defeated
- Hannibal (2) is defeated

**You also win** when this is true: a Wonder stands for 2000 years.

**You lose** when you are defeated.

The standard rules count for the others as well: an opponent wins when a Wonder stands for 2000 years.


Read from the original with the SHA-256 `82ff9df83e7f26633fbdb6e5889784e05a7ef2323b3cdccac8dfc2cee6ccff22`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **Three camps of nobody with a building** come to you, each as a whole, when something of yours comes within 4 tiles of anything in it. A trigger does it ([Gaia](../README.md#gaia)).
- **The objective names the two Carthaginians** (ticket 4431) and says that each counts only when defeated as a whole. "Carthaginian forces destroyed" did not move when a part fell. Not seen in the game.

## 4. Intended behaviour

Status: proposed

### Hannibal (2), red, Carthaginian

- **Goal** (shown): Join with his brother against Rome.
- **Does** (shown): Two places in the east with seven villagers and nearly no soldier. The nearer one is a weak foothold.
- **Does** (assumed): General opponent.
- **Does** (described, Full guide): Its foothold falls to an early attack. Then it settles again in the north.
- **You** (shown): Strike the foothold early for its land and resources.
- **Settings** (assumed): first attack minute 14; size 4 to 12; target your town; never by the same crossing as Hasdrubal.

### Hasdrubal (3), yellow, Carthaginian

- **Goal** (shown): Come down to Hannibal.
- **Does** (shown): A town, and small groups of soldiers near you and at the villages beyond the rivers.
- **Does** (described, Wiki excerpt and Full guide): Attacks your town at once with the soldiers who stand near it. Later it trains Cavalry, Camel Riders and War Elephants.
- **You** (shown): Hold the shallows. Find the friendly villages.
- **Settings** (assumed): first attack minute 1, then minute 11; size 4 to 12; target your town; never leaves the shallows open for long.

**Watch in the original:** whether the two armies ever attack together, and whether the friendly villages become yours.

## 5. Open doubts and known faults

- The objectives allow a second way: a Wonder of yours that stands long enough. The file has it through its standard rules. How long is that in the original, and in Return of Rome?
- The standard rules count for every player, so an opponent wins by a Wonder that stands long enough. Does an opponent ever try that in the original?
- The full guide won by a Wonder in the western corner, and neither brother attacked it.
- Not built: that Hannibal keeps to another crossing than Hasdrubal. A script names where its soldiers go, and the game picks the way there.
- Not built: that Hannibal settles again in the north. Only the full guide tells it, and our town part founds no town at a chosen place.
- **Since 2026-12-27 the town that you find looks like your own**, in architecture and age: its buildings are made anew as yours, and the chat names each one. Walls keep the look of nobody ([Gaia](../README.md#gaia)). Not seen in this mission.
- Hasdrubal builds a lost Barracks or Stable again, as a general opponent does.
- **At second 0** (computed from the places in the file, not seen in the game): four of your soldiers stand within 3.5 tiles of soldiers of Hasdrubal. The nearest is your Short Swordsman at (29, 75), 1.6 tiles from one of his. So they fight at once, and not from minute 1. The wiki and the full guide say that he attacks at once. We leave the places as the file has them.
- **When something joins you**, a message in the middle of the screen says so: "A camp has joined you" (3 groups). With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
