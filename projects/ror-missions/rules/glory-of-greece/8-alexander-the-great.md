# Alexander the Great

[Glory of Greece](../README.md), mission 8.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: cd9f6e6fe450acec -->

## 1. Factions

Map: 200 x 200 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Macedonians (1) | blue | Greek | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |
| Satrapy of Lydia (2) | red | Greek | Iron Age | 50 (ours 200) | 200, 200, 0, 100 (ours 440, 550, 0, 100) |
| Satrapy of Eber-Nari (3) | yellow | Babylonian | Iron Age | 50 (ours 200) | 200, 200, 0, 100 (ours 400, 500, 0, 100) |
| Persian Army (4) | brown (here purple) | Persian | Iron Age | 50 (ours 200) | 200, 200, 0, 100 (ours 400, 500, 0, 100) |

- You: enemy of Satrapy of Lydia (2), Satrapy of Eber-Nari (3), Persian Army (4)
- Satrapy of Lydia (2): ally of Satrapy of Eber-Nari (3), Persian Army (4)
- Satrapy of Eber-Nari (3): ally of Persian Army (4)

On the map for **You**, Macedonians (1):

- (143, 3): 8 Phalanx, 6 House, 4 Cavalry, 3 Villager, Alexander, Dock, Government Center, Market, Stable, Temple, Town Center
- (31, 12): 2 Villager, Granary
- (116, 2): House
- (48, 12): Watch Tower

On the map for Satrapy of Lydia (2):

- (129, 55): 8 House, 7 Phalanx, 4 Guard Tower, 2 Villager, Barracks, Government Center, Market, Temple, Town Center, Wonder
- (67, 73): 4 House, 3 Phalanx, 2 Dock, 2 Guard Tower, Archery Range, Barracks, Government Center, Market, Temple, Town Center
- (187, 51): 7 House, 2 Villager, Barracks, Dock, Market, Temple, Town Center
- (104, 99): 6 House, 3 Phalanx, Barracks, Dock, Market, Stable
- (88, 89): Town Center
- 132 pieces of Medium Wall, (58, 50) to (139, 109)

On the map for Satrapy of Eber-Nari (3):

- (11, 189): 7 House, 4 Improved Bowman, Government Center, Temple
- (60, 174): 3 Improved Bowman, 2 Dock, 2 Villager, Archery Range, Government Center, House, Siege Workshop, Temple
- (108, 136): 3 Improved Bowman, 2 Guard Tower, Archery Range, Government Center, Market, Stable, Temple
- (78, 126): 6 House, Dock, Guard Tower, Market
- (72, 159): 2 Dock, Guard Tower, Town Center, Trade Workshop
- (1, 170): Guard Tower
- (11, 172): Guard Tower
- 74 pieces of Medium Wall, (48, 127) to (116, 186)

On the map for Persian Army (4):

- (171, 158): 10 House, 4 Scythe Chariot, 3 Elephant Archer, 3 Villager, 2 Archery Range, 2 Barracks, 2 Siege Workshop, 2 Stable, Town Center
- (141, 189): 4 Guard Tower, 4 House, 4 Scythe Chariot, 2 Archery Range, 2 Stable, Elephant Archer, Government Center, Siege Workshop, Temple
- 58 pieces of Fortified Wall, (133, 179) to (149, 199)

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Macedonians (1) | Iron Age | nothing |
| Satrapy of Lydia (2) | Iron Age | nothing |
| Satrapy of Eber-Nari (3) | Iron Age | nothing |
| Persian Army (4) | Iron Age | nothing |

