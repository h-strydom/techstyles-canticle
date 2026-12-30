# Capture

[Yamato, Empire of the Rising Sun](../README.md), mission 3.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 3e91c1704cb3d628 -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Queen Himiko (1) | blue | Yamato | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |
| Villagers (2) | red | Shang | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Izumo (3) | yellow | Shang | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Izumo (4) | brown (here purple) | Shang | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |

- You: ally of Villagers (2); enemy of Izumo (3), Izumo (4)
- Villagers (2): ally of Izumo (3), Izumo (4)
- Izumo (3): ally of Izumo (4)

On the map for **You**, Queen Himiko (1):

- (93, 87): 6 House, Temple
- (10, 11): 2 Priest, Trade Workshop
- 22 pieces of Medium Wall, (89, 81) to (95, 94)

On the map for Villagers (2):

- (48, 37): 26 House, Granary, Storage Pit
- (22, 17): 8 House, 4 Farm, Granary
- (62, 87): 6 House, Granary, Storage Pit
- (11, 87): 4 House
- (78, 59): 3 House
- (54, 15): House
- 5 pieces of Small Wall, (17, 24) to (82, 90)

On the map for Izumo (3):

- (59, 79): 3 Bowman, 2 Axeman, 2 Scout
- (74, 64): 3 Axeman, 2 Slinger
- (31, 43): 2 Axeman, 2 Slinger
- (58, 45): 2 Axeman, 2 Bowman
- (80, 45): 3 Axeman
- (6, 86): 2 Axeman, Scout
- (69, 25): 2 Slinger
- (17, 23): 2 Axeman
- (51, 15): 2 Bowman
- (50, 31): 2 Slinger
- (71, 89): 2 Chariot

On the map for Izumo (4):

- (77, 62): Barracks
- (72, 23): Barracks
- (34, 47): Barracks
- (10, 90): Barracks

Gaia, meant for you and for no computer player:

- (85, 6): Heavy Transport, House, Priest
- (6, 58): House, Priest
- (39, 0): Scout
- (77, 91): Heavy Transport
- (35, 64): Heavy Transport
- (59, 16): Light Transport

Gaia, and owned by whoever captures it:

- (81, 46): War Chest

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Queen Himiko (1) | Iron Age | nothing |
| Villagers (2) | Bronze Age to Iron Age | nothing |
| Izumo (3) | Bronze Age to Iron Age | nothing |
| Izumo (4) | Bronze Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- the Barracks of Izumo (4) at (77, 62) is destroyed
- the Barracks of Izumo (4) at (10, 90) is destroyed
- the Barracks of Izumo (4) at (34, 47) is destroyed
- the Barracks of Izumo (4) at (72, 23) is destroyed
- the War Chest at (81, 46) is brought to the Temple at (93, 87)

**You also win** when this is true: all enemies are defeated: Izumo (3), Izumo (4).

**You lose** when you are defeated.


Read from the original with the SHA-256 `3dc04daa9f56a5f2aed871f0806c3e9f20baca8f54f6bd712f1bbec127ca19bd`.

<!-- End of the facts. The rest is written by hand. -->

### Won and lost otherwise than the file says

- **To defeat all enemies does not win.** You can never build here (the owner, 2026-12-29, [the rule](../README.md#comfort)). The file counts it.

### Differences from the original

- **Your Temple trains and researches nothing** (the owner, 2026-12-30). The Priest is off for you, in your options and by a trigger ([kept_off.py](../../src/ror_missions/kept_off.py)): a single unit, which [decision 0016](../../../../standards/decisions/0016-limits-work-at-the-trunk.md) allows only with a reason, and this is it. The nine technologies of the Temple are off too. Each costs gold, you start with none and can gather none here, so they were only buttons. Your two Priests and those that join you stay. Not seen in the game.
- **You and your ally share no sight**, in both directions, although you are allies (the owner, 2026-12-30). A trigger at the start says so ([unshared.py](../../src/ror_missions/unshared.py)). In Return of Rome only Writing should share sight, and neither of you can research it here. Whether the trigger holds must be seen ([try 118](../../tries.md)).
- **Three Villagers live in the big village of your ally**, at (45.5, 36.5), (49.5, 35.5) and (46.5, 38.5). This is an exception to tile for tile: the file gives Villagers (2) only houses, farms and stores, and Return of Rome counts such a player out in the first second ([F-0016](../../../../research/findings/F-0016-houses-and-walls-do-not-keep-a-player.md), seen here on 2026-12-28). They gather, build and defend nothing ([idle.per](../../src/ror_missions/scripts/idle.per)). Nothing is known to harm them: the Izumo are their allies, your Priests convert no ally, you cannot end your alliance, and nobody here has a weapon that hits around its target. So there is no rule for their death. Should they all die, the game would count Villagers (2) out as before, and no goal asks for them.
- **Two camps of nobody with a building** come to you, each as a whole, when something of yours comes within 4 tiles of anything in it. A trigger does it ([Gaia](../README.md#gaia)).
- **The Heavy Transport at (77, 91) and the Light Transport at (59, 16) come by a trigger too**, when something of yours is within 4 tiles (our choice). A guard of the Izumo stands 7 tiles from the Light Transport, and the game does not surely give a thing of nobody to you where a computer player is as near.
- **Without a Transport** ([the rule](../README.md#losing-something-that-you-need)): the mission is lost when all four of Gaia are gone and the War Chest has not reached the island of your Temple. When it has, the message says only that no Transport is left, also if nobody of yours can reach the Barracks any more.

## 4. Intended behaviour

Status: proposed

### Villagers (2), red, Shang

- **Goal** (shown): Live. They are peaceful villages, allied with you and with the Izumo.
- **Does** (shown): Owns only houses, farms and stores.
- **Does** (assumed): Three Villagers stand in the big village and do no work (our choice).
- **Settings** (assumed): first attack none; size none; target none; never acts.

### Izumo (3), yellow, Shang

- **Goal** (shown): Hold the villages and the four Barracks.
- **Does** (shown): 11 small groups of 2 to 7 soldiers. Each stands alone.
- **Does** (assumed): Guard.
- **Does** (described, Wiki excerpt): The largest group, with all the Chariots, guards the eastern Barracks. The first Axemen walk on after a moment, so convert them at once.
- **You** (shown): Two Priests can take a group one by one. Chariots are hard to convert, so send converted soldiers against them.
- **Settings** (assumed): first attack none; size none, all stand guard; target who comes near; never marches.

### Izumo (4), brown (here purple), Shang

- **Goal** (shown): Own the four Barracks that you must destroy.
- **Does** (assumed): Nothing. It has no House and no Town Center, so it has room for no new unit, whatever food it has.
- **Settings** (assumed): first attack none; size none; target none; never trains.

**Watch in the original:** whether the Barracks train anybody, and whether groups help each other.

## 5. Open doubts and known faults

- The War Chest is Gaia at the start. Can the Izumo take it from you ([try 4](../../tries.md))?
- When both Priests are dead and nobody is converted, only the Temple and houses are left. The file calls that no defeat.
- **Since 2026-12-27 the town that you find looks like your own**, in architecture and age: its buildings are made anew as yours, and the chat names each one. Walls keep the look of nobody ([Gaia](../README.md#gaia)). Not seen in this mission.
- **When something joins you**, a message in the middle of the screen says so: "A House, a Heavy Transport and a Priest have joined you", "A House and a Priest have joined you", "A Scout has joined you", "A Heavy Transport has joined you" (2 groups), "A Light Transport has joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
- **Seen in the game on 2026-12-28:** it can be won and lost, without a script error.
