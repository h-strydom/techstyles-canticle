# Lord of the Euphrates

[Voices of Babylon](../README.md), mission 7.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: c14aa3b95ca30424 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Babylonians (1) | blue | Babylonian | Bronze Age | 50 (ours 200) | 200, 200, 200, 200 |
| Northern Aramaeans (2) | red | Babylonian | Bronze Age | 50 (ours 200) | 200, 200, 200, 200 (ours 360, 450, 200, 200) |
| Western Aramaeans (3) | yellow | Assyrian | Bronze Age | 50 (ours 200) | 200, 200, 200, 200 (ours 540, 675, 200, 200) |

- You: enemy of Northern Aramaeans (2), Western Aramaeans (3)
- Northern Aramaeans (2): ally of Western Aramaeans (3)

On the map for **You**, Babylonians (1):

- (75, 73): 6 Villager, 3 House, Barracks, Granary, Storage Pit, Town Center
- (61, 80): House

On the map for Northern Aramaeans (2):

- (105, 43): 4 Axeman, 4 House, 3 Villager, 2 Farm, 2 Fishing Boat, Barracks, Dock, Granary, Market, Storage Pit, Town Center
- (111, 29): Stable
- (103, 92): Watch Tower
- (98, 110): Watch Tower
- (119, 84): Watch Tower

On the map for Western Aramaeans (3):

- (16, 14): 6 House, 5 Axeman, 3 Villager, Archery Range, Barracks, Granary, Market, Siege Workshop, Stable, Storage Pit, Town Center
- (38, 33): 5 House, 3 Fishing Boat, 2 Light Transport, 2 Watch Tower, Dock, Scout Ship
- (23, 55): 3 House, Watch Tower
- (48, 1): 3 House
- (19, 44): Watch Tower
- 32 pieces of Medium Wall, (0, 8) to (31, 31)
- 24 pieces of Small Wall, (32, 23) to (43, 35)

Gaia, meant for you and for no computer player:

- (119, 110): 4 Chariot Archer, 2 Chariot, 2 Stone Thrower
- (108, 1): Heavy Transport

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Babylonians (1) | Bronze Age to Iron Age | nothing |
| Northern Aramaeans (2) | Bronze Age to Iron Age | nothing |
| Western Aramaeans (3) | Bronze Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- Western Aramaeans (3) is defeated
- Northern Aramaeans (2) is defeated

**You lose** when you are defeated.


Read from the original with the SHA-256 `7be4af70d9c1e420acd5e94398d9b141a500b17eee5c106eda41468550ebb89a`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **A stronger start.** The owner, 2026-12-28, of the enemies who start about as poor as those of Colonization of Ionia: "Yes, all but Greece 1". The Northern Aramaeans get 6 villagers and 1 Farm more, and 160 food and 250 wood by a trigger. The Western Aramaeans get 10 villagers and 3 Farms more, and 340 food and 475 wood by a trigger. All of it stands on free ground, and nothing of the original moves. On Easy a trigger takes some of the added villagers away at the start, so that the Western Aramaeans begin with 8.
- **Our landing knows one beach.** A script cannot search for one, so the soldiers always go ashore at the same place, on the river west of your town. In the original the computer may choose.

## 4. Intended behaviour

Status: proposed

### Northern Aramaeans (2), red, Babylonian

- **Goal** (shown): Take the land on your side of the river.
- **Does** (shown): A town with four Axemen, and three Watch Towers far out.
- **Does** (assumed): General opponent, the nearer one, who attacks first.
- **Does** (described, Campaign guide): Attacks early with Axemen, Cavalry, Chariots and Chariot Archers.
- **Does** (described, Full guide): Has a poorly guarded town in the first minutes.
- **Settings** (assumed): first attack minute 12; size 4 to 10; target your town; never by ship. The owner, 2026-12-29, after version 930, where it was minute 8: "red attacks to early." Easy attacks at minute 18 and Hard at minute 9.

### Western Aramaeans (3), yellow, Assyrian

- **Goal** (shown): Hold the far side of the river and come over it.
- **Does** (shown): Towns behind walls, five Axemen, a Siege Workshop, a Dock and two transports.
- **Does** (described, Full guide): Sends transports full of soldiers over the river. They are the main danger. When you destroy a Dock, it builds another, often in a new place.
- **You** (shown): Enemies come from all sides, so walls and towers come first. Look for the help that Assyria sent, in the desert and on the river.
- **Settings** (assumed): first attack minute 15; size 1 to 3 warships, and a transport with up to 5 soldiers and a Stone Thrower; target your Docks and ships, and your town from the shore; never without its warships beside the transport. The owner, 2026-12-29: "yellow overbuilds navy, en sends empty transports". It owns [no more warships than it has a use for](../README.md#no-more-warships-than-they-use), and [its transport waits for its soldiers](../README.md#transports-leave-with-soldiers).

**Watch in the original:** when the first transports of yellow land, and how many soldiers they bring.

## 5. Open doubts and known faults

- **This mission needs a landing**, because yellow has no other way to you. Our orders to transports landed nobody in earlier tests ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)). The build has a landing all the same, which no run in the game has shown yet. See [the list](../README.md#landings).
- A player did not find the help from Assyria. The guide found Chariots and Catapults in the far eastern corner, and won half the mission with them.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it.
- **When something joins you**, a message in the middle of the screen says so: "Soldiers have joined you", "A Heavy Transport has joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