[A Wonder](../README.md#wonders) may be built by: **You**, Macedonians (1), Satrapy of Lydia (2), Satrapy of Eber-Nari (3), Persian Army (4).

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- own 1 Wonder inside (3, 169) to (8, 173)

**You also win** when this is true: all enemies are defeated: Satrapy of Lydia (2), Satrapy of Eber-Nari (3), Persian Army (4).

**You also win** when this is true: a Wonder stands for 2000 years.

**You lose** when you are defeated.

The standard rules count for the others as well: an opponent wins when a Wonder stands for 2000 years.


Read from the original with the SHA-256 `2e23cf7df749dc5604dafd46870e6bc88346253073f2b8004c70f30ad5d4dc32`.

<!-- End of the facts. The rest is written by hand. -->

### Won and lost otherwise than the file says

- **To defeat all enemies does not win.** Only the Wonder in Egypt does, or a Wonder that stands through its countdown. The owner, 2026-12-27: "a mission that you are required to build something, or build something specifically somewhere shouldn't be winnable by conquest". The file counts it.

### Differences from the original

- The story and the goals of the original ask you to defeat your enemies, which alone does not win. The hints and the objectives say so, and name the Wonder that stands ([our_words.json](../../src/ror_missions/our_words.json)).
- **A stronger start.** The owner, 2026-12-28, of the enemies who start about as poor as those of Colonization of Ionia: "Yes, all but Greece 1". The Satrapy of Lydia gets 7 villagers, a Storage Pit, a Granary and 3 Farms more, and 240 food and 350 wood by a trigger. The Satrapy of Eber-Nari gets 8 villagers, a Storage Pit, a Granary and 3 Farms more, and 200 food and 300 wood by a trigger. The Persian Army gets 7 villagers, a Storage Pit, a Granary and 3 Farms more, and 200 food and 300 wood by a trigger. All of it stands on free ground, and nothing of the original moves. On Easy a trigger takes some of the added villagers away at the start, so that the Satrapy of Lydia begins with 7.
- **Waves beside a Wonder, on Hard.** Eber-Nari and the Persian Army waited for the survivors of a wave for a whole extra pause, and their stores piled up (in the game, 2026-12-29). Once one of them has begun his Wonder, or has 1000 wood, gold and stone, his next wave leaves at its time. Easy, Moderate, the sizes and the minute of the Wonder stay. The same holds for the Huns of the fifth mission of Imperium Romanum, who build a Wonder too.

## 4. Intended behaviour

Status: proposed

### Satrapy of Lydia (2), red, Greek

- **Goal** (shown): Win by its Wonder, which stands from the start.
- **Does** (shown): Many places far apart, badly joined, with a few guards each.
- **Does** (assumed): General opponent, slow, that defends one place at a time.
- **Does** (seen): The Wonders of the opponents, one after the other, are the main pressure of time in this mission. An opponent wins when one stands long enough.
- **Does** (seen): An opponent builds its Wonder in time, also while the one before it stands, and destroying one only brings the next sooner. None builds a second one. The owner, 2026-12-26: "I can't remember how it worked, but I think they would build a wonder eventually even if the previous one didn't fall, destroying one just sped up the process. If the wiki has more info go with that". The wiki excerpts say that several opponents build one, and nothing on when.
- **Does** (seen): Its Wonder is finished at the start, and the countdown for it runs right away.
- **Does** (described, Full guide): Gives you those 2000 years to destroy it, and sends raids meanwhile.
- **You** (shown): Strike each opponent alone before they are ready.
- **Settings** (assumed): first attack minute 12; size 4 to 10; target your town; never leaves its Wonder without a guard.

### Satrapy of Eber-Nari (3), yellow, Babylonian

- **Goal** (shown): Hold the land where your Wonder must stand.
- **Does** (shown): Four places and a wall between you and Egypt, and few soldiers.
- **Does** (assumed): General opponent that stays behind its wall for long.
- **Does** (described, Wiki excerpt): Starts a Wonder too.
- **Settings** (assumed): first attack minute 24; size 4 to 10; target your forward base; never with its allies together. It begins its Wonder by minute 26, or 3 minutes after the one of the Persian Army has fallen, when that is sooner. What it lacks of the price then it is given ([why](#5-open-doubts-and-known-faults)).

### Persian Army (4), brown (here purple), Persian

- **Goal** (shown): Be the strongest army far in the east.
- **Does** (shown): Has Scythe Chariots and Elephant Archers in two camps, one behind a strong wall. Persians cannot train Chariots, so new soldiers are elephants.
- **Does** (assumed): General opponent that always goes for chariots and elephants, and comes late but strong.
- **Does** (described, Hints guide): Starts its Wonder in its eastern base, some time after the one of Lydia has fallen.
- **Does** (described, Forum): Sends waves of Cavalry and Catapults when you come by land. On Hard and below it stops after some time, and on Hardest it goes on.
- **Settings** (assumed): first attack minute 20; size 9 to 14; target your town; never waits for the fall of the Wonder of Lydia to begin its own. It begins by minute 14, or 3 minutes after that fall when that is sooner. What it lacks of the price then it is given ([why](#5-open-doubts-and-known-faults)).

**Watch in the original:** which opponent starts the second Wonder and the third, when, and how long you have for each.

## 5. Open doubts and known faults

- The objectives say that enemies try to build Wonders, and that you win by defeating them or by destroying those Wonders. The file asks only for your own Wonder in Egypt, or for the standard rules. These count for every player, so an opponent also wins by a Wonder. The owner has seen that they try, one after the other.
- The Wonder of Lydia (2) stands from the start, and its 2000 years run from the first second. The owner confirmed it on 2026-12-25. So Lydia wins at 16:40 on the timer of the game, unless the Wonder has fallen. A trigger of ours counts, and not the game.
- Both the Persian Army and Eber-Nari start a Wonder by the guides. Which of them is second is not said. We begin with the Persian Army, because one guide saw it begin after the one of Lydia fell.
- The order of the Wonders is Lydia, the Persian Army, Eber-Nari, and each begins only one. The minutes are first guesses for Moderate. The 3 are 4.5 on Standard and 2.25 on Hard, minute 14 is 21 and 10.5, and minute 26 is 39 and 19.5. These are the minutes in which it may begin. Its wood, gold and stone take minutes to gather, so before that minute its villagers go for them, and a growing share of its gold is kept: for about 9 minutes on Standard, 6 on Moderate and 5 on Hard, with 40% of them on stone. The Persian Army and Eber-Nari start with 10 villagers (#4287). With them the Persian Army on Hard begins to save at 8:10 and no longer at 5:00. That was meant to keep its Wonder at minute 11 to 13 (#4287). This no longer holds: it is begun at its latest minute, 10:30 on Hard, because what is lacking then is given. From the minute on the player gets nothing new for his army until the Wonder is begun.
- **At its minute it is given what it lacks of the price** ([wonder_price.py](../../src/ror_missions/wonder_price.py)): 1200 wood, stone and gold, each only when it has less, once, and not when it has begun by then. That is a gift. Then its other buildings wait until it has begun, for 3 minutes at most ([wonder_hold.py](../../src/ror_missions/wonder_hold.py)). The gift moves its Wonder on Hard from about minute 13, as approved before, to 10:30. The reason: in version 716 on Hard the Persian Army laid its site after 19:27, though Lydia's Wonder fell at 12:00 and its latest minute is 10.5. By the numbers it could not be in time. With 30 villagers a fifth cut wood, about 6, who need some 7 minutes for 1000, and it begins to save 140 seconds before its minute, so that the stone alone is there at about minute 13. Its stores were not seen, so it is not known that wood was what held it.
- **The place** was the game's to choose, again and again. Now its orders take turns with places that are free on the map ([wonder_sites.py](../../src/ror_missions/wonder_sites.py)), and an order that waits for a place no longer counts as a begun Wonder. Whether the place ever held it is not seen (try 70).
- **Whether our script can build a Wonder is not seen** ([try 24](../../tries.md#what-the-tests-answer)). It has to gather 1000 wood, gold and stone, if the price is that of AoE1 DE. The nearest stone of the Persian Army is about 50 tiles from its town, on land that it has not seen. So some villagers go to look for it.
- In [the third look](../../tries.md#the-third-look) the Persian Army had begun none at 15:11 on Hard. Its villagers mined no stone before 10:30, and 900 stone take them some 5 minutes. Its Storage Pits did not stand in the way, because those for wood and gold stop at five and one for stone may come up to seven. Now it gathers before its minute. That this is enough is not seen.
- The waves of the three satrapies are kept apart only by their first minutes and pauses. Nothing holds one back while another is out.
- A guide tells of waves of Cavalry and Catapults from the Persian Army that stop on lower levels. The build does not have them.
- You hear of the Wonder of an opponent when its time begins, a counter runs down the 1000 seconds, and you see the Wonder ([how](../../design.md#how-a-mission-ends)). The line of the years that stood among the objectives before was not taken for the game's counter. The owner, 2026-12-27: "no wonder countdown starts", "where's the normal wonder victory things?". The banner of the game itself was tried that day: it counts 300 years of 5 seconds, also for a Wonder that stands from the start, but it came only when the match before had the Standard victory too. The owner, 2026-12-28, of the line: "Standard wonder counter and vision of the wonder not there".
