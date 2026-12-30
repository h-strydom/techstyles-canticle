# Island Hopping

[Yamato, Empire of the Rising Sun](../README.md), mission 2.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: a75d12405bbddc78 -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Yamato (1) | blue | Yamato | Stone Age | 50 (ours 200) | 0, 0, 0, 0 |
| Shikoku (2) | red | Shang | Iron Age | 50 (ours 200) | 200, 0, 200, 200 |

- You: enemy of Shikoku (2)

On the map for **You**, Yamato (1):

- (82, 58): 3 Composite Bowman, 2 Phalanx, 2 War Galley, Ballista, Catapult, Heavy Transport, Light Transport

On the map for Shikoku (2):

- (47, 15): 6 House, 6 Phalanx, 4 Bowman, 2 Axeman, Granary
- (5, 56): 12 House, Dock, War Galley
- (84, 15): 7 House, 3 Composite Bowman, Dock, Granary
- (59, 46): 9 House, Dock, Granary, Storage Pit
- (81, 95): 5 House, Guard Tower, Stone Thrower
- (11, 5): 3 House, Bowman, Dock
- (60, 81): 2 Priest, Composite Bowman, War Galley
- (10, 82): 3 Villager, Storage Pit
- (5, 17): Bowman, House
- (34, 16): Bowman, House
- spread out, (13, 13) to (38, 60): 3 Bowman, 2 Composite Bowman, War Galley

Gaia, and owned by whoever captures it:

- (46, 73): Artifact
- (11, 31): Artifact
- (85, 15): Artifact
- (25, 3): Artifact
- (44, 9): Artifact
- (22, 60): Artifact

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Yamato (1) | Stone Age to Iron Age | nothing |
| Shikoku (2) | Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- hold the Artifact at (85, 15)
- hold the Artifact at (44, 9)
- hold the Artifact at (25, 3)
- hold the Artifact at (11, 31)
- hold the Artifact at (22, 60)
- hold the Artifact at (46, 73)

**You also win** when this is true: all enemies are defeated: Shikoku (2).

**You lose** when you are defeated.

The file also holds the setting `artifacts 5`, which this mode does not use.

The file also holds the setting `all conditions 1`, which this mode does not use.


Read from the original with the SHA-256 `6e67cfce5a822e3244d04f2c7f7840a07623bf3690c3c32eae69d00995d96e22`.

<!-- End of the facts. The rest is written by hand. -->

### Won and lost otherwise than the file says

- **To defeat all enemies does not win.** You can never build here (the owner, 2026-12-29, [the rule](../README.md#comfort)). The file counts it.

### Differences from the original

- **Red trains, researches and builds nothing**, villagers included. The owner: "Red should not be able to train any units." Its script has no such order. A scenario of ours cannot switch off single units.
- **Without a Transport** ([the rule](../README.md#losing-something-that-you-need)): the mission is lost when both are gone and an Artifact lies on an island where you have nothing. A ship of war may be able to take an Artifact near the water (our guess: within 5 tiles), so for those the War Galleys must be gone too. Else the message says only that no Transport is left.

## 4. Intended behaviour

Status: proposed

### Shikoku (2), red, Shang

- **Goal** (shown): Keep the six Artifacts on the islands.
- **Does** (shown): Small garrisons on many islands, three War Galleys and four Docks. It has no wood.
- **Does** (assumed): The garrisons are guards. The ships attack who crosses the water. It trains, researches and builds nothing, villagers included.
- **Does** (described, Full guide): Builds its War Galleys at the Dock in the south. When that Dock is gone, no new ones come. Not here.
- **You** (shown): Shoot from the water or across it with siege weapons, and destroy the Docks quickly.
- **Settings** (assumed): first attack minute 4; size 1 to 2 ships, one ship stays, so at most two of the three sail, and none once only one is left; target your ships and transports; never lands soldiers.

**Watch in the original:** whether a new ship ever comes from the Dock in the south.

## 5. Open doubts and known faults

- All your forces are 11 units. The file calls their loss no defeat. We do, where nothing can win any more.
- The guide says that it builds ships, and StrategyWiki tells the same of the game of 1997. Here it does not, by the owner's word.
- Its three villagers have nothing to work for. The script gives them no order, so they do what the game does by itself. Not seen.
- It holds Artifacts, so it never [gives up](../README.md#giving-up), also without a ship.
- Without a town its times are those of the sheet: on Moderate a wave every 3 minutes, not every two and a half ([attacks](../README.md#attacks-come-more-often)). Not seen.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it.
- **Seen in the game on 2026-12-28:** it is won with all six Artifacts yours at the same time, and lost when nothing of yours is left, without a script error. Guards who stand beside an Artifact take it back, and the counter goes down again. On Moderate one War Galley attacks a transport at 3:40 and stays. In a match where your boats could not sink, no second one followed until 13:53. That was before it stopped training.
