# The Battle of Tunis

[The First Punic War](../README.md), mission 3.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 7809527a46159e20 -->

## 1. Factions

Map: 200 x 200 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Carthaginians (1) | blue | Carthaginian | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Regulus (2) | red | Roman | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |
| Romans (3) | yellow | Roman | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |
| Consul's Guard (4) | brown (here purple) | Roman | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |

- You: enemy of Regulus (2), Romans (3), Consul's Guard (4)
- Regulus (2): ally of Romans (3), Consul's Guard (4)
- Romans (3): ally of Consul's Guard (4)

On the map for **You**, Carthaginians (1):

- (96, 178): 16 House, 9 Improved Bowman, 7 Watch Tower, 6 Farm, 6 Villager, 3 Fishing Boat, Archery Range, Barracks, Dock, Government Center, Granary, Market, Siege Workshop, Stable, Storage Pit, Temple, Town Center
- (139, 128): 6 War Galley
- 95 pieces of Medium Wall, (81, 158) to (114, 199)

On the map for Regulus (2):

- (23, 32): 8 House, 4 Short Swordsman, 3 Villager, Town Center
- (12, 102): 2 Improved Bowman, Guard Tower
- (5, 25): Granary, Storage Pit
- (41, 16): Storage Pit
- (26, 6): Wonder
- 192 pieces of Medium Wall, (0, 0) to (57, 104)

On the map for Romans (3):

- (122, 84): 4 Fishing Boat, 3 Villager, Dock, Guard Tower, Town Center
- (141, 121): 7 Trireme, 2 Catapult Trireme
- (104, 73): 4 Fishing Boat, 3 House, Dock, Guard Tower
- (171, 82): 3 Guard Tower, Town Center
- (144, 70): 2 House
- (185, 117): Guard Tower
- (128, 107): Guard Tower
- (135, 70): Archery Range
- 15 pieces of Medium Wall, (131, 99) to (143, 101)

On the map for Consul's Guard (4):

- (22, 8): 8 Legion, 6 Centurion, 2 Ballista, 2 Catapult, 2 Priest

Gaia, meant for you and for no computer player:

- (194, 63): 16 Phalanx, Xanthippus

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Carthaginians (1) | Bronze Age to Iron Age | nothing |
| Regulus (2) | Iron Age | nothing |
| Romans (3) | Iron Age | nothing |
| Consul's Guard (4) | Iron Age | nothing |

[A Wonder](../README.md#wonders) may be built by: **You**, Carthaginians (1).

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- the Wonder of Regulus (2) at (26, 6) is destroyed
- own 1 Wonder inside (107, 186) to (113, 195)

The file also sets `conquest`, and asks for all goals. Read strictly, this must be true too: all enemies are defeated: Regulus (2), Romans (3), Consul's Guard (4).

**You lose** when you are defeated.


Read from the original with the SHA-256 `26b64926d8463728bc5f764627c94aeefd46894f13b7a0227df1c190f82e992c`.

<!-- End of the facts. The rest is written by hand. -->

### Won and lost otherwise than the file says

- You win when both Wonder goals are reached, also when Romans still live. The objectives say so, and the wiki and the full guide too. The file asks for the defeat of everybody besides.

### Differences from the original

- The Flares stand where the original has them. Return of Rome has a flare of its own.

## 4. Intended behaviour

Status: proposed

### Regulus (2), red, Roman

- **Goal** (shown): Threaten Carthage from the land, and keep his Wonder at (26, 6).
- **Does** (shown): A town behind a very long wall with three villagers and few soldiers.
- **Does** (assumed): General opponent that always goes for infantry.
- **Does** (described, Full guide): Sends Long Swordsmen by land from early on, as the second attack.
- **Settings** (assumed): first attack minute 12; size 5 to 14; target your town; never leaves his Wonder without a guard.

### Romans (3), yellow, Roman

- **Goal** (shown): Close your ports, and destroy your Wonder from the sea.
- **Does** (shown): Seven Triremes and two Catapult Triremes stand together opposite your six War Galleys. Two Docks and three villagers.
- **Does** (assumed): General opponent at sea.
- **Does** (described, Wiki excerpt): Comes first around minute 13, with 2 to 5 warships by level and a transport full of swordsmen and Ballistas. It comes again every 8 or 9 minutes.
- **You** (shown): You need not destroy their Docks. Keep the ships away from your Wonder.
- **Settings** (assumed): first attack minute 13, then every 8 or 9 minutes; size 3 warships and one transport; target your Dock and your town, later your Wonder; never sends a transport alone.

### Consul's Guard (4), brown (here purple), Roman

- **Goal** (shown): Guard the Roman Wonder.
- **Does** (shown): 14 Legions and Centurions with siege weapons and Priests stand beside it. It has no building.
- **Does** (assumed): Guard.
- **Does** (described, Full guide): Has Catapults that shoot from a safe place. A little bait brings them out.
- **You** (shown): Find the Spartan mercenaries of Xanthippus and use them.
- **Settings** (assumed): first attack none; size all; target who comes near the Wonder; never leaves it.

## 5. Open doubts and known faults

- **Known fault of the old version:** with both goals reached, the mission did not end, because its trigger also asked that you yourself are defeated. The repair was never published. By its code, the repaired version still asks that every Roman is defeated.
- The hired soldiers are Gaia at the start, and meant for you.
- What the Flares do in the original is not known. We guess that they only mark places. Does a player see them?
- **This mission needs a landing.** The wiki gives even its minutes. Our orders to transports landed nobody in earlier tests ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)). The build has a landing all the same, which no run in the game has shown yet. See [the list](../README.md#landings).
- The guides do not agree on the hour of the first attack from the sea: about minute 13, or soon after the start on Hardest. We take minute 13 for Moderate.
- The build sends 2, 3 or 5 warships by level, and a transport of 5 with a siege weapon, from minute 13. The warships go with the transport, as the settings ask.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it.
- Regulus and the Roman fleet build a Market, so that they can farm. The fleet's town builds a lost Dock or Archery Range again, and while it has no transport a warship or Ballista is trained, and a Market, Siege Workshop or farm built, only with 300 wood. By our arithmetic the transport is then there before the first landing on every level; the wood a villager brings is an assumption.
- **At second 0** (computed from the places in the file, not seen in the game): your six War Galleys stand about 4 tiles from two Triremes and a Catapult Trireme of the Romans, so the fleets can fight at once. The mission says that the Roman navy approaches, and the wiki that it comes around minute 13. We leave the places as the file has them.
- **When something joins you**, a message in the middle of the screen says so: "Soldiers have joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
