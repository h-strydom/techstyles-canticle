# The Great Hunt

[Voices of Babylon](../README.md), mission 5.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: f43ed60a63e0b996 -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Babylonians (1) | blue | Babylonian | Bronze Age | 50 (ours 200) | 500, 400, 500, 100 |
| Elamites (2) | red | Assyrian | Tool Age | 50 (ours 200) | 0, 0, 0, 0 |
| Elamites (3) | yellow | Persian | Iron Age | 50 (ours 200) | 0, 0, 0, 0 |
| Susa (4) | brown (here purple) | Persian | Iron Age | 50 (ours 200) | 0, 0, 0, 0 |

- You: neutral towards Elamites (2); enemy of Elamites (3), Susa (4)
- Elamites (2): ally of Elamites (3), Susa (4)
- Elamites (3): ally of Susa (4)

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| **You**, Babylonians (1) | Elamites (2) | neutral | ally | You can choose peace with them. Neutral soldiers fight on sight, so you are allies until war. |
| Elamites (2) | **You**, Babylonians (1) | neutral | ally | You can choose peace with them. Neutral soldiers fight on sight, so you are allies until war. |
| **You**, Babylonians (1) | Elamites (2) | neutral | enemy later | War begins in the mission, by a trigger. The original has none, because a neutral player is attacked as he is. |
| Elamites (2) | **You**, Babylonians (1) | neutral | enemy later | War begins in the mission, by a trigger. The original has none, because a neutral player is attacked as he is. |

On the map for **You**, Babylonians (1):

- (12, 4): 8 Composite Bowman

On the map for Elamites (2):

- (7, 103): 5 Axeman, 5 House, 3 Villager, Archery Range, Market, Storage Pit, Watch Tower
- (4, 33): 6 Axeman, 3 Bowman, 3 House, Barracks, Town Center
- (0, 76): 2 Bowman, House, Watch Tower
- (17, 74): 2 Bowman, 2 Watch Tower
- (7, 47): 2 House
- (11, 64): House
- 91 pieces of Small Wall, (0, 26) to (18, 117)

On the map for Elamites (3):

- (100, 123): 5 House, 3 Horse Archer, 3 Improved Bowman, 2 War Galley, Dock, Guard Tower, Market, Temple
- (69, 77): 3 Guard Tower, 3 Horse Archer, 3 House, 2 Broad Swordsman, Archery Range, Barracks, Elephant Archer
- (83, 106): 3 Improved Bowman, 2 Catapult, Siege Workshop
- (43, 33): 3 Broad Swordsman, Guard Tower, Horse Archer
- (36, 126): 2 Elephant Archer, 2 Sentry Tower
- (22, 137): 2 Elephant Archer, 2 Sentry Tower
- (47, 72): 2 Horse Archer, Guard Tower
- (81, 123): 3 House
- (49, 120): 2 Sentry Tower
- 58 pieces of Medium Wall, (63, 70) to (100, 130)

On the map for Susa (4):

- (124, 32): 13 House, 10 Improved Bowman, 6 Heavy Cavalry, 6 Heavy Horse Archer, 4 Catapult, 4 Guard Tower, 3 Ballista, Barracks, Government Center, Temple, Town Center, Trireme
- (105, 18): Trireme
- (104, 36): Trireme
- (118, 46): Trireme
- (138, 38): Trireme
- 59 pieces of Fortified Wall, (115, 0) to (143, 35)

Gaia, meant for you and for no computer player:

- (27, 84): 4 House, Temple
- (11, 127): 5 Cavalry
- (45, 7): 5 Villager
- (137, 140): 3 Heavy Transport, 2 Catapult Trireme
- (42, 93): 2 Stone Thrower, Priest

Gaia, and owned by whoever captures it:

- (143, 0): Artifact

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Babylonians (1) | Bronze Age to Iron Age | nothing |
| Elamites (2) | Tool Age to Iron Age | nothing |
| Elamites (3) | Iron Age | nothing |
| Susa (4) | Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- hold the Artifact at (143, 0)

**You also win** when this is true: all enemies are defeated: Elamites (3), Susa (4).

Whether Elamites (2), who are neutral to you, must fall as well is not known.

**You lose** when you are defeated.


Read from the original with the SHA-256 `f33e3405f5182e668cf81d7167d0770d2a38a52e99c6260ceb2559bba244f0fe`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- The first Elamites are neutral. Here you are allies, because neutral soldiers fought on sight in [a rehearsal](../../tries.md#what-the-rehearsal-showed) of Return of Rome. They go to war when you make them neutral or an enemy in the window for diplomacy. So a Priest whom you find can convert none of them before that.
- **A hint of ours** says how war begins: "To go to war with the Elamites, open Diplomacy and set them to Neutral or Enemy." The original does not have it.
- **A camp of nobody with a building** comes to you as a whole, when something of yours comes within 4 tiles of anything in it. A trigger does it ([Gaia](../README.md#gaia)).

## 4. Intended behaviour

Status: proposed

### Elamites (2), red, Assyrian

- **Goal** (shown): Hold the long valley that you walk through first.
- **Does** (shown): Four posts behind a wall, with three villagers, 18 soldiers and no resources.
- **Does** (assumed): Lets you pass as long as you do not fight.
- **Does** (described, Full guide): Never attacks your camp.
- **Settings** (assumed): first attack none; size one post; target who comes near; never starts a fight.

### Elamites (3), yellow, Persian

- **Goal** (shown): Block the road to Susa.
- **Does** (shown): Nine places with towers, horses and elephants. No villager.
- **Does** (assumed): Guard at every post.
- **Does** (described, Full guide): Never attacks your camp either. It comes when you settle right beside it.
- **You** (shown): Sometimes it is better to run past a post than to fight.
- **Settings** (assumed): first attack none; size one post; target who comes near; never follows far.

### Susa (4), brown (here purple), Persian

- **Goal** (shown): Keep the golden statue, the Artifact in the corner behind its walls.
- **Does** (shown): 29 soldiers and siege weapons, four towers and five Triremes around the city.
- **Does** (assumed): Guard. The ships attack what crosses the water.
- **Does** (described, Wiki excerpt): Between the shore and the Artifact stand Ballistas, Heavy Cavalry, Catapults and Guard Towers.
- **You** (shown): Gather allies on the way. From the shallows, Priests and Catapults can reach the defences.
- **Settings** (assumed): first attack none; size one post; target who comes near; never leaves the city.

**Watch in the original:** whether the first Elamites really let you pass.

## 5. Open doubts and known faults

- **Your flags belong to nobody here.** The view started at one of them, about 100 tiles from your eight soldiers, because the game takes the first thing of yours in the file. We assume that nothing is lost with it.
- Villagers, Cavalry, siege weapons, ships and a Priest are Gaia and join you. The Elamites must not kill or take them before.
- **Since 2026-12-27 the town that you find looks like your own**, in architecture and age: its buildings are made anew as yours, and the chat names each one. Walls keep the look of nobody ([Gaia](../README.md#gaia)). Not seen in this mission.
- **Seen in the game on 2026-12-27:** the camp of nobody came to us, with its five villagers.
- **When something joins you**, a message in the middle of the screen says so: "A camp has joined you", "Cavalry have joined you", "Villagers have joined you", "Ships have joined you", "Soldiers have joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
