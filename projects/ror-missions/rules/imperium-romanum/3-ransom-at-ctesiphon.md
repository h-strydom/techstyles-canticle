# Ransom at Ctesiphon

[Imperium Romanum](../README.md), mission 3.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 515cd90671585a0e -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Roman Expeditionary Force (1) | blue | Roman | Iron Age | 50 (ours 200) | 200, 200, 0, 300 |
| Parthian Brigands (2) | red | Persian | Iron Age | 50 (ours 200) | 200, 200, 0, 150 |
| Palmyran Bandits (3) | yellow | Palmyran | Iron Age | 50 (ours 200) | 200, 200, 0, 150 |
| Persian Raiders (4) | brown (here purple) | Persian | after the Iron Age | 50 (ours 200) | 200, 200, 0, 150 |
| Sasanian Empire (5) | orange | Persian | after the Iron Age | 50 (ours 200) | 0, 0, 0, 0 |

- You: enemy of Parthian Brigands (2), Palmyran Bandits (3), Persian Raiders (4); ally of Sasanian Empire (5)
- Parthian Brigands (2): ally of Palmyran Bandits (3), Persian Raiders (4), Sasanian Empire (5)
- Palmyran Bandits (3): ally of Persian Raiders (4), Sasanian Empire (5)
- Persian Raiders (4): ally of Sasanian Empire (5)

On the map for **You**, Roman Expeditionary Force (1):

- (15, 4): 6 Legion, 2 Improved Bowman, Catapult
- (84, 68): 4 Bowman, 2 Scout

On the map for Parthian Brigands (2):

- (138, 14): 6 House, 5 Guard Tower, 3 Villager, 2 Ballista Tower, Archery Range, Stable, Storage Pit, Town Center
- (80, 68): 4 Cavalry, 3 Horse Archer
- (101, 16): Granary, Villager
- (68, 10): 2 Stable
- (103, 32): Guard Tower
- (124, 25): Guard Tower
- 96 pieces of Fortified Wall, (87, 0) to (143, 31)

On the map for Palmyran Bandits (3):

- (46, 81): 8 House, 7 Guard Tower, 3 Villager, Storage Pit, Town Center
- (49, 106): 5 Fishing Boat, 2 Dock, Catapult Trireme
- (35, 114): 2 Trireme
- (48, 116): Trireme
- (71, 64): Guard Tower
- (62, 67): Guard Tower
- 61 pieces of Medium Wall, (36, 65) to (71, 89)

On the map for Persian Raiders (4):

- (36, 23): 3 Ballista Tower, 3 Horse Archer, Helepolis
- (124, 58): 7 Heavy Cavalry
- (121, 119): 6 Composite Bowman
- (88, 134): 5 Composite Bowman
- (96, 98): 3 Composite Bowman
- 14 pieces of Fortified Wall, (25, 31) to (29, 34)
- 9 pieces of Small Wall, (93, 96) to (101, 96)

On the map for Sasanian Empire (5):

- (131, 134): 39 House, 8 Ballista Tower, Archery Range, Barracks, Stable, Storage Pit, Temple
- (143, 51): 2 Guard Tower
- (138, 118): Wonder
- 291 pieces of Fortified Wall, (12, 6) to (143, 143)
- 15 pieces of Medium Wall, (139, 49) to (143, 55)

Gaia, meant for you and for no computer player:

- (20, 70): 3 House, 3 Villager
- (1, 32): Granary

Gaia, and owned by whoever captures it:

- (84, 69): Artifact
- (140, 2): Artifact
- (27, 32): Artifact

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Roman Expeditionary Force (1) | Iron Age | nothing |
| Parthian Brigands (2) | Iron Age | nothing |
| Palmyran Bandits (3) | Iron Age | nothing |
| Persian Raiders (4) | Iron Age, with all its technologies | nothing |
| Sasanian Empire (5) | Iron Age, with all its technologies | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- the Stable of Parthian Brigands (2) at (68, 10) is destroyed
- the Stable of Parthian Brigands (2) at (67, 18) is destroyed
- the Artifact at (84, 69) is brought into (132, 109) to (143, 123)
- the Artifact at (27, 32) is brought into (132, 112) to (142, 123)
- the Artifact at (140, 2) is brought into (132, 109) to (143, 123)
- the Stable of Parthian Brigands (2) at (140, 22) is destroyed

