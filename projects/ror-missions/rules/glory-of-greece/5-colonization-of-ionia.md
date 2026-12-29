# Colonization of Ionia

[Glory of Greece](../README.md), mission 5.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 07bff6249acedf6f -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Athenian Settlers (1) | blue | Greek | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Luwians (2) | red | Hittite | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 (ours 300, 450, 0, 100) |
| Aegean Pirates (3) | yellow | Greek | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 (ours 400, 350, 0, 100) |
| Athens (4) | brown (here purple) | Greek | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |

- You: enemy of Luwians (2), Aegean Pirates (3); ally of Athens (4)
- Luwians (2): ally of Aegean Pirates (3); enemy of Athens (4)
- Aegean Pirates (3): enemy of Athens (4)

On the map for **You**, Athenian Settlers (1):

- (36, 32): 5 Short Swordsman, 4 House, 3 Scout Ship, 3 Villager, Barracks, Dock, Granary, Light Transport, Storage Pit, Town Center, Trade Boat

On the map for Luwians (2):

- (106, 99): 32 House, 4 Dock, 4 Stable, 3 Guard Tower, 2 Archery Range, 2 Government Center, 2 Market, Temple
- (128, 138): 6 House, 2 Guard Tower, Archery Range, Barracks, Government Center, Market, Siege Workshop, Stable
- (100, 76): Dock, Guard Tower
- (78, 94): Guard Tower
- (124, 111): Town Center
- (110, 123): Guard Tower

On the map for Aegean Pirates (3):

- (134, 28): 8 House, 3 Short Swordsman, 2 Dock, 2 Scout Ship, Barracks, Light Transport, Town Center
- (88, 27): 4 House, 2 Short Swordsman, Barracks, Dock, Watch Tower
- (35, 120): 4 House, Dock, Short Swordsman, Watch Tower
- (32, 85): 4 House, Barracks, Dock, Short Swordsman

On the map for Athens (4):

- (8, 19): 8 House, 3 Hoplite, 2 Dock, 2 Trade Workshop, Government Center, Granary, Market, Storage Pit, Temple, Town Center
- 44 pieces of Medium Wall, (0, 12) to (17, 28)

Gaia, meant for you and for no computer player:

- (8, 111): House, Priest

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Athenian Settlers (1) | Bronze Age to Iron Age | nothing |
| Luwians (2) | Bronze Age to Iron Age | nothing |
| Aegean Pirates (3) | Bronze Age to Iron Age | nothing |
| Athens (4) | Bronze Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- the Government Center of Luwians (2) at (134, 130) is destroyed
- the Government Center of Luwians (2) at (98, 120) is destroyed
- the Government Center of Luwians (2) at (130, 83) is destroyed

**You also win** when this is true: all enemies are defeated: Luwians (2), Aegean Pirates (3).

**You lose** when you are defeated.


Read from the original with the SHA-256 `6f5f84ecd2459ecc07ebdd50c7447ed54185df8e5da018cfa479624393dfdfd5`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **The Aegean Pirates get 200 food at the start**, by a trigger. Their own 200 pays for four villagers, and no berries grow near their town. With the gift they can train eight more beside those that they now start with.
- **Both start stronger.** The owner, 2026-12-28: "We should start them with a stronger economy it takes them 15min to get a semi okay one going", and of the Luwians "Attacks are small, give them a stronger starting economy." Each has 8 villagers, a Storage Pit, a Granary and 3 Farms more in his town, and a trigger gives wood: 150 to the pirates, 250 to the Luwians, who also get 100 food. All of it is added on free ground, and nothing of the original moves.
- **The House and the Priest of nobody** come to you when something of yours comes within 4 tiles. A trigger does it ([Gaia](../README.md#gaia)).

## 4. Intended behaviour

Status: proposed

### Luwians (2), red, Hittite

- **Goal** (shown): Keep their three Government Centers in Ionia.
- **Does** (shown): Large and spread out, but without a villager and without a soldier on the map. The objectives call them too weak to resist you, and warn that they may raid Greece.
- **Does** (assumed): Trains with its first resources, and defends the three centres.
- **Does** (described, Full guide): Lands soldiers in your camp, as long as you do not rule the sea.
- **Does** (described, Wiki excerpt): Has a huge town and very few soldiers at the start.
- **You** (shown): Be quick, and land with a strong navy.
- **Settings** (assumed): first attack minute 15; size 2 to 5 ships (1 to 3 on Easy, 3 to 7 on Hard), and 5 Short Swordsmen on each voyage from minute 18; target your Docks and ships, later your camp; never leaves all three centres empty. They train villagers from their Town Center at (124, 111) with what they start with, and gather what grows and lies around it.

### Aegean Pirates (3), yellow, Greek

- **Goal** (shown): Hold the islands and what grows on them.
- **Does** (shown): Four island camps, two Scout Ships and one transport. It has no villager.
- **Does** (assumed): Its ships attack whoever passes.
- **Does** (described, Wiki excerpt): A few Short Swordsmen and a Watch Tower guard most of its camps.
- **Does** (described, Full guide): Builds War Galleys from its Docks, and none when they are gone.
- **You** (shown): Take the islands for their resources.
- **Settings** (assumed): first attack minute 8; size 2 to 6 ships; target your fishing and trade boats; never the walls of Athens. They train villagers from their Town Center at (134, 28) and fishing boats from their Docks. A lost Dock is not built again.

### Athens (4), brown (here purple), Greek

- **Goal** (shown): Trade with you. It is your ally.
- **Does** (shown): Sits behind its wall with two Docks and three Hoplites.
- **Does** (assumed): Defends itself, and does not go to war with you.
- **Settings** (assumed): first attack none; size none; target none; never leaves its city.

**Watch in the original:** whether the Luwians land soldiers, when, and how many, and whether the Luwians or the pirates train villagers.

## 5. Open doubts and known faults

- **The owner played it on 2026-12-27**: "In the greek missions with the yellow aegean pirates they don't build a base even though they have one, so they flounder, red also never attacks, maybe 1 boat." Since then both have a town. In the original they have no villager, so this is our choice and not the original's.
- The Luwians land from a Light Transport, which holds 5, so a landing is no larger than before. How hard the two are is not seen in the game.
- The pirates sail Scout Ships all the time. The War Galleys that a guide tells of need upgrades, and they have none yet.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it.
- **Since 2026-12-27 the town that you find looks like your own**, in architecture and age: its buildings are made anew as yours, and the chat names each one. Walls keep the look of nobody ([Gaia](../README.md#gaia)). Not seen in this mission.
- **When something joins you**, a message in the middle of the screen says so: "A House and a Priest have joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
