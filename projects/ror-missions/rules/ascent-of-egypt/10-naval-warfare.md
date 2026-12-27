# Naval Warfare

[Ascent of Egypt](../README.md), mission 10.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: d642af13ae76436d -->

## 1. Factions

Map: 72 x 72 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Kingdom of Egypt (1) | blue | Egyptian | Bronze Age | 50 | 300, 250, 200, 200 |
| Libyan Raiders (2) | red | Egyptian | Bronze Age | 50 | 100, 100, 200, 0 |

- You: enemy of Libyan Raiders (2)

On the map for **You**, Kingdom of Egypt (1):

- (10, 22): 5 House, Granary, Market
- (10, 43): 3 Villager, Dock, Stable, Town Center
- (9, 61): Storage Pit

On the map for Libyan Raiders (2):

- (60, 17): 5 Bowman, 4 House, 3 Villager, Barracks, Granary, Sentry Tower, Storage Pit, Town Center
- (54, 63): 2 Scout Ship
- (31, 62): Sentry Tower
- (45, 59): Sentry Tower
- (38, 46): Sentry Tower
- 14 pieces of Small Wall, (63, 15) to (67, 20)

Gaia, and owned by whoever captures it:

- (65, 17): Artifact

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Kingdom of Egypt (1) | Bronze Age | nothing |
| Libyan Raiders (2) | Bronze Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- the Artifact at (65, 17) is brought into (7, 38) to (15, 47)
- hold the Artifact at (65, 17)

To defeat every enemy does not win by itself.

**You lose** when you are defeated.


Read from the original with the SHA-256 `720cd8d295e411063b0105609639b7467fa16257d3db52bb2471be4739d4fc0b`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: approved

### Libyan Raiders (2), red, Egyptian

- **Goal** (shown): Keep the stolen Artifact in the middle of their town, and rule the sea.
- **Does** (shown): Has a walled town with five Bowmen, two Scout Ships and Sentry Towers on the small islands. It has no Dock on the map.
- **Does** (assumed): General opponent that builds a Dock and warships first.
- **Does** (seen): Lands soldiers on your shore.
- **Does** (described, Wiki excerpt): Carries them in Light Transports, later in the game. It has the best economy of all opponents in this campaign.
- **You** (shown): Build a navy quickly, clear the sea, then land chariots, archers and infantry.
- **Settings** (assumed): first attack minute 10; size 2 to 6 ships, later also 5 to 10 soldiers from transports; target your Dock and your ships, later your town; never leaves the Artifact without a guard.

**Watch in the original:** in which minute the first soldiers land, how many and where. Whether the Libyans take the Artifact back.

## 5. Open doubts and known faults

- To defeat the Libyans does not win in the original. With us it does, as [comfort](../README.md#comfort): nobody can stop the Artifact any more. The owner played it on 2026-12-27: "defeating them also wins the missions (nice touch, like it)".
- **This mission needs a landing.** The owner saw it in the original. Our orders to transports landed nobody ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)), so a way must be found. See [the list](../README.md#landings).
- **The build lands since 2026-12-27**, after the owner played it: "the enemy build a lot of ships but never attacks". The test `landing, again and again` was [good in the game](../../tries.md#landing) that morning. The landing in this mission is not seen.
- **Why the ships never attacked is not known.** One fault of the script would do it, a wave that is called home as soon as it has left, and it is repaired. Whether it was at work here is not shown.
- **In the build** the Libyans land from minute 16 on Moderate (24 on Standard, 12 on Hard), up to 5 soldiers on each voyage, again as long as it can pay. Its 4 soldiers nearest to the town never board. A Scout Ship is trained only with 300 wood in stock while they have no transport.