**You also win** when this is true: all enemies are defeated: Parthian Brigands (2), Palmyran Bandits (3), Persian Raiders (4).

**You lose** when you are defeated.


Read from the original with the SHA-256 `e6351ea1361f238d23233d7e8003a275eeff4214a9baf7ddfd1e4597d61ceb1d`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **Two camps of nobody with a building** come to you, each as a whole, when something of yours comes within 4 tiles of anything in it. A trigger does it ([Gaia](../README.md#gaia)).

## 4. Intended behaviour

Status: proposed

### Parthian Brigands (2), red, Persian

- **Goal** (shown): Keep the stolen gold: the Artifact at (140, 2).
- **Does** (shown): Owns the three Stables that you must destroy, a walled town, and seven riders at the Artifact at (84, 69).
- **Does** (shown): Plans a surprise attack, because it knows that you come.
- **Does** (assumed): General opponent that always goes for riders.
- **Does** (described, Campaign guide and Full guide): Makes its great attack early, together with the Palmyrans. The minute differs from game to game. After it nothing as large comes.
- **Settings** (assumed): first attack minute 6; size 4 to 10; target your first camp; never without riders.

### Palmyran Bandits (3), yellow, Palmyran

- **Goal** (shown): Live off the roads through the mountains.
- **Does** (shown): A walled town with seven Guard Towers and three villagers, and ships on the water behind it.
- **Does** (assumed): General opponent.
- **Does** (described, Campaign guide): Destroys the three houses in the east early on.
- **Settings** (assumed): first attack minute 7; size 4 to 10; target your houses in the east, then your camp; never the riders' road of its allies.

### Persian Raiders (4), brown (here purple), Persian

- **Goal** (shown): Take the tribute. They guard the Artifact at (27, 32) and wait on the road to the city.
- **Does** (shown): Five groups of 3 to 7 soldiers, and a little stock that nothing can use, because they have no building.
- **Does** (assumed): Guard.
- **Does** (described, Wiki excerpt and Full guide): Takes the first Artifact from your men at the start, and tries to win back an Artifact that you carry.
- **Settings** (assumed): first attack none; size one group; target who carries an Artifact; never two groups together, until you have one.

### Sasanian Empire (5), orange, Persian

- **Goal** (shown): Receive the ransom at the foot of its Wonder. It is your ally.
- **Does** (shown): May take your tribute when it comes near. The hints warn you even of your allies.
- **Does** (assumed): Stands still. An Artifact simply changes hands to who is near.
- **Settings** (assumed): first attack none; size none; target none; never attacks you.

**Watch in the original:** when the great attack comes, and from where.

## 5. Open doubts and known faults

- The objectives speak of Palmyran and Parthian Stables. In the file all three belong to the Parthians.
- The last goal lies among the towers and houses of an ally. Does the condition see an Artifact that the ally then holds?
- **The build's choice:** as soon as you hold one of the three Artifacts, all the Raiders go after it.
- **Not built:** one great attack with nothing as large after it. The Parthian waves grow as all others do.
- **Since 2026-12-27 the town that you find looks like your own**, in architecture and age: its buildings are made anew as yours, and the chat names each one. Walls keep the look of nobody ([Gaia](../README.md#gaia)). Not seen in this mission.
- The Palmyran Bandits build a Market, so that they can farm.
- The Palmyran Bandits can build a farm once as many villagers live as are wanted on the level, where that is under 8. Before, a farm took 8 villagers, so on some levels there was none.
- **At second 0** (computed from the places in the file, not seen in the game): your four Bowmen and two Scouts at (84, 71) stand 2 tiles from riders of the Brigands, who are far stronger. The first attack of minute 6 is that of their town. The mission says that the enemy plans a surprise attack. We leave the places as the file has them.
- **When something joins you**, a message in the middle of the screen says so: "A village has joined you", "A Granary has joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
- **You see what your ally sees only after you research Writing** at a Government Center, which villagers who join you can build ([the rule](../README.md#an-allys-sight)). Writing is off in your options and on again by a trigger.
