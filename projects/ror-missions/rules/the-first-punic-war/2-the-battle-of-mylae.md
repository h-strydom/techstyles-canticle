# The Battle of Mylae

[The First Punic War](../README.md), mission 2.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: bc9bceccb7d686b6 -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Carthaginians (1) | blue | Carthaginian | Tool Age | 50 (ours 200) | 200, 200, 0, 100 |
| Romans (2) | red | Roman | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Syracusans (3) | yellow | Greek | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |

- You: enemy of Romans (2), Syracusans (3)
- Romans (2): ally of Syracusans (3)

On the map for **You**, Carthaginians (1):

- (40, 79): 7 House, 4 Slinger, 3 Villager, 2 Dock, 2 Farm, 2 Storage Pit, Barracks, Granary, Market, Town Center
- 52 pieces of Small Wall, (27, 70) to (57, 90)

On the map for Romans (2):

- (110, 98): 10 House, 3 Dock, 3 Sentry Tower, 3 Short Swordsman, 3 Villager, 2 Barracks, 2 Market, Archery Range, Fishing Boat, Government Center, Siege Workshop, Stable, Temple, Town Center, War Chest
- (35, 32): 4 House, 4 Short Swordsman, Barracks, Dock, Storage Pit
- (137, 87): 2 Villager
- 40 pieces of Medium Wall, (98, 88) to (125, 110)

On the map for Syracusans (3):

- (36, 125): 9 House, 3 Hoplite, 3 Villager, 2 Dock, 2 Fishing Boat, Barracks, Guard Tower, Market, Scout Ship, Storage Pit, Temple, Town Center, War Chest

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Carthaginians (1) | Tool Age to Iron Age | nothing |
| Romans (2) | Bronze Age to Iron Age | nothing |
| Syracusans (3) | Bronze Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- the War Chest of Romans (2) at (114, 97) is brought into (35, 70) to (48, 77)
- the War Chest of Syracusans (3) at (35, 120) is brought into (35, 70) to (48, 77)

**You also win** when this is true: all enemies are defeated: Romans (2), Syracusans (3).

**You lose** when you are defeated.


Read from the original with the SHA-256 `b82ce2a867e69a80bb8f670305eec2500e4ce211308b09784c6d0ce05e241e7e`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: proposed

### Romans (2), red, Roman

- **Goal** (shown): Rule the sea with a new fleet, and hold the supplies in the War Chest.
- **Does** (shown): Three Docks, a walled town, and a second small camp with four swordsmen at (35, 32). It has no warship yet.
- **Does** (shown): Attacks your coast with its ships.
- **Does** (assumed): General opponent that builds ships first.
- **Does** (described, Wiki excerpt): Warships come first, and behind them a transport full of soldiers.
- **Does** (described, Full guide): Finds you by your buildings at the coast. A town further inland stays unseen for long.
- **You** (shown): Walls and towers at the coast, until your own navy is ready.
- **Settings** (assumed): first attack minute 6; size 2 to 6 ships, later, from minute 14, with up to 5 soldiers in a transport; target your Docks and coast; never leaves the War Chest without a guard.

### Syracusans (3), yellow, Greek

- **Goal** (shown): Hold the second War Chest. They stand with Rome.
- **Does** (shown): A town with three Hoplites, two Docks and one Scout Ship.
- **Does** (assumed): General opponent, weaker at sea.
- **Does** (described, Full guide): Attacks early too, with warships that throw stones.
- **Does** (assumed): Not a weak town in our build: only its fleet is the smaller one. It has a town and attacks.
- **Settings** (assumed): first attack minute 9; size 1 to 4 ships; target your fishing boats and your coast; never leaves the War Chest without a guard.

**Watch in the original:** in which minute the first Romans land, and how many. Whether the camp at (35, 32) attacks by itself.

## 5. Open doubts and known faults

- How does a War Chest travel on a transport in Return of Rome ([try 4](../../tries.md))? Both must cross the sea.
- **This mission needs a landing.** The wiki describes it. Our orders to transports landed nobody in earlier tests ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)). The build has a landing all the same, which no run in the game has shown yet. See [the list](../README.md#landings).
- Not built: Catapult Triremes of Syracuse, so their warships shoot arrows. They start in the Bronze Age and would need the Iron Age and two technologies, while the full guide, on Hardest, tells of an early attack.
- The guards of the War Chest never board the transport. A second beach takes the landing when something stands at the first.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it.
- Both towns build a lost Barracks or Dock again. While the Romans have no transport, a warship is trained only with 300 wood: a ship costs less than a transport, so their Docks would spend the wood first. Farms wait in the same way.
- The objective of the other way to win counts the two opponents that are gone.
- **The warships go with the transport** (4394), as the source says: warships first, a transport behind them.
- **The first landing** comes at minute 14 on Moderate and not at minute 10 (our choice, 4394): you start in the Tool Age, and the owner had landings too early in Yamato.
