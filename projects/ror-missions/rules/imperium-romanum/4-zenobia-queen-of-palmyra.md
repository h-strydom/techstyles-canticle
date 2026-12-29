# Zenobia, Queen of Palmyra

[Imperium Romanum](../README.md), mission 4.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: bffce959bf48ac00 -->

## 1. Factions

Map: 200 x 200 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Emperor Aurelian (1) | blue | Roman | Iron Age | 50 (ours 200) | 100, 100, 100, 300 |
| Queen Zenobia (2) | red | Palmyran | Bronze Age | 50 (ours 200) | 400, 400, 400, 800 |
| Gatae (3) | yellow | Palmyran | Bronze Age | 50 (ours 200) | 2500, 3000, 3000, 0 |
| Alemanni (4) | brown (here purple) | Palmyran | Bronze Age | 50 (ours 200) | 200, 200, 0, 150 |

- You: enemy of Queen Zenobia (2), Gatae (3), Alemanni (4)
- Queen Zenobia (2): ally of Gatae (3), Alemanni (4)
- Gatae (3): ally of Alemanni (4)

On the map for **You**, Emperor Aurelian (1):

- (14, 105): 4 Broad Swordsman, 4 House, 3 Villager, Barracks, Granary, Market, Sentry Tower, Town Center
- (89, 136): 6 House, 4 Sentry Tower, 2 Dock, Barracks, Town Center, Villager
- (147, 96): 5 House, 3 Villager, Archery Range, Barracks, Market, Siege Workshop, Storage Pit, Town Center
- (122, 142): 4 Farm, 3 House, Granary
- (113, 98): 4 Farm, 2 House, Granary
- (130, 70): 4 Broad Swordsman, 2 Sentry Tower
- (154, 71): 2 Broad Swordsman, Sentry Tower
- (45, 97): Dock, Light Transport, Sentry Tower
- (25, 86): Sentry Tower, Storage Pit
- (177, 91): 2 Broad Swordsman
- spread out, (168, 83) to (169, 95): 2 Sentry Tower
- 169 pieces of Small Wall, (83, 88) to (159, 162)

On the map for Queen Zenobia (2):

- (147, 178): 13 House, 7 Villager, 4 Guard Tower, 3 Archery Range, 2 Barracks, 2 Stable, Government Center, Granary, Market, Storage Pit, Temple, Town Center
- (152, 152): 2 Dock, 2 Fishing Boat, 2 Guard Tower
- (189, 133): 3 House, Granary
- (184, 159): 3 House, Storage Pit
- (191, 117): 2 Sentry Tower, Dock
- (168, 164): 2 Guard Tower
- (97, 193): Storage Pit
- (108, 183): Sentry Tower
- (190, 144): Town Center
- 166 pieces of Fortified Wall, (123, 151) to (172, 195)

On the map for Gatae (3):

- (21, 16): 8 House, 2 Sentry Tower, Barracks, Stable, Storage Pit, Town Center
- (27, 28): Market, Sentry Tower
- (4, 34): Granary, Sentry Tower
- (38, 26): Sentry Tower
- (10, 21): Archery Range

On the map for Alemanni (4):

- (184, 9): 6 House
- (177, 18): 3 Villager, 2 Sentry Tower, Town Center
- (160, 21): 2 Sentry Tower
- 91 pieces of Small Wall, (154, 0) to (199, 30)

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Emperor Aurelian (1) | Iron Age | Town Center |
| Queen Zenobia (2) | Bronze Age to Iron Age | nothing |
| Gatae (3) | Bronze Age to Iron Age | nothing |
| Alemanni (4) | Bronze Age to Iron Age | nothing |

The limits are these buildings and ages. By [the tree of the original](../README.md#technology), this goes with them:

- **You**, Emperor Aurelian (1): Already standing, and counted as working: Town Center.

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- Queen Zenobia (2) is defeated

**You also win** when this is true: all enemies are defeated: Queen Zenobia (2), Gatae (3), Alemanni (4).

**You lose** when you are defeated, or when one of these reaches its goal:

- Queen Zenobia (2): the Town Center at (89, 136) is destroyed
- Gatae (3): the Town Center at (14, 105) is destroyed
- Alemanni (4): the Town Center at (147, 96) is destroyed


Read from the original with the SHA-256 `f79e632467315063abeec0994d6cc8bb178ec13d31e3f7a9a87a8af27af7de7a`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: proposed

### Queen Zenobia (2), red, Palmyran

- **Goal** (shown): Destroy your Town Center at (89, 136). One lost Town Center is enough to lose.
- **Does** (shown): The strongest, with seven villagers, a strong wall and two Docks. No soldier at the start.
- **Does** (assumed): General opponent.
- **Does** (described, Wiki excerpt): Fights with Composite Bowmen, Broad Swordsmen, Hoplites, Cavalry and Stone Throwers together.
- **Settings** (assumed): first attack minute 12; size 2 to 5 ships, and a transport with up to 5 soldiers; target the Town Center at (89, 136); never the other two.

### Gatae (3), yellow, Palmyran

- **Goal** (shown): Destroy your Town Center at (14, 105).
- **Does** (shown): Rich, with 2500 food, 3000 wood and 3000 gold, but without a villager. What it spends is gone. In the build its buildings bring it more since 2026-12-27, once it has spent that (section 5).
- **Does** (assumed): Trains from its stock until it is empty.
- **Does** (described, Full guide): Attacks from the north, and good towers stop it.
- **You** (shown): Strike the weakest first, and the attacks slow down.
- **Settings** (assumed): first attack minute 8; size 4 to 10; target the Town Center at (14, 105); never the other two.

### Alemanni (4), brown (here purple), Palmyran

- **Goal** (shown): Destroy your Town Center at (147, 96).
- **Does** (shown): Three villagers behind a small wall, without Barracks and poor. This may be the weak link.
- **Does** (assumed): General opponent, slow.
- **Does** (described, Full guide and Wiki excerpt): Falls to your first swordsmen when you go at once for its villagers.
- **Does** (described, Full guide): Threatens the two eastern Town Centers.
- **Does** (assumed): Weak town. It keeps the shares of its settings.
- **Settings** (assumed): first attack minute 16; size 3 to 8; target the Town Center at (147, 96), and sometimes the one at (89, 136); never the one at (14, 105).

## 5. Open doubts and known faults

- The people of the hint "the weak link" are not named.
- The objectives call these people Getae and the file calls them Gatae.
- **The build's choice:** water lies between her and your Town Centers. Her warships attack from minute 12, and her soldiers land beside (89, 136).
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it. A second spot lies at your harbour beside your largest town, at (92, 149).
- **Resources from buildings** (our choice, [the rule](../README.md#resources-from-buildings)): the Gatae get 59 food and 51 gold a minute on Moderate from their 20 standing buildings, 28 food and 25 gold on Standard and 101 food and 88 gold on Hard. Each building that falls takes its share with it.
- Zenobia builds a lost Archery Range, Stable or Dock again. The Alemanni build a Market, so that they can farm.
- While Zenobia has no transport, a warship is trained only with 300 wood, and a Siege Workshop or farm is built only then. A ship costs less than a transport, so her Docks would spend the wood first.
- The Alemanni can build a farm once as many villagers live as are wanted on the level, where that is under 8. Before, a farm took 8 villagers, so on some levels there was none.
