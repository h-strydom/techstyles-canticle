# Religion

[Ascent of Egypt](../README.md), mission 8.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 53d81091d11138de -->

## 1. Factions

Map: 72 x 72 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Kingdom of Egypt (1) | blue | Egyptian | Bronze Age | 50 (ours 200) | 200, 100, 125, 0 |
| Libyan Raiders (2) | red | Egyptian | Bronze Age | 50 (ours 200) | 100, 80, 0, 0 (ours 280, 350, 0, 0) |

- You: enemy of Libyan Raiders (2)

On the map for **You**, Kingdom of Egypt (1):

- (49, 47): 10 House, 2 Villager, Archery Range, Barracks, Granary, Market, Priest, Stable, Temple, Town Center
- (59, 24): 2 Villager, Storage Pit
- 85 pieces of Small Wall, (41, 30) to (71, 62)

On the map for Libyan Raiders (2):

- (8, 43): 7 Bowman, 2 Villager, Farm, Granary, Stone Thrower, Storage Pit, Town Center

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Kingdom of Egypt (1) | Bronze Age | Siege Workshop |
| Libyan Raiders (2) | Bronze Age | nothing |

The limits are these buildings and ages. By [the tree of the original](../README.md#technology), this goes with them:

- **You**, Kingdom of Egypt (1): Also gone. People, ships, walls and towers: Stone Thrower.

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- the Stone Thrower of Libyan Raiders (2) at (14, 36) is brought into (46, 44) to (52, 50)
- hold the Stone Thrower of Libyan Raiders (2) at (14, 36)

**You also win** when this is true: all enemies are defeated: Libyan Raiders (2).

**You lose** when you are defeated.


Read from the original with the SHA-256 `c19a2787ffa2003531c237e2b3f152f17e89f495ef6c0ecc590b85840395eb01`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- The story says that the Libyans bring their siege engine to the walls. It stays in their camp, and a message and a hint say so ([our_words.json](../../src/ror_missions/our_words.json)).
- **A stronger start.** The owner, 2026-12-28, of the enemies who start about as poor as those of Colonization of Ionia: "Yes, all but Greece 1". The Libyan Raiders get 6 villagers, 2 Farms and 3 Houses more, and 180 food and 270 wood by a trigger. All of it stands on free ground, and nothing of the original moves.
- The Stone Thrower stays at the camp of the Libyans. In the original it comes with an attack. The owner, 2026-12-27: "we should hold the stone thrower back, otherwise after the first attack it gets given over effectively". In the older version it could not move either.

## 4. Intended behaviour

Status: approved

### Libyan Raiders (2), red, Egyptian

- **Goal** (seen): Keep the Stone Thrower, and wear Heliopolis down with small attacks. The objectives say that they want to bring it against the walls.
- **Does** (shown): Has seven Bowmen around the Stone Thrower, a small town and only two villagers.
- **Does** (seen): Attacks your town with Bowmen, and the Stone Thrower stays where it stands. It shoots at whoever comes within its reach, and you fetch it from there.
- **Does** (assumed): Gets better only a little, as this mission teaches: Leather Armor for archers from minute 22. The owner, 2026-12-27: "2nd greek missions as well, they should scale up, the waves feel great but they need to technologically advance. Also do a scan for other missions".
- **You** (shown): Convert the guards one by one, or kill them with Slingers and then convert the Stone Thrower. Protect it on the way home.
- **Settings** (assumed): first attack minute 6; size 3 to 7; target the walls of Heliopolis; never sends the Stone Thrower.

## 5. Open doubts and known faults

- When the Stone Thrower is destroyed, one way to win is gone. The other, to defeat the Libyans, is still there. The old version called it a defeat, and the file does not.
- The first soldiers filled the houses of the Libyans in the old version, so that they did not grow. That had to do with the population of Return of Rome.
- The guides (Wiki excerpt and Forum) say that the Stone Thrower comes along in the original, at the release in 2018 already after half a minute. Ours stays, by the owner's word.
- It has the order to stand its ground, and no attack takes it. When somebody hits the Libyans near it, the computer may still move it a little inside the camp. That has not been seen in the game.
- Whether a Priest of Return of Rome converts a Stone Thrower is a [test of the suite](../../tries.md#what-the-tests-answer), `Stone Thrower converted`. Without that only the defeat of the Libyans wins.
