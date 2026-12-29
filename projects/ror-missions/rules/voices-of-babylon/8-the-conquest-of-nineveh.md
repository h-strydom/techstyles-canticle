# The Conquest of Nineveh

[Voices of Babylon](../README.md), mission 8.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: c8c62dae62485238 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Babylonians (1) | blue | Babylonian | Iron Age | 50 (ours 200) | 2000, 2500, 2000, 400 |
| Nineveh (2) | red | Assyrian | Iron Age | 50 (ours 200) | 0, 2500, 2500, 2500 (ours 200, 2500, 2500, 2500) |
| Nimrud (3) | yellow | Assyrian | Bronze Age | 50 (ours 200) | 1000, 1000, 1000, 1000 |
| Assyrian Defenders (4) | brown (here purple) | Assyrian | Iron Age | 50 (ours 200) | 0, 0, 0, 0 |

- You: enemy of Nineveh (2), Nimrud (3), Assyrian Defenders (4)
- Nineveh (2): ally of Nimrud (3), Assyrian Defenders (4)
- Nimrud (3): ally of Assyrian Defenders (4)

On the map for **You**, Babylonians (1):

- (16, 110): 9 House, 6 Scout Ship, 6 Villager, 3 Light Transport, 2 Farm, 2 Guard Tower, Archery Range, Barracks, Dock, Government Center, Granary, Market, Siege Workshop, Stable, Storage Pit, Temple, Town Center
- (38, 93): Guard Tower

On the map for Nineveh (2):

- (109, 26): 27 Guard Tower, 23 House, 11 Long Swordsman, 11 Priest, 9 Improved Bowman, 7 Ballista, 7 Composite Bowman, 7 Horse Archer, 6 Catapult, 6 Farm, 5 Phalanx, 5 Trireme, 4 Chariot Archer, 4 Dock, 4 Heavy Cavalry, 3 Catapult Trireme, 2 Granary, 2 Hoplite, 2 Short Swordsman, 2 Siege Workshop, 2 Town Center, 2 War Galley, Archery Range, Barracks, Government Center, Market, Stable, Storage Pit, Temple, Villager
- (82, 73): 14 Guard Tower, 4 Ballista, 3 Heavy Cavalry, 3 Hoplite, 3 Horse Archer, 3 Priest, 2 Dock, 2 House, 2 Trireme, Catapult Trireme, Storage Pit
- (31, 74): Catapult Trireme, Trireme, War Galley
- (98, 91): Trireme
- (51, 52): Catapult Trireme
- (51, 75): Catapult Trireme
- 143 pieces of Fortified Wall, (58, 0) to (119, 73)

On the map for Nimrud (3):

- (14, 44): 17 House, 6 Improved Bowman, 3 Broad Swordsman, 3 Composite Bowman, 3 Farm, 3 Guard Tower, 3 Short Swordsman, 3 Villager, 2 Cavalry, Archery Range, Barracks, Chariot Archer, Government Center, Granary, Market, Siege Workshop, Stable, Stone Thrower, Temple, Town Center
- (23, 10): 3 Composite Bowman, Catapult, Guard Tower, House, Storage Pit
- 40 pieces of Fortified Wall, (0, 0) to (40, 55)

On the map for Assyrian Defenders (4):

- (74, 72): 2 Heavy Catapult
- (90, 70): 2 Heavy Catapult
- (81, 111): Sentry Tower
- (62, 6): Sentry Tower
- (42, 10): Sentry Tower
- (94, 102): Sentry Tower

Gaia, meant for you and for no computer player:

- (108, 115): 6 Heavy Horse Archer, 3 Heavy Catapult, 3 Juggernaught

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Babylonians (1) | Iron Age | nothing |
| Nineveh (2) | Iron Age | nothing |
| Nimrud (3) | Bronze Age to Iron Age | nothing |
| Assyrian Defenders (4) | Iron Age | nothing |

