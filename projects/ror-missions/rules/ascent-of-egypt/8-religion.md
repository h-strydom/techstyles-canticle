# Religion

[Ascent of Egypt](../README.md), mission 8.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 864ffbe0a8fe675a -->

## 1. Factions

Map: 72 x 72 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Kingdom of Egypt (1) | blue | Egyptian | Bronze Age | 50 | 200, 100, 125, 0 |
| Libyan Raiders (2) | red | Egyptian | Bronze Age | 50 | 100, 80, 0, 0 |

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

None known.

## 4. Intended behaviour

Status: approved

### Libyan Raiders (2), red, Egyptian

- **Goal** (shown): Bring the Stone Thrower against the walls of Heliopolis.
- **Does** (shown): Has seven Bowmen around the Stone Thrower, a small town and only two villagers.
- **Does** (described, Wiki excerpt and Forum): Attacks your town, and the Stone Thrower comes along. Then you can convert it before it falls. At the release in 2018 it already stood in the town after half a minute.
- **You** (shown): Convert the guards one by one, or kill them with Slingers and then convert the Stone Thrower. Protect it on the way home.
- **Settings** (assumed): first attack minute 6; size 3 to 7, with the Stone Thrower from the second attack on; target the walls of Heliopolis; never sends the Stone Thrower alone.

**Watch in the original:** in which minute the Stone Thrower comes to the city, and who walks with it.

## 5. Open doubts and known faults

- When the Stone Thrower is destroyed, one way to win is gone. The other, to defeat the Libyans, is still there. The old version called it a defeat, and the file does not.
- In the old version the Stone Thrower could not move until you owned it. The original gives no sign of that.
- The first soldiers filled the houses of the Libyans in the old version, so that they did not grow. That had to do with the population of Return of Rome.
- Before, we guessed that the Stone Thrower stays at home. The guides, the objectives and the goal of the Libyans all say that it comes. The minute is still a guess.
- Whether a Priest of Return of Rome converts a Stone Thrower is a [test of the suite](../../tries.md#what-the-tests-answer), `Stone Thrower converted`. Without that only the defeat of the Libyans wins.
- The Stone Thrower never leaves alone, but it is slower than the Bowmen. Whether a group keeps one pace in Return of Rome is not known. When the others fall on the way, it walks on alone.
