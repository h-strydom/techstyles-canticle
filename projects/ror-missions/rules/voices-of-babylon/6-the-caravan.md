# The Caravan

[Voices of Babylon](../README.md), mission 6.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: c222c0815e5e4634 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Babylonians (1) | blue | Babylonian | Bronze Age | 50 (ours 200) | 700, 200, 800, 0 |
| Elamites (2) | red | Assyrian | Bronze Age | 50 (ours 200) | 0, 0, 0, 0 |
| Elamites (3) | yellow | Assyrian | Bronze Age | 50 (ours 200) | 0, 0, 0, 0 |
| Elamites (4) | brown (here purple) | Persian | Bronze Age | 50 (ours 200) | 0, 0, 0, 0 |
| Elamites (5) | orange | Persian | Iron Age | 50 (ours 200) | 0, 0, 0, 0 |
| Babylonians (6) | green | Babylonian | Iron Age | 50 (ours 200) | 0, 0, 0, 0 |

- You: enemy of Elamites (2), Elamites (3), Elamites (4), Elamites (5); ally of Babylonians (6)
- Elamites (2): ally of Elamites (3), Elamites (4), Elamites (5), Babylonians (6)
- Elamites (3): ally of Elamites (4), Elamites (5), Babylonians (6)
- Elamites (4): ally of Elamites (5), Babylonians (6)
- Elamites (5): ally of Babylonians (6)
- Win together with their allies: Elamites (2), Elamites (3), Elamites (4), Elamites (5)

On the map for **You**, Babylonians (1):

- (10, 108): 8 Composite Bowman, 2 Priest, 2 Scythe Chariot

On the map for Elamites (2):

- (19, 76): 9 Short Swordsman, 8 House, 4 Slinger, Archery Range, Barracks, Siege Workshop, Storage Pit
- 7 pieces of Small Wall, (18, 64) to (21, 67)

On the map for Elamites (3):

- (19, 35): 11 Broad Swordsman, 3 Chariot, 3 House, 3 Sentry Tower, 2 Priest, Archery Range, Stable, Temple
- (2, 46): 3 Broad Swordsman
- (1, 36): 2 Broad Swordsman
- 63 pieces of Medium Wall, (12, 21) to (25, 44)

On the map for Elamites (4):

- (82, 95): 14 House, 6 Improved Bowman, 4 Sentry Tower, 3 Fishing Boat, 2 Archery Range, 2 Elephant Archer, Dock, Stone Thrower
- (63, 100): 2 Improved Bowman, Stone Thrower
- 104 pieces of Small Wall, (72, 77) to (95, 107)

On the map for Elamites (5):

- (103, 14): 12 House, 2 Elephant Archer, 2 Guard Tower, 2 Stable, 2 War Elephant, Ballista
- (86, 33): 2 War Elephant, Ballista, Elephant Archer, Guard Tower
- (40, 25): Ballista, Elephant Archer, Guard Tower, War Elephant
- (60, 25): Ballista, Elephant Archer, Guard Tower, War Elephant
- (104, 80): 2 War Elephant, Guard Tower
- (70, 24): 3 War Elephant
- (52, 47): Ballista, War Elephant
- (66, 58): 2 Elephant Archer
- (51, 5): Ballista, Guard Tower
- (116, 46): Guard Tower, Siege Workshop
- spread out, (70, 44) to (107, 49): 3 Guard Tower
- 58 pieces of Fortified Wall, (90, 0) to (119, 48)

On the map for Babylonians (6):

- (69, 8): 4 House, Temple

Gaia, meant for you and for no computer player:

- (14, 30): 3 House
- (20, 66): 2 Catapult
- (81, 105): Storage Pit
- (86, 86): Market
- (23, 27): Temple

Gaia, and owned by whoever captures it:

- (9, 109): Artifact

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Babylonians (1) | Bronze Age to Iron Age | nothing |
| Elamites (2) | Bronze Age to Iron Age | nothing |
| Elamites (3) | Bronze Age to Iron Age | nothing |
| Elamites (4) | Bronze Age to Iron Age | nothing |
| Elamites (5) | Iron Age | nothing |
| Babylonians (6) | Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- the Artifact at (9, 109) is brought into (71, 5) to (78, 11)

