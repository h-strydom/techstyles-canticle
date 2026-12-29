# The Tigiris Valley

[Voices of Babylon](../README.md), mission 2.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 0c613af84c1822a7 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Babylonians (1) | blue | Babylonian | Tool Age | 50 (ours 200) | 500, 750, 400, 250 |
| Elba Raiders (2) | red | Persian | Stone Age | 50 (ours 200) | 0, 0, 0, 0 |
| Mari Raiders (3) | yellow | Sumerian | Tool Age | 50 (ours 200) | 500, 500, 500, 500 |
| Elam Raiders (4) | brown (here purple) | Assyrian | Bronze Age | 50 (ours 200) | 500, 2000, 500, 500 |

- You: enemy of Elba Raiders (2), Mari Raiders (3), Elam Raiders (4)
- Elba Raiders (2): ally of Mari Raiders (3), Elam Raiders (4)
- Mari Raiders (3): ally of Elam Raiders (4)

On the map for **You**, Babylonians (1):

- (117, 32): 4 Bowman, 4 Villager, Scout

On the map for Elba Raiders (2):

- (52, 14): 20 Clubman
- (51, 40): Clubman

On the map for Mari Raiders (3):

- (51, 101): 5 House, 5 Villager, Barracks, Dock, Town Center, Watch Tower
- 11 pieces of Small Wall, (47, 98) to (55, 103)

On the map for Elam Raiders (4):

- (18, 67): 6 Axeman, 6 House, 5 Villager, 2 Archery Range, Barracks, Market, Stable, Storage Pit, Town Center
- (7, 98): Granary
- (1, 66): House
- 91 pieces of Small Wall, (0, 47) to (31, 85)

Gaia, meant for you and for no computer player:

- (100, 38): 6 House

Gaia, and owned by whoever captures it:

- (54, 38): Artifact
- (4, 69): Artifact

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Babylonians (1) | Tool Age to Bronze Age | nothing |
| Elba Raiders (2) | Stone Age to Bronze Age | nothing |
| Mari Raiders (3) | Tool Age to Bronze Age | nothing |
| Elam Raiders (4) | Bronze Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- the Artifact at (4, 69) is brought into (93, 0) to (119, 87)
- the Artifact at (54, 38) is brought into (93, 0) to (119, 88)
- hold the Artifact at (54, 38)
- hold the Artifact at (4, 69)

**You also win** when this is true: all enemies are defeated: Elba Raiders (2), Mari Raiders (3), Elam Raiders (4).

**You lose** when you are defeated.


Read from the original with the SHA-256 `b407036e174097b89cb7c75ed8973abd150d361735a50e7af4410b20ae784812`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **A camp of nobody with a building** comes to you as a whole, when something of yours comes within 4 tiles of anything in it. A trigger does it ([Gaia](../README.md#gaia)).
- **The build's choice:** Elam's ship goes to (29, 50) as soon as its Dock has built it, and 4 of its soldiers nearest to home never board.
- **Our landing knows one beach.** A script cannot search for one, so the soldiers always go ashore at the same place, north of where you start. In the original the computer may choose.

## 4. Intended behaviour

Status: proposed

### Elba Raiders (2), red, Persian

- **Goal** (shown): Hold the Artifact at (54, 38).
- **Does** (shown): 21 Clubmen, one of them beside the Artifact and 20 in one place further off. No town and no resources.
- **Does** (assumed): Guard. The 20 come when the Artifact is taken.
- **Settings** (assumed): first attack none, but all of them go when you take the Artifact at (54, 38); size all of them; target who holds it; never crosses the river.

### Mari Raiders (3), yellow, Sumerian

- **Goal** (assumed): Hold the river below the treasures.
- **Does** (shown): A small town with a Dock and five villagers.
- **Does** (assumed): General opponent that builds ships.
- **Does** (described, Full guide): Builds warships and transports from its Dock, and has Chariot Archers and Priests.
- **Does** (described, Forum): In AoE1 DE it hardly attacks. In 1997 it did.
- **Does** (assumed): Its army does not get better with time, because it hardly attacks.
- **You** (shown): Most of the fight is on the river, so build a navy.
- **Settings** (assumed): first attack minute 12; size 2 to 6 ships, and a transport with up to 4 soldiers from minute 22; target your Docks and ships; never leaves its Dock without a ship.

### Elam Raiders (4), brown (here purple), Assyrian

- **Goal** (shown): Hold the Artifact at (4, 69) in its town.
- **Does** (shown): The strongest of the three, one age ahead of you, behind a long wall.
- **Does** (assumed): General opponent.
- **Does** (described, Forum): Weak in AoE1 DE, although it starts one age ahead.
- **Does** (assumed): Our build does not treat it as weak, though the Forum does: it is the strongest of the three, has a town of its own and lands soldiers on your coast.
- **Does** (described, Campaign guide): Leaves its town to attack towers that you build on its coast.
- **Settings** (assumed): first attack minute 15, by ship; size one transport of up to 5 soldiers; target your town; never leaves the Artifact without a guard.

**Watch in the original:** whether an opponent carries an Artifact up the river. The objectives warn of it.

## 5. Open doubts and known faults

- The two target areas differ by one row. That is a slip of the file, and we keep it.
- The title has a spelling mistake in the file. We keep the name of the file here, and the player's title is a matter for the texts.
- One guide says that Mari and Elam build transports, and a player says that hardly anybody attacks. So a landing is possible, and not the heart of the mission. See [the list](../README.md#landings).
- Water lies between you and all three, so whoever attacks you on foot must come by ship. A guide tells of Elam leaving its town against towers on its coast: its soldiers do that by themselves when the towers are near.
- The file has no Dock for Elam, so their script builds one. It first failed in [the suite](../../tries.md), and a later test on 2026-12-27 showed why: a computer player builds a Dock only on a beach that somebody of his has seen. Elam starts beside one. In a mission it is not seen yet.
- Mari and Elam build a lost Barracks again, and Elam also a lost Archery Range, as a general opponent does.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it. No water of theirs lies nearer to your camp than 22 tiles, so they do not see the camp itself.
- **Since 2026-12-27 the town that you find looks like your own**, in architecture and age: its buildings are made anew as yours, and the chat names each one. Walls keep the look of nobody ([Gaia](../README.md#gaia)). Not seen in this mission.
- **When something joins you**, a message in the middle of the screen says so: "A village has joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
