# The Battle of Actium

[Imperium Romanum](../README.md), mission 1.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 0a89e21575a3b8df -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Octavius (1) | blue | Roman | Iron Age | 50 (ours 200) | 200, 200, 0, 150 |
| Marc Antony (2) | red | Roman | Iron Age | 50 (ours 200) | 5000, 5000, 5000, 2000 |
| Cleopatra (3) | yellow | Egyptian | after the Iron Age | 50 (ours 200) | 0, 0, 0, 0 |
| Egyptian Forces (4) | brown (here purple) | Egyptian | Iron Age | 50 (ours 200) | 200, 2000, 200, 150 |

- You: enemy of Marc Antony (2), Cleopatra (3), Egyptian Forces (4)
- Marc Antony (2): ally of Cleopatra (3), Egyptian Forces (4)
- Cleopatra (3): ally of Egyptian Forces (4)

On the map for **You**, Octavius (1):

- (102, 25): 10 Broad Swordsman, 6 House, 4 Improved Bowman, 3 Sentry Tower, 3 Villager, 2 Cavalry, 2 Fishing Boat, 2 Trireme, Barracks, Dock, Granary, Stable, Storage Pit, Town Center
- (74, 6): 2 Trireme
- (115, 11): Sentry Tower
- 70 pieces of Medium Wall, (81, 8) to (120, 38)

On the map for Marc Antony (2):

- (74, 68): 3 House, 3 Sentry Tower, Barracks, Dock
- (60, 75): 3 Villager, Heavy Catapult, Town Center
- (97, 42): 3 Broad Swordsman, Improved Bowman
- (85, 32): 3 Broad Swordsman, Improved Bowman
- (57, 64): 2 House, 2 Sentry Tower
- (98, 93): 2 Catapult Trireme
- (59, 111): Heavy Catapult
- 78 pieces of Medium Wall, (50, 62) to (80, 115)

On the map for Cleopatra (3):

- (112, 112): 7 Composite Bowman, 5 Juggernaught, Cleopatra's Barge
- (101, 102): 5 Trireme
- (58, 109): Ballista Tower
- (67, 107): Ballista Tower
- (60, 92): Ballista Tower

On the map for Egyptian Forces (4):

- (36, 142): 11 House, 3 Villager, Barracks, Market, Town Center
- (78, 91): 3 Catapult Trireme
- (75, 133): Dock
- (61, 129): House
- (38, 124): Dock
- (39, 116): Catapult Trireme
- 30 pieces of Medium Wall, (23, 131) to (53, 137)

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Octavius (1) | Iron Age | nothing |
| Marc Antony (2) | Iron Age | nothing |
| Cleopatra (3) | Iron Age, with all its technologies | nothing |
| Egyptian Forces (4) | Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- Cleopatra's Barge of Cleopatra (3) at (117, 116) is destroyed
- the Town Center of Egyptian Forces (4) at (36, 142) is destroyed
- the Town Center of Marc Antony (2) at (60, 75) is destroyed

To defeat every enemy does not win by itself.

**You lose** when you are defeated.


Read from the original with the SHA-256 `7620fb236672b63c140d2b2e9e78d4babd74764fa5388de1c5fe1f43dc9b69a7`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- The Flares stand where the original has them. Return of Rome has a flare of its own.

## 4. Intended behaviour

Status: proposed

### Marc Antony (2), red, Roman

- **Goal** (shown): Destroy your camp with a quick strike over the gulf.
- **Does** (shown): Two groups of four soldiers stand before your camp at the start. Its fortress has 5000 of everything and three villagers.
- **Does** (shown): Attacks early, and becomes strong.
- **Does** (described, Full guide and Campaign guide): Attacks by land with Archers, Long Swordsmen and Catapults, and by sea with Catapult Triremes. Your first camp hardly stands it. When you have moved, his ships look for you, and he lands soldiers.
- **You** (shown): You may have to move your camp. You need an army and a fleet.
- **Settings** (assumed): first attack minute 2 with the two groups, then minute 8; size 8 to 15; target your camp, also across the water; never leaves his Town Center without a guard.

### Cleopatra (3), yellow, Egyptian

- **Goal** (shown): Wait in the gulf on her barge, protected by her navy.
- **Does** (shown): Five Juggernauts, five Triremes and seven Archers around her barge, and nothing to train more.
- **Does** (shown): Would flee to Egypt when Antony's attack fails.
- **Does** (assumed): Stays where she is until ships come near.
- **Does** (described, Full guide and Campaign guide): Her barge lies at anchor in the eastern corner until you sink it.
- **Settings** (assumed): first attack none; size all; target who comes near the barge; never leaves the barge alone.

### Egyptian Forces (4), brown (here purple), Egyptian

- **Goal** (shown): Hold the second fortress, where Cleopatra finds help.
- **Does** (shown): Three villagers, two Docks and four Catapult Triremes, with 2000 wood.
- **Does** (assumed): General opponent that builds ships first.
- **Does** (described, Full guide and Campaign guide): Comes by sea as well, with Juggernauts, and lands soldiers on your new coast.
- **Settings** (assumed): first attack minute 12; size 2 to 6 ships, later also up to 5 soldiers at a time from a transport; target your Dock and your coast; never leaves its Town Center without a guard.

**Watch in the original:** when the first soldiers land on the other coast after you have moved, and how many.

## 5. Open doubts and known faults

- To defeat everybody does not win by itself, but it includes all three goals.
- What the Flares do in the original is not known. We guess that they only mark places. Does a player see them?
- **This mission needs a landing**, or your new camp is safe from soldiers. Our orders to transports landed nobody in earlier tests ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)). The build has a landing all the same, which no run in the game has shown yet. See [the list](../README.md#landings).
- The objectives say that Cleopatra would flee to Egypt. Two guides found the barge in its first place, so it stays there.
- The wiki tells on one page that Priests can convert the barge, and on another that they cannot.
- **Antony's ships are left out.** Only guides tell of them. The mission's own text has him cross the gulf, and asks you for a fleet, but names no ship of his.
- **The build's choice:** both land beside your first camp, because nobody can say where you move it. Antony from minute 8, the Egyptians from minute 12.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it.
- Antony builds a lost Barracks or Dock again, and a Market, so that he can farm. The Egyptians build a lost Dock again.
- While the Egyptians have no transport, a warship is trained only with 300 wood (our choice, so that the transport gets its wood).
- Antony and the Egyptians can build a farm once as many villagers live as are wanted on the level, where that is under 8. Before, a farm took 8 villagers, so on some levels there was none.
- **At second 0** (computed from the places in the file, not seen in the game): the men of Antony stand 5.9 tiles from your Sentry Tower at (91, 37), and an Improved Bowman of his about 8 tiles from your Broad Swordsman at (93, 32). So his two groups may fight you before minute 2. We leave the places as the file has them.