To defeat every enemy does not win by itself.

**You lose** when you are defeated, or when one of these reaches its goal:

- Elamites (2): the file asks for the destruction of 0 things of Babylonians (1), which may mean that nothing is left
- Elamites (3): the file asks for the destruction of 0 things of Babylonians (1), which may mean that nothing is left
- Elamites (4): the file asks for the destruction of 0 things of Babylonians (1), which may mean that nothing is left
- Elamites (5): the file asks for the destruction of 0 things of Babylonians (1), which may mean that nothing is left


Read from the original with the SHA-256 `6b5e23d29cf10a281c27f424752c1ada014ceaa317fbc176229b31d9bbdaefc2`.

<!-- End of the facts. The rest is written by hand. -->

### Won and lost otherwise than the file says

- You lose when you have no soldier and no villager left, also while buildings are yours. That is what the file means, and what the owner saw. In Return of Rome the buildings of the four camps would keep you in the game.

### Differences from the original

- **Four camps of nobody with a building** come to you, each as a whole, when something of yours comes within 4 tiles of anything in it. A trigger does it ([Gaia](../README.md#gaia)).

## 4. Intended behaviour

Status: proposed

### Elamites (2), red, Assyrian

- **Goal** (shown): Leave nothing of your caravan. All four have this victory.
- **Does** (shown): A camp of 13 soldiers on the first part of the road.
- **Does** (assumed): Guard.
- **Does** (described, Full guide and Campaign guide): Guards the two Catapults that become yours.
- **Settings** (assumed): first attack none; size one post; target who comes near; never leaves its part of the road.

### Elamites (3), yellow, Assyrian

- **Goal** (shown): Close the western road.
- **Does** (shown): A walled town with 11 swordsmen, three Chariots and two Priests, and five more swordsmen at the side.
- **Does** (assumed): Guard.
- **Settings** (assumed): first attack none; size one post; target who comes near; never leaves its part of the road.

### Elamites (4), brown (here purple), Persian

- **Goal** (shown): Close the eastern road.
- **Does** (shown): A walled town with Archers, Elephant Archers and Stone Throwers.
- **Does** (assumed): Guard.
- **Settings** (assumed): first attack none; size one post; target who comes near; never leaves its part of the road.

### Elamites (5), orange, Persian

- **Goal** (shown): Hold the mountains before the Temple.
- **Does** (shown): Many small posts of War Elephants, Elephant Archers and Ballistas, most with a tower.
- **Does** (assumed): Guard at every post, slow because of the elephants.
- **Does** (described, Wiki excerpt and Full guide): Two or three War Elephants block the only way to the Temple. A few Archers can lure them away.
- **You** (shown): Clear a path, then run with the Artifact as a last resort.
- **Settings** (assumed): first attack none; size one post; target who comes near; never two posts together.

### Babylonians (6), green, Babylonian

- **Goal** (shown): Own the Temple where the statue belongs. It is your ally.
- **Settings** (assumed): first attack none; size none; target none; never acts.

**Watch in the original:** whether an enemy can take the Artifact and carry it off, and how far a post follows you.

## 5. Open doubts and known faults

- The file marks players 3, 4 and 5 as persons and not as computers. In Return of Rome they must be computer players, or the mission waits for people.
- Your resources only pay for technologies and healing. You own no building at the start.
- The file asks each opponent to destroy 0 things of kind 0 that are yours. It means that nothing of yours is left: the owner lost when he had no unit any more. The loss of the Artifact alone is no defeat in the file.
- A trigger counts your civilians, soldiers and Priests.
- **Since 2026-12-27 the town that you find looks like your own**, in architecture and age: its buildings are made anew as yours, and the chat names each one. Walls keep the look of nobody ([Gaia](../README.md#gaia)). Not seen in this mission.
- **Seen in the game on 2026-12-27:** the defeat.
- **When something joins you**, a message in the middle of the screen says so: "A village has joined you", "A Storage Pit has joined you", "A Market has joined you", "A Temple has joined you", "Catapults have joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