[A Wonder](../README.md#wonders) may be built by: Nineveh (2).

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- 1 Wonder of Nineveh (2) destroyed

To defeat every enemy does not win by itself.

**You lose** when you are defeated.


Read from the original with the SHA-256 `1a0e3357a7172cecaba394245822aea2a4f45d5a024858d7f16dfc8858e5dea4`.

<!-- End of the facts. The rest is written by hand. -->

### Won and lost otherwise than the file says

- You win when the Wonder of Nineveh is destroyed. That is as the file says, and the wiki and two guides agree.
- You also win when you destroy it while it is still being built. This is assumed: no source says it. Nineveh never starts a second Wonder, so otherwise nobody could win after that.
- You also win when Nineveh is defeated, for the same reason. This is assumed too.
- You lose when the finished Wonder stands until the ordinary countdown for a Wonder has run out. The owner says so, and the file does not name it.

### Differences from the original

- **Nineveh starts with a second villager**, beside the first. The owner saw two go to the Wonder at once, and the file holds one.
- **Nineveh has room for more people.** It starts with 111, and its 25 Houses and 2 Town Centers hold 108, so that no second villager could be trained. A trigger adds room, and nothing on the map changes. Others who train and start full get the same ([room.py](../../src/ror_missions/room.py)).
- **Nineveh gets 200 food at the start.** The file gives it one villager, we give it a second one, and it has no food. Without the food a dead villager could not be replaced, and the owner saw that they are.

## 4. Intended behaviour

Status: proposed

### Nineveh (2), red, Assyrian

- **Goal** (seen): Build a Wonder and keep it until its countdown has run out. That is its victory.
- **Does** (shown): The strongest city of the campaign: 41 Guard Towers, a wall of 143 pieces, and about 90 soldiers, Priests and siege weapons. It has one villager on the map, and no food.
- **Does** (seen): Always builds its Wonder, and always at the same place. That is the main pressure of time in this mission.
- **Does** (seen): Never lets more than two villagers work at the Wonder. It replaces those who are killed.
- **Does** (seen): Builds no second Wonder when the first is destroyed.
- **Does** (described, Full guide): Needs very long for the Wonder. Soon after the start it sends Triremes and Catapult Triremes against your coast.
- **You** (shown): Take resource places early. Use Catapults on the walls, and meet the soldiers that the Medes send.
- **Does** (assumed): Begins the Wonder at once, with two villagers on it, and replaces them. Beside it the town plays as a general opponent does, with 16 villagers on Moderate for food, wood and gold, Houses, Farms and new Docks.
- **Does** (assumed): Only replaces the ships that you sink: it builds at its Docks while fewer than the 12 that stand at the start are left of its Scout Ships, War Galleys and Triremes, on every level. New ones are Scout Ships, War Galleys from minute 20 and Triremes from minute 30. Lost Catapult Triremes are not replaced.
- **Settings** (assumed): first attack minute 5; size 2 to 6 ships; target your Dock and your coast; never puts a third villager to the Wonder.

### Nimrud (3), yellow, Assyrian

- **Goal** (shown): Fight beside Nineveh. It is the grown town nearer to you.
- **Does** (assumed): General opponent.
- **Settings** (assumed): first attack minute 10; size 4 to 12; target what of yours it has seen beyond the water; never builds a Wonder.

### Assyrian Defenders (4), brown (here purple), Assyrian

- **Goal** (shown): Guard the ways to Nineveh with four towers and four Heavy Catapults.
- **Does** (shown): Cannot grow, because it has no resources.
- **Does** (assumed): Guard.
- **Settings** (assumed): first attack none; size one post; target who comes near; never leaves its posts.

**Watch in the original:** in which minute the Wonder is begun, and when it stands.

## 5. Open doubts and known faults

- A Wonder costs 1000 wood, stone and gold in the original, and Nineveh has 2500 of each. The price in Return of Rome must be compared.
- The file gives Nineveh one villager and no food at the start. To replace villagers it needs food, and it has Farms. A build may have to give it a little food, and that would not change what the player sees.
- The countdown must be tried: whether Return of Rome gives it to one player only, or whether a trigger has to count.
- **Known fault of the old version:** the first one was won in the first second, because Nineveh owns no Wonder at the start. The next one waited for a Wonder that nobody builds, so that nobody could win. A build must count the loss of a Wonder or of its foundation only after it was there, and make Nineveh build it.
- The owner first remembered that everybody must be defeated. He then accepted the wiki, because he may win too fast to see such things. To defeat everybody still wins, as [comfort](../README.md#comfort).
- The wiki also knows a win by converting the only villager before the Wonder is finished. The owner saw that dead villagers are replaced, so we do not build that win.
- Nimrud builds a lost Barracks, Archery Range or Stable again, as a general opponent does.
- Water lies between you and Nimrud, so it attacks on foot only whom it has seen on its own land.
- **The Wonder is begun at once**, at (97, 32) inside the walls. The owner, 2026-12-27: "If I remember the map correctly a wonder is preplaced in nineveh at the start with 2 villagers going to work on it directly, they don't save up for it, they then play a normal economic game but never increase how many villagers help build". The file holds no Wonder and no foundation, one villager, and 2500 of wood, stone and gold, so what he saw is the script beginning it from that stock in the first moments. The second villager stands beside the first from the start.
- **How long it takes** (calculated, not seen): a Wonder is 3500 seconds of one villager's work. By the rule of AoE2 for more builders, two need three quarters of that, 2625 seconds. With the 1000 seconds that it must then stand, Nineveh wins after about 3625 seconds of the game, a good hour, on every level. With one villager it would be 4500 seconds. The owner confirmed the hour on 2026-12-27: "yes, difficulty determines how much pressure the other players apply".
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it.
- Nineveh can build a farm once as many villagers live as are wanted on the level, where that is under 8. Before, a farm took 8 villagers, so on some levels there was none.
- **Seen in the game on 2026-12-27:** the foundation stood at 0:39, two villagers built, one who was killed was replaced, and to destroy the foundation won. Not seen: that Nineveh wins with its Wonder. Not seen in the campaign either: a win by the Artifact.
- **When something joins you**, a message in the middle of the screen says so: "Soldiers have joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
