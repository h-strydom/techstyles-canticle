# Raid on Babylon

[Reign of the Hittites](../README.md), mission 2.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 35dfdf171446882a -->

## 1. Factions

Map: 144 x 144 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Hittites (1) | blue | Hittite | Bronze Age | 50 (ours 200) | 600, 450, 200, 150 |
| Babylon (2) | red | Babylonian | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |
| Babylon (3) | yellow | Babylonian | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 (ours 540, 675, 0, 100) |
| Yamhad (4) | brown (here purple) | Assyrian | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 (ours 360, 450, 0, 100) |
| Gutians (5) | orange | Persian | Tool Age | 50 (ours 200) | 400, 200, 0, 100 (ours 550, 320, 0, 100) |

- You: enemy of Babylon (2), Babylon (3), Yamhad (4), Gutians (5)
- Babylon (2): ally of Babylon (3), Yamhad (4), Gutians (5)
- Babylon (3): ally of Yamhad (4), Gutians (5)
- Yamhad (4): ally of Gutians (5)

On the map for **You**, Hittites (1):

- (138, 6): 6 Short Swordsman, 3 Chariot, 3 House, 2 Watch Tower, Market

On the map for Babylon (2):

- (63, 124): 9 House, 8 Guard Tower, 4 Composite Bowman, 4 Long Swordsman, 4 Priest, 2 Academy, 2 Barracks, 2 Cavalry, 2 Government Center, 2 Market, 2 Temple, Granary, Storage Pit, Trade Workshop, War Chest, Wonder
- (55, 102): Guard Tower
- (76, 99): Guard Tower
- 204 pieces of Fortified Wall, (48, 111) to (79, 141)

On the map for Babylon (3):

- (16, 122): 12 House, 5 Farm, 2 Dock, 2 Fishing Boat, 2 Granary, Archery Range, Barracks, Government Center, Market, Scout Ship, Stable, Watch Tower
- (64, 81): 10 House, 4 Farm, 2 Dock, 2 Storage Pit, Barracks, Granary, Town Center, Villager, Watch Tower
- (38, 89): Granary, Scout, Watch Tower

On the map for Yamhad (4):

- (73, 32): 9 House, 3 Farm, 3 Guard Tower, 2 Fishing Boat, 2 Villager, Archery Range, Barracks, Dock, Government Center, Granary, Market, Stable, Temple, Town Center, Trade Workshop
- (3, 53): 5 House, 3 Short Swordsman, 2 Dock, 2 Guard Tower, 2 Storage Pit, 2 Trade Workshop, Archery Range, Market, Scout Ship, Stable, Temple, Town Center
- (82, 6): 2 House, Dock, Granary
- (31, 54): Storage Pit
- (10, 74): Storage Pit
- 85 pieces of Medium Wall, (0, 26) to (83, 57)

On the map for Gutians (5):

- (116, 20): 7 House, 5 Axeman, Barracks, Town Center, Watch Tower
- (135, 130): 9 House, 3 Watch Tower, Barracks, Storage Pit, Town Center
- (113, 48): 7 House, 2 Villager, Barracks, Town Center, Watch Tower

Gaia, meant for you and for no computer player:

- (113, 28): 4 Villager
- (134, 73): 3 Cavalry, House
- (135, 95): 3 Cavalry, House
- (97, 96): 3 Cavalry, Stable
- (139, 35): 2 Cavalry

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Hittites (1) | Bronze Age to Iron Age | nothing |
| Babylon (2) | Iron Age | nothing |
| Babylon (3) | Bronze Age to Iron Age | nothing |
| Yamhad (4) | Bronze Age to Iron Age | nothing |
| Gutians (5) | Tool Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- the War Chest of Babylon (2) at (64, 121) is brought into (137, 0) to (143, 7)

To defeat every enemy does not win by itself.

**You lose** when you are defeated.


