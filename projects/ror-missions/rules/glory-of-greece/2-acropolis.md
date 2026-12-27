# Acropolis

[Glory of Greece](../README.md), mission 2.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 135fdc8c5d468d46 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Mycenaeans (1) | blue | Greek | Tool Age | 50 | 400, 400, 200, 400 |
| Tiryns (2) | red | Greek | Bronze Age | 50 | 400, 400, 200, 200 |

- You: enemy of Tiryns (2)

On the map for **You**, Mycenaeans (1):

- (18, 103): 8 Clubman, 5 House, 3 Villager, Barracks, Granary, Market, Scout, Storage Pit, Town Center, Watch Tower

On the map for Tiryns (2):

- (49, 35): 8 Clubman, 5 Villager, 4 House, 3 Scout, 2 Watch Tower, Barracks, Granary, Stable, Storage Pit, Town Center
- (58, 1): 2 House, 2 Watch Tower
- (35, 11): Dock, Watch Tower
- (68, 78): Watch Tower
- (16, 21): Watch Tower
- (97, 20): Watch Tower
- (28, 22): Light Transport
- 29 pieces of Small Wall, (47, 0) to (60, 8)

Gaia, and owned by whoever captures it:

- (53, 4): Ruins

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Mycenaeans (1) | Tool Age to Bronze Age | nothing |
| Tiryns (2) | Bronze Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- own 2 Sentry Tower inside (44, 0) to (61, 13)
- hold the Ruins at (53, 4)

**You also win** when this is true: all enemies are defeated: Tiryns (2).

**You lose** when you are defeated.


Read from the original with the SHA-256 `f4609d0c183a76f3b89274cefa62ceb2f0dbf0e78b5042a73c140a70733ed9e3`.

<!-- End of the facts. The rest is written by hand. -->

### Won and lost otherwise than the file says

- **To defeat all enemies does not win.** Only the two Sentry Towers do, together with the Ruins. The owner, 2026-12-27: "a mission that you are required to build something, or build something specifically somewhere shouldn't be winnable by conquest". The file counts it.

### Differences from the original

None known.

## 4. Intended behaviour

Status: proposed

### Tiryns (2), red, Greek

- **Goal** (shown): Take the land that you hold. It presses you from the start.
- **Does** (shown): Is one age ahead of you, has 8 Clubmen and 3 Scouts, and has single Watch Towers far out on the map.
- **Does** (assumed): General opponent that goes for the mines first.
- **Does** (described, Forum): At the release in 2018 it came with 3 or 4 Scouts within five minutes, and then with 10 to 15 Axemen.
- **Does** (described, Full guide): Stays in the Tool Age for a very long time, with many soldiers.
- **Does** (seen): The waves stay as they are, and the soldiers get better. The owner, 2026-12-27: "2nd greek missions as well, they should scale up, the waves feel great but they need to technologically advance".
- **Does** (assumed): The steps, in minutes on Moderate. 14: Toolworking and Leather Armor. 20: Short Swordsmen instead of new Clubmen. 26: Broad Sword and Scale Armor. 33: Metalworking, Bronze Shield, and an Academy with 6 Hoplites on top. Upgrades are paid only when no wave is out and food for three of the largest waves stays over. Broad Sword also needs the Barracks to be done before the next wave leaves, so it comes only after a wave that was beaten early, or never.
- **You** (shown): Save your first stone for towers, and hold stone and gold mines. The Ruins lie close to its towers at (58, 1).
- **Settings** (assumed): first attack minute 5, with its Scouts; size 3, later 6 to 12; target your miners and your nearest tower; never gives up the houses at the Ruins without a fight.

**Watch in the original:** whether it takes the Ruins back.

## 5. Open doubts and known faults

- What the Flares do in the original is not known. We guess that they only mark places. Does a player see them?
- Tiryns has a Dock and a transport, and nobody tells of ships or landings. The build leaves them alone.
- Its soldiers go up to 40 tiles to help whoever is hit, so that the houses at the Ruins are not left alone. Its Scouts leave with its waves, before all others. Whether that is enough, and whether its first wave is the three Scouts, is not seen ([try 27](../../tries.md#what-the-tests-answer)).
