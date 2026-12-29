# The Siege of Athens

[Glory of Greece](../README.md), mission 6.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 887d225d6c268673 -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Athens (1) | blue | Greek | after the Iron Age | 50 (ours 200) | 480, 400, 50, 100 |
| Spartan Army (2) | red | Greek | after the Iron Age | 50 (ours 200) | 0, 0, 0, 0 |
| Spartan Navy (3) | yellow | Greek | after the Iron Age | 50 (ours 200) | 0, 1500, 0, 0 |
| Theban Army (4) | brown (here purple) | Greek | after the Iron Age | 50 (ours 200) | 0, 0, 0, 0 |

- You: enemy of Spartan Army (2), Spartan Navy (3)
- Spartan Army (2): ally of Spartan Navy (3), Theban Army (4)
- Spartan Navy (3): ally of Theban Army (4)
- **Not the same both ways:** You see Theban Army (4) as enemy, and Theban Army (4) sees you as neutral

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| Theban Army (4) | **You**, Athens (1) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |

On the map for **You**, Athens (1):

- (76, 47): 40 House, 13 Villager, 10 Farm, 10 Phalanx, 5 Bowman, 4 Guard Tower, 4 Trireme, 3 Dock, Archery Range, Barracks, Cataphract, Fishing Boat, Government Center, Granary, Heavy Transport, Market, Priest, Stable, Temple, Town Center
- (31, 29): 2 House, Scout
- (36, 16): 2 House, Scout
- (35, 5): House, Scout
- (113, 95): Trireme
- (45, 6): House
- 125 pieces of Fortified Wall, (61, 30) to (96, 68)

On the map for Spartan Army (2):

- (22, 14): 16 Phalanx, 8 Bowman, Invisible Demon, Scout
- (20, 38): 12 Phalanx, Scout
- (4, 33): 9 Phalanx, 2 Catapult
- (1, 2): 7 Phalanx

On the map for Spartan Navy (3):

- (7, 142): 8 House, 3 Ballista, 3 Guard Tower, 2 Dock, 2 Trireme, Market, Siege Workshop, Town Center
- (53, 69): Trireme
- 49 pieces of Medium Wall, (0, 132) to (33, 143)

On the map for Theban Army (4):

- (8, 20): 19 Heavy Cavalry, 12 Centurion, 4 Ballista, 4 Composite Bowman, 2 Catapult

Gaia, and owned by whoever captures it:

- (10, 17): 4 Artifact

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Athens (1) | Iron Age, with all its technologies | nothing |
| Spartan Army (2) | Iron Age, with all its technologies | nothing |
| Spartan Navy (3) | Iron Age, with all its technologies | nothing |
| Theban Army (4) | Iron Age, with all its technologies | nothing |

No counterpart in Return of Rome:

- The Invisible Demon, whose use is not known: left out

## 3. Victory and defeat

**You win** when all of this is true:

- hold the Artifact at (3, 20)
- hold the Artifact at (6, 19)
- hold the Artifact at (10, 17)
- hold the Artifact at (13, 16)

**You also win** when this is true: all enemies are defeated: Spartan Army (2), Spartan Navy (3), Theban Army (4).

**You lose** when you are defeated.


Read from the original with the SHA-256 `f49e23706a5ee2713af401470aa6227f75d35ea9d3e91ceaa4c8659a17ee75a3`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- The Invisible Demon of the Spartan Army is left out. Return of Rome has nothing like it.
- You see the Thebans as an enemy, and they see you as neutral. Here you are enemies both ways from the start, because neutral soldiers fought on sight in [a rehearsal](../../tries.md#what-the-rehearsal-showed) of Return of Rome. They guard their camp and go only a little way from it. For a while they were your ally, and the owner took that out on 2026-12-27: "theban army is also your ally, which shouldn't happen".

## 4. Intended behaviour

Status: proposed

### Spartan Army (2), red, Greek

- **Goal** (shown): Take Athens. Its supplies, the four Artifacts, stand in its camp.
- **Does** (shown): 44 Phalanxes in four groups with a few Bowmen and Catapults, and nothing to train more.
- **Does** (shown): Marches on the city at once. Villagers outside the walls are in danger from the first minute.
- **Does** (described, Campaign guide): Charges to the last man. Then there is a pause, until a second army does the same.
- **Does** (described, Full guide): Trains nobody new. That goes for all three opponents, so each fight makes them weaker for good. The build differs for the Spartan Navy, whose buildings bring it wood for new warships (section 5).
- **You** (shown): Bring your villagers inside, and keep the walls whole.
- **Settings** (assumed): first attack minute 1; size all 54, on every level; target your fields north of the wall, and from minute 4:30 the city; never stops before all have fallen.

### Spartan Navy (3), yellow, Greek

- **Goal** (shown): Cut Athens off from the sea.
- **Does** (shown): Has a town with two Docks, three Triremes and wood for more, but no villager and no other resource.
- **You** (shown): Your villagers must reach the islands for resources.
- **Settings** (assumed): first attack minute 5; size 1 to 3 ships; target your Docks and transports; never lands soldiers.

### Theban Army (4), brown (here purple), Greek

- **Goal** (shown): Guard the camp with the supplies.
- **Does** (shown): 35 riders, Centurions and Archers with siege weapons stand right among the Artifacts.
- **Does** (assumed): Guard. It takes no part in the siege as long as you leave it alone.
- **Settings** (assumed): first attack none; size all; target who attacks it or takes an Artifact; never marches to Athens.

**Watch in the original:** when each Spartan group moves, and whether the second wave are Thebans.

## 5. Open doubts and known faults

- All players have every technology from the start.
- An Artifact changes hands when somebody comes near. You must hold all four in the same moment. The file says so, and the owner confirmed it from play.
- What the Invisible Demon of the Spartan Army does in the original is not known. We guess that it is a helper that nobody sees.
- A player tells of a second army that charges after a pause. That can be the later Spartan groups or the Thebans. We leave the Thebans as guards until somebody has seen it.
- The owner on 2026-12-27: "the spartans should attack with all they have forcing you away, but they idle". Why they stood idle is not known. Their goal was a tile under the Government Center, but the Libyans of Religion had one like that and attacked. Their script was to send 7 to 16 of them at a time. Triggers send them now, and the script leads as many as one group can hold beside that. The way into the city is the gap in the wall at (81, 29), and the order comes again every minute. Nobody has seen it in the game yet.
- Two guides say that Athens cannot be held, and move the villagers to the islands in the east. A player held it with walls and ships. Nothing in the file asks for the city.
- The Spartan Navy trains Triremes: its script asks for the Scout Ship, and the Dock builds what the technologies made of it. By its own id no Trireme came. Both are seen in a test, and so is that the nearest soldiers leave first ([tries 28 and 29](../../tries.md#what-the-tests-answer)).
- The Thebans have no script. Whether they take the Artifacts for themselves, standing beside them, nobody has seen.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it.
- **Resources from buildings** (our choice, [the rule](../README.md#resources-from-buildings)): the Spartan Navy get 54 wood a minute on Moderate from their 16 standing buildings, 27 wood on Standard and 90 wood on Hard. Each building that falls takes its share with it.
