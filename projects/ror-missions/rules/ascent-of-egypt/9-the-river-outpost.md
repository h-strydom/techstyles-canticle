# The River Outpost

[Ascent of Egypt](../README.md), mission 9.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 29e19e2bba263477 -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Kingdom of Egypt (1) | blue | Egyptian | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Nubians (2) | red | Egyptian | Tool Age | 50 (ours 200) | 200, 200, 0, 100 |

- You: enemy of Nubians (2)

On the map for **You**, Kingdom of Egypt (1):

- (69, 83): 5 Villager, 3 House, Granary, Storage Pit, Town Center

On the map for Nubians (2):

- (10, 72): 2 Bowman, Dock, Scout Ship
- (7, 61): 2 Bowman, Dock
- (45, 63): 2 Watch Tower, Scout Ship
- (48, 50): 3 Watch Tower
- (37, 40): Scout Ship
- (61, 38): Scout Ship
- (19, 63): Scout Ship

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Kingdom of Egypt (1) | Bronze Age | nothing |
| Nubians (2) | Tool Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- own 2 Sentry Tower inside (22, 39) to (58, 69)
- own 1 Town Center inside (21, 39) to (59, 65)

**You also win** when this is true: all enemies are defeated: Nubians (2).

**You lose** when you are defeated.


Read from the original with the SHA-256 `86a8c399f25b250f608e01f1fe77ff22392ef874d53f327725b41f5e92ceab5a`.

<!-- End of the facts. The rest is written by hand. -->

### Won and lost otherwise than the file says

- **To destroy all Nubians does not win.** Only the two Sentry Towers and the Town Center on the island do. This is the owner's own choice of 2026-12-26: "defeating the nubians shouldn't count, they have practically nothing." The wiki (excerpt) has it otherwise: it says that AoE1 DE, and only it, is also won that way. The file says so too.

### Differences from the original

- The story says that the island lies to the south. On the map it lies west of your town, and a hint says so ([our_words.json](../../src/ror_missions/our_words.json)).

## 4. Intended behaviour

Status: approved

### Nubians (2), red, Egyptian

- **Goal** (shown): Keep the island and raid down the river.
- **Does** (shown): Holds the island with five Watch Towers. It has five Scout Ships, four Bowmen and two Docks, and no villager.
- **Does** (assumed): The ships attack what you have on the water and at the shore.
- **Does** (described, Hints guide): Never has more than its ships and its Watch Towers. No attack by land comes.
- **You** (shown): Clear the towers with warships or a few Axemen. Then bring enough villagers, because lions and crocodiles live on the island.
- **Settings** (assumed): first attack minute 5; size 1 to 3; target your ships and your shore; never lands soldiers.

**Watch in the original:** whether the Nubians build new ships, for which they have only 200 wood.

## 5. Open doubts and known faults

- A second Town Center needs a Government Center in the original. It must be the same in Return of Rome.
- The areas for the Town Center and for the towers are not quite the same. The player only hears "on the island".
- The wiki warns that towers which you improve too far no longer count for the goal. After an upgrade units keep their old number in Return of Rome ([F-0010](../../../../research/findings/F-0010-upgraded-units-keep-their-id.md)). Whether towers do must be tried.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it.
- **Resources from buildings** (our choice, [the rule](../README.md#resources-from-buildings)): the Nubians get 54 wood a minute on Moderate from their 7 standing buildings, 27 wood on Standard and 90 wood on Hard. Each building that falls takes its share with it.
