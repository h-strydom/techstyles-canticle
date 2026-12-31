# The Revolt of Spartacus

[Enemies of Rome](../README.md), mission 3.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 5c75b3ef0f15507d -->

## 1. Factions

Map: 200 x 200 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Spartacus (1) | blue | Roman | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Crassus (2) | red | Roman | after the Iron Age | 50 (ours 200) | 200, 200, 0, 100 |
| Freed Slaves (3) | yellow | Roman | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |

- You: enemy of Crassus (2); ally of Freed Slaves (3)
- Crassus (2): enemy of Freed Slaves (3)
- Win together with their allies: Spartacus (1), Freed Slaves (3)

On the map for **You**, Spartacus (1):

- (23, 43): 9 Villager, 6 House, Archery Range, Barracks, Government Center, Market, Stable, Storage Pit, Temple, Town Center
- (9, 48): Granary, Villager

On the map for Crassus (2):

- (188, 79): 28 Legion, 4 Centurion, 3 Priest, 2 Cataphract, 2 Heavy Catapult, Archery Range, Barracks, Stable
- (179, 141): 9 Centurion, 9 Legion, 6 Heavy Cavalry, 5 Heavy Catapult, 5 Helepolis, Archery Range, Barracks, Cataphract, Stable
- (152, 113): 3 Scout
- (113, 37): 3 Legion
- (113, 75): 3 Legion
- (173, 102): 2 Cataphract
- (162, 15): 2 Scout
- (103, 179): 2 Legion
- (191, 116): Centurion

On the map for Freed Slaves (3):

- (143, 176): 54 Farm, 35 Villager, 23 House, 19 Granary, 8 Watch Tower, Town Center
- (96, 40): 16 Farm, 15 Villager, 5 Granary, 2 Storage Pit, Watch Tower
- (99, 74): 16 Farm, 16 Villager, 4 Granary, Watch Tower
- (153, 40): 9 Villager, 8 House, 7 Farm, 3 Watch Tower, 2 Granary, 2 Town Center, Storage Pit
- (153, 71): 13 Farm, 12 Villager, 4 House, 2 Granary, Storage Pit
- (140, 111): 13 Farm, 9 Villager, 4 House, Granary, Watch Tower
- (184, 40): 8 Farm, 4 Granary, 3 Watch Tower, 2 Town Center
- (161, 165): 5 Farm, Town Center, Watch Tower
- (160, 183): 3 Farm, Town Center, Watch Tower
- (178, 55): Town Center, Watch Tower
- spread out, (122, 174) to (172, 184): Granary, Watch Tower

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Spartacus (1) | Bronze Age to Iron Age | nothing |
| Crassus (2) | Iron Age, with all its technologies | nothing |
| Freed Slaves (3) | Bronze Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- Crassus (2) is defeated

**You lose** when you are defeated, or when one of these reaches its goal:

- Crassus (2): Freed Slaves (3) is defeated


Read from the original with the SHA-256 `4e1e37ab769df3aa7e936d5fb22688ffb713faeb934e88d045c254f5be70fed1`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: proposed

### Crassus (2), red, Roman

- **Goal** (shown): Destroy all freed slaves. When they are defeated, he has won.
- **Does** (shown): Two large camps with 59 of the best soldiers and twelve heavy siege weapons, every technology, and no villager. Small groups already stand near the farms.
- **Does** (assumed): Marches from farm to farm. Whoever sees nobody at a farm goes on to the next after about 20 seconds, and after the last one to the first. Goes for towers as well as farms, villagers and buildings. Begins with small groups, and sends the large camps one after the other.
- **Does** (described, Wiki excerpt): Moves slowly, and keeps most of his army at home.
- **Does** (described, Full guide): Leaves you alone as long as slaves live. When you attack one of his men, nearly the whole army comes for you.
- **You** (shown): Research Writing early, so that you see what your ally sees. Protect one part of the land and not all.
- **Settings** (assumed): first attack minute 4; size 3 to 12; target the nearest farms of the slaves, or you with all when you attack him; never turns back before a farm is destroyed.

### Freed Slaves (3), yellow, Roman

- **Goal** (shown): Live and work. They are your ally.
- **Does** (shown): 96 villagers at ten places, 21 Watch Towers and eight Town Centers. No soldier.
- **Does** (assumed): Goes on farming, repairs, and trains nobody.
- **Settings** (assumed): first attack none; size none; target none; never fights.

**Watch in the original:** which farm falls first, and how many minutes lie between two.

## 5. Open doubts and known faults

- The slaves have 96 villagers and, in the original, a population limit of 50. In our build everybody may have 200.
- The whole pressure of the mission is the clock of Crassus. It needs the most careful watching of this campaign.
- A player had killed everybody and did not win. The full guide found scattered Barracks, Archery Ranges and Stables of Crassus at the north-eastern edge, which must fall too.
- **Resources from buildings** (our choice, [the rule](../README.md#resources-from-buildings)): the Crassus get 52 food and 34 gold a minute on Moderate from their 6 standing buildings, 24 food and 15 gold on Standard and 93 food and 62 gold on Hard. That is half of what the rule gives, because you must defeat him and protect the slaves. Each building that falls takes its share with it.
- Crassus only replaces what he loses (our reading of the sheet): on no level does he ask for more than the 45 swordsmen of the line and 11 riders of the start. Whether his 45 Legions count in the line that the script counts is not yet seen in the game, and until then he may train more. Before, Hard trained 19 soldiers beyond them.
- **At second 0** (computed from the places in the file, not seen in the game): eight villagers of the slaves and some of their farms stand within 4.5 tiles of Scouts and Legions of Crassus, so they may fall before his first attack of minute 4. You lose only when all slaves are defeated. We leave the places as the file has them.
- **You see what your ally sees, as before** (4394): the hint asks you to research Writing for that, and a cut might stop it too. Elsewhere in the Roman campaigns the shared sight is cut.
- A message says why when the Freed Slaves fall, and the mission ends 8 seconds later ([our_words.json](../../src/ror_missions/our_words.json)).
