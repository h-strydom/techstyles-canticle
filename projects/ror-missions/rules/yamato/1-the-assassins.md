# The Assassins

[Yamato, Empire of the Rising Sun](../README.md), mission 1.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 3a4336bc85167242 -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Xu Fu (1) | blue | Yamato | Tool Age | 50 (ours 200) | 200, 200, 0, 100 |
| Jomon Tribes (2) | red | Yamato | Tool Age | 50 (ours 200) | 200, 200, 0, 100 |
| Jomon Tribes (3) | yellow | Yamato | Tool Age | 50 (ours 200) | 200, 200, 0, 100 |

- Jomon Tribes (2): ally of Jomon Tribes (3)
- **Not the same both ways:** You see Jomon Tribes (2) as neutral, and Jomon Tribes (2) sees you as enemy
- **Not the same both ways:** You see Jomon Tribes (3) as neutral, and Jomon Tribes (3) sees you as enemy

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| **You**, Xu Fu (1) | Jomon Tribes (3) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |
| Jomon Tribes (2) | **You**, Xu Fu (1) | enemy | neutral | The owner: "Red can be neutral". The villages have no soldier and train none. |

On the map for **You**, Xu Fu (1):

- (82, 2): Xu Fu
- (61, 81): Blind Lame Priest
- (12, 6): Blind Lame Priest

On the map for Jomon Tribes (2):

- (30, 24): 78 House, 4 Barracks, 3 Market, 2 Dock, 2 Granary, 2 Storage Pit, Government Center, Temple, Town Center, Watch Tower
- (43, 63): 5 House

On the map for Jomon Tribes (3):

- (41, 16): 10 Axeman, 7 Scout, 5 Slinger, Chieftain
- (78, 33): 6 Bowman, 4 Slinger
- (54, 39): 7 Axeman, 2 Slinger
- (24, 18): 2 Axeman, 2 Scout, 2 Slinger
- (11, 54): 4 Axeman
- (42, 69): 4 Slinger
- (13, 42): 2 Axeman, 2 Slinger
- (12, 4): Temple

Gaia, meant for you and for no computer player:

- (7, 55): 3 House, Archery Range, Barracks, Storage Pit
- (91, 80): 2 Axeman
- (61, 70): Light Transport

Gaia, and owned by whoever captures it:

- (53, 13): Ruins
- (43, 66): Ruins

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Xu Fu (1) | Tool Age | Town Center |
| Jomon Tribes (2) | Tool Age to Iron Age | nothing |
| Jomon Tribes (3) | Tool Age to Iron Age | nothing |

No counterpart in Return of Rome:

- The Blind Lame Priest: an ordinary Priest stands in

## 3. Victory and defeat

**You win** when this is true:

- the Chieftain of Jomon Tribes (3) at (53, 9) is destroyed