Read from the original with the SHA-256 `b13f5c61911e8aa00ae53a49f342b32552d5242b7c7c4a6dcd67abeebb5ff571`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **A stronger start.** The owner, 2026-12-28, of the enemies who start about as poor as those of Colonization of Ionia: "Yes, all but Greece 1". Babylon (3) gets 11 villagers more, and 340 food and 475 wood by a trigger. Yamhad gets 7 villagers more, and 160 food and 250 wood by a trigger. All of it stands on free ground, and nothing of the original moves. On Easy a trigger takes some of the added villagers away at the start, so that Babylon (3) begins with 8.
- **The Gutians farm.** Their sheet asks for no Market, so they could build no Farm. In the game (2026-12-29, Hard) they then had no food from 1:36 to 10:48, 2 to 4 villagers and up to 516 wood unused, and never attacked, although berries stand 14 tiles from one of their three towns. Now they build a Market, and their Farms do not wait for 8 villagers. A trigger gives them 150 food for their first villagers and 120 wood for the Granary that the Market needs. While they have 4 villagers or fewer, their buildings also bring the food of one wave in each pause, by a trigger, and their soldiers do not wait for villagers: seen with the towers of a tester beside their berries, they had no food and 2 villagers, and Farms that nobody worked. No further Farm is laid before each has its farmer. By our sum their first wave leaves on time when they are left alone, and by minute 24 when somebody sits at their town until minute 10 and leaves 2 or 3 villagers. No wave is larger than 8. Why the berries fed nobody is not known. The game chooses where the Market stands.
- **To defeat the Gutians** you must raze their Town Centers and their Barracks: with a Town Center they recover.
- **Three camps of nobody with a building** come to you, each as a whole, when something of yours comes within 4 tiles. A trigger does it ([Gaia](../README.md#gaia)).
- **The four villagers at (113, 28) come by a trigger as well,** because a soldier of player 5 stands as near to them as you must come. The owner: what belongs to nobody is for the player and not for a computer player.
- **The four villagers stand there from the start** (#4341), so a stone of a passing wave can kill them before you come. The owner, 2026-12-29: "you need to grab them early, you can't survive without them so that's fine". Our hint says where they are and to fetch them early.
- **One Slinger goes with those who follow the War Chest**, in place of one Short Swordsman, so a wave stays as large. The person wants soldiers who shoot in every wave. On Hard 6 waves come in place of 7 by it, and that is accepted (2026-12-29). Not seen in the game.

## 4. Intended behaviour

Status: approved

### Babylon (2), red, Babylonian

- **Goal** (shown): Keep the War Chest behind the walls of the city.
- **Does** (shown): Guard. It has walls, towers, Priests and soldiers, but no villager and no Town Center.
- **Does** (assumed): Grows a little all the same. The owner, 2026-12-29: "Red should get a small trickle to train army with, they shouldn't be a threat until later in the mission." His buildings bring about 32 food and 18 gold a minute ([resources from buildings](../README.md#resources-from-buildings)), and he trains Short Swordsmen and Hoplites up to 8 and 4 of them on Moderate, fewer on Easy and more on Hard. He researches the upgrades to Long Swordsman; on Easy what he gets does not pay for them. They wait inside the walls, about (68, 120).
- **Does** (assumed): Goes after the War Chest when it is taken.
- **You** (shown): Break the wall at one place and fetch the chest. You do not have to destroy the city.
- **Does** (assumed): Late in the mission a few walk out and go for your nearest building or villager: the first at minute 25 on Hard, 30 on Moderate and 35 on Easy, 2 of them on Easy and 3 else, then every 6 minutes one more, up to 4 on Easy, 6 on Moderate and 8 on Hard. A raid that stands for a minute with nothing near goes home. At least 8 soldiers who are not Priests always stay. They leave by the gap in the south wall, and whoever is still out after 10 minutes goes home.
- **Settings** (assumed): first attack none; size all who are left once the chest moves, and late raids as above; target the War Chest; never all who guard it.

### Babylon (3), yellow, Babylonian

- **Goal** (assumed): Feed and guard the land around the city, and break your camp while Yamhad harasses it.
- **Does** (seen): On Hard it attacks with Cavalry and Stone Throwers, from about the time when Yamhad sends 4 or 5 Chariot Archers at once.
- **Does** (shown): Farms at two places. It starts with one villager, one Scout, two Barracks, a Stable, an Archery Range and a Market, in the Bronze Age.
- **Does** (shown): Cavalry needs nothing more than the Stable. Stone Throwers need a Siege Workshop, which it does not have. It may build one at once, because the Archery Range that this hangs on stands already.
- **Does** (assumed): Trains villagers first and sends them to wood and gold. Then come the Siege Workshop, a first pair of Cavalry and a Stone Thrower. The Cavalry walks with the Stone Thrower and guards it.
- **Settings** (assumed): first attack minute 15; size 5, one of them a Stone Thrower, later up to 7 with 1 or 2 Stone Throwers; target your towers and houses, and the Cavalry your villagers; never sends a Stone Thrower alone, and never leaves its farms without a guard.
- **Difficulty** (assumed): On Hard it first comes in minute 10, together with the larger groups of Yamhad, and later with 6 to 8 and 2 Stone Throwers. On Standard it comes in minute 22, with Cavalry only at first.

### Yamhad (4), brown (here purple), Assyrian

- **Goal** (shown): Hold the direct road to Babylon. Its two walled towns lie on it.
- **Does** (seen): On Hard it is the pest of the mission. From early on it sends Chariot Archers that shoot, step back and shoot again.
- **Does** (shown): Chariot Archers reach 7 tiles, and no soldier that you have at the start shoots at all. Only your two Watch Towers do.
- **Does** (assumed): General opponent apart from that. It defends the road, and keeps its other soldiers at home.
- **You** (shown): Fight through, or take the other way across the river through the land of the Gutians.
- **Settings** (assumed): first attack minute 9; size 1 Chariot Archer, later 2 to 3; target villagers and soldiers away from your towers; never stands still beside your swordsmen, and never follows you into Gutian land.
- **Difficulty** (seen): On Hard 1 or 2 Chariot Archers come first, and 4 or 5 at a time soon after, before you are well settled.
- **Difficulty** (assumed): On Hard the first come in minute 5, and the larger groups from minute 10. Standard sends single ones, from minute 14.

### Gutians (5), orange, Persian

- **Goal** (shown): Keep the captive villagers at (113, 28).
- **Does** (shown): Holds three small towns. Five Axemen stand at the first, close to the captives.
- **Does** (assumed): General opponent of the Tool Age, weaker than the others.
- **You** (shown): Free the villagers, and you can build a base. Look for the Cavalry that waits for you on the map.
- **Does** (assumed): Weak town. It keeps the shares of its settings.
- **Settings** (assumed): first attack minute 12; size 3 to 6; target the freed villagers; never far from its towns before that.

**Watch in the original:** in which minute Babylon (3), yellow, first comes with Cavalry and Stone Throwers on Hard, and how many villagers it has then.

**Proposed, and not approved yet.** The wiki and guides add this. Nothing of it is built before the owner accepts it.

- Babylon (3) (described, Wiki excerpt): Slingers and swordsmen come with its Cavalry and Stone Throwers, and it builds towers around its base.
- Yamhad (4) (described, Wiki excerpt and Full guide): Bowmen, Camel Riders, Priests and Catapults come beside the Chariot Archers. *Settings* would add groups of 3 to 6 of them from minute 20 on. In the approved ones the other soldiers stay at home.
- Yamhad (4) (described, Forum): It also holds the small coast with berries south-west of your start.
- Gutians (5) (described, Full guide): Some of their soldiers stand on your way home with the chest, where nobody stood before.
- Babylon (2) (described, Forum and Full guide): It stays in the city and trains nobody new, as approved until 2026-12-29: see above for what changed. At the release in 2018 it still marched out, and an update ended that.

## 5. Open doubts and known faults

- **Can Babylon (3) be that early?** In the file it starts with one villager, 200 food, 200 wood and no gold. Two Cavalry and one Stone Thrower cost 140 food, 180 wood and 240 gold, and the wood for the Siege Workshop and the food for more villagers come on top. The game allows it from the first minute, but one villager alone needs long for it, and the build starts it with 12 (see the differences from the original). If the build cannot reach minute 10 on Hard, that is something to watch in the original: how many villagers it has by then, and whether it gets anything that the file does not show.
- He also remembers this as the time before the Bronze Age. In the file you start in the Bronze Age.
- Does a garrison without villagers fight on our orders ([try 2](../../tries.md))? The owner expects that it works only when we switch the AI off for such a player, so that it gets no AI script. This needs a test.
- How does the War Chest behave ([try 4](../../tries.md))? An Artifact cannot be destroyed. Whether a War Chest can is not known.
- The old version called it a defeat when the chest is destroyed. The file does not.
- **Since 2026-12-27 the town that you find looks like your own**, in architecture and age: its buildings are made anew as yours, and the chat names each one. Walls keep the look of nobody ([Gaia](../README.md#gaia)). Not seen in this mission.
- **When something joins you**, a message in the middle of the screen says so: "A camp has joined you" (3 groups), "Villagers have joined you", "Cavalry have joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