The file also counts conquest, but it gives you no enemy, so it does not say who would have to fall. Whether it wins with us is in [the rules](../README.md#comfort).

**You lose** when you are defeated, or when one of these reaches its goal:

- Jomon Tribes (2): Xu Fu (1) has no Axeman left; and Xu Fu (1) has no Slinger left; and Xu Fu (1) has no Bowman left; and Xu Fu (1) has no Clubman left; and Xu Fu at (82, 2) is destroyed


Read from the original with the SHA-256 `c5df2514fddf7112992ce91ca572ab1cce8c07be139ea76e054dd38056222009`.

<!-- End of the facts. The rest is written by hand. -->

### Won and lost otherwise than the file says

- You lose at once when Xu Fu dies, whoever else is alive. The owner saw it. The file asks besides that you have no Axeman, Slinger, Bowman and Clubman left.

### Differences from the original

- An objective says from the start that Xu Fu must survive, and a message says why when he dies. The mission ends 8 seconds later, so that the message can be read ([our_words.json](../../src/ror_missions/our_words.json)).
- To defeat both tribes is no way of its own: you can never build here ([the rule](../README.md#comfort)). The chieftain is the goal.
- The two Blind Lame Priests do not exist in Return of Rome. Ordinary Priests stand in.
- You see both tribes as neutral, and they see you as an enemy. Yellow is your enemy here both ways, because your units would not fight back in Return of Rome.
- **Red is neutral both ways**, by the owner's word: "Red can be neutral". It stays the ally of yellow, and the death of Xu Fu still wins for it.
- **Red trains nothing.** The file gives it no soldier, and ours gives it none either. Its script orders nothing.
- **The two Blind Lame Priests and the Light Transport wait for you as nobody's.** In the file the Priests are yours from the start, and the Transport is nobody's. The owner: "The transport and 2 priests should be gaia units as well". A Priest is yours when a villager, a soldier or a Priest of yours is within 4 tiles of him. The Transport comes by the game's own way, when something of yours sees it: a Priest who has joined does, from 11 tiles away.
- **A camp of nobody with a building** comes to you as a whole, when something of yours comes within 4 tiles of anything in it. A trigger does it ([Gaia](../README.md#gaia)).
- **Without a Transport** ([the rule](../README.md#losing-something-that-you-need)): the mission is lost when the Light Transport that joins you is gone and nothing of yours stands on the chieftain's island. While somebody stands there, the message says only that no Transport is left. The Priest at (12, 6) is on that island, but while he belongs to nobody he does not count, and without a Transport nobody can come to him.

## 4. Intended behaviour

Status: proposed

### Jomon Tribes (2), red, Yamato

- **Goal** (shown): Kill Xu Fu and his soldiers.
- **Does** (shown): Owns the villages, with 83 Houses and four Barracks. Nobody works or fights there at the start.
- **Does** (described, Full guide): Its empty Barracks and Archery Range in the west become yours when you come, and you can train Archers there.
- **Settings** (assumed): first attack none; size none; target nobody; never trains, attacks or goes looking for you.

### Jomon Tribes (3), yellow, Yamato

- **Goal** (shown): Protect the chieftain.
- **Does** (shown): 59 soldiers in seven groups on the island, the largest around the chieftain at (53, 9).
- **Does** (assumed): Guard at every place.
- **Does** (described, Full guide): Follows a single shooter out of its place, so you can lure one group after the other to the Priest who heals you.
- **You** (shown): Use the hills. Xu Fu cannot do it alone, so find the two disciples who can heal him. Each waits as nobody's until you come to him.
- **Settings** (assumed): first attack none; size none, all stand guard; target who comes near; never moves the chieftain.

**Watch in the original:** who comes for Xu Fu at the start, if anybody.

## 5. Open doubts and known faults

- **A neutral red is not seen in the game.** Its Watch Tower is all that could fight, and nobody has seen what it does to a neutral ([try 114](../../tries.md#what-the-tests-answer)). Nor whether your soldiers attack its villages by themselves, which they must not ([try 115](../../tries.md#what-the-tests-answer)), or whether the death of Xu Fu still ends the game when its winner is neutral ([try 116](../../tries.md#what-the-tests-answer)).
- **Since 2026-12-27 the town that you find looks like your own**, in architecture and age: its buildings are made anew as yours, and the chat names each one. Walls keep the look of nobody ([Gaia](../README.md#gaia)). Not seen in this mission.
- **When something joins you**, a message in the middle of the screen says so: "A village has joined you", "Axemen have joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Both were seen in the game on 2026-12-28. The Priests and the Light Transport get the same message ("A Blind Lame Priest has joined you"), not yet seen in the game.
- **Seen in the game on 2026-12-28:** the campaign screen, the slide with its voice before and after, and the view on Xu Fu. Both villages and the Axemen join. No attack came until 14:23. It is won by the Chieftain and lost with Xu Fu, and mission 2 opens after the win. The two Priests were yours from the start then, and so was the Transport.
- **The southern Priest stands in a closed grove** of 11 tiles at (61, 81), as in the original. You reach its edge from the north-east, around (63, 77), which is within 4 tiles of him. Whether that is near enough for him to heal from there is not seen.
- **Yellow's Temple stands 1.6 tiles from the northern Priest.** Yellow runs the script that stands still, which takes nothing of nobody and has no Priest, and its nearest soldier is 17 tiles away. Not seen in the game ([try 120](../../tries.md#what-the-tests-answer)).
