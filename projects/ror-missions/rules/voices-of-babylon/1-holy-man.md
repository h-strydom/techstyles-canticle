# Holy Man

[Voices of Babylon](../README.md), mission 1.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: fa3ec132d75a8d8e -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Babylonians (1) | blue | Babylonian | Stone Age | 50 (ours 200) | 50, 320, 0, 0 |
| Sumerians (2) | red | Sumerian | Stone Age | 50 (ours 200) | 500, 2000, 200, 200 |
| Akkadians (3) | yellow | Babylonian | Stone Age | 50 (ours 200) | 200, 200, 200, 200 (ours 1200, 250, 200, 200) |

- You: neutral towards Sumerians (2), Akkadians (3)
- Sumerians (2): neutral towards Akkadians (3)

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| **You**, Babylonians (1) | Sumerians (2) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |
| Sumerians (2) | **You**, Babylonians (1) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |
| **You**, Babylonians (1) | Akkadians (3) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |
| Akkadians (3) | **You**, Babylonians (1) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |
| Sumerians (2) | Akkadians (3) | neutral | ally | Computer players who should live in peace are allies, because neutral soldiers fight on sight. |
| Akkadians (3) | Sumerians (2) | neutral | ally | Computer players who should live in peace are allies, because neutral soldiers fight on sight. |

On the map for **You**, Babylonians (1):

- (4, 88): Priest

On the map for Sumerians (2):

- (17, 19): 4 Axeman, 3 House, 3 Villager, Barracks, Town Center

On the map for Akkadians (3):

- (83, 81): 3 House, 3 Villager, Town Center

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Babylonians (1) | Stone Age to Bronze Age | nothing |
| Sumerians (2) | Stone Age to Bronze Age | nothing |
| Akkadians (3) | Stone Age to Bronze Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- Akkadians (3) is defeated
- Sumerians (2) is defeated

**You lose** when you are defeated.


Read from the original with the SHA-256 `ff70b3bc6a4a1ca5af816c7ca0e1caa867f5b2683c4c01a6fd2b0d14e8538acc`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **A stronger start.** The owner, 2026-12-28, of the enemies who start about as poor as those of Colonization of Ionia: "Yes, all but Greece 1". The Akkadians get 4 villagers, a Storage Pit and a Granary more, and 50 wood by a trigger. All of it stands on free ground, and nothing of the original moves. On Easy a trigger takes some of the added villagers away at the start, so that the Akkadians begin with 4.
- **The Akkadians attack from the Stone Age** (#4310). In the original they train nobody there. Here they train a few Clubmen, keep none at home as guards, and begin with 1200 food: enough for their villagers, the Clubmen and the Tool Age, after which they farm. In the game on Hard they stood at 15 food for seven minutes beside gazelles that nobody hunted, and four Clubmen waited at their Barracks.
- **You and both towns are enemies from the first second** (the owner, 2026-12-29: "Babylon 1: start as enemies"). Everybody is neutral in the original, where you can attack a neutral player as he is. So your Priest converts at once, and a town's soldiers attack him when he comes within their sight. The towns are allies of each other, because neutral soldiers fight on sight in Return of Rome ([rehearsal](../../tries.md#what-the-rehearsal-showed)).

## 4. Intended behaviour

Status: proposed

### Sumerians (2), red, Sumerian

- **Goal** (shown): Stay free of Babylon.
- **Does** (shown): The stronger town, with four Axemen, a Barracks and much wood.
- **Does** (described, Wiki excerpt and Campaign guide): Comes by itself. First a single Axeman looks around, and then raids follow, on foot through the ford.
- **Does** (described, Full guide and Forum): Goes to the Bronze Age early, with Chariots, Chariot Archers and many Priests.
- **Does** (described, Wiki excerpt): Builds no ships.
- **You** (shown): Leave it for later.
- **Settings** (assumed): first attack minute 12, counted from the start; size 1 to 8, so that a single Axeman comes first; target your villagers and buildings; never by ship. A wave that sees nobody looks where you may be: each goes to the next of the corner where your Priest starts, the east near the Akkadians, and the ford.

### Akkadians (3), yellow, Babylonian

- **Goal** (shown): Stay free of Babylon.
- **Does** (shown): The weaker town in the east, with three villagers and no soldier and no Barracks.
- **Does** (described, Wiki excerpt and Forum): Trains no soldiers in the Stone Age. When you convert a villager in sight of others, they come at the Priest together.
- **Does** (described, Full guide): Gives up when enough of its villagers are yours.
- **You** (shown): Convert its villagers first. They are your way to a base.
- **Does** (assumed): Weak town. It keeps the shares of its settings.
- **Settings** (assumed): first attack minute 8, counted from the start; size 2 to 5; target your villagers and buildings; never by ship. A wave that sees nobody looks near their own town first, then where your Priest starts. They build a Market, so that they can farm.

**Watch in the original:** in which minute the first Sumerians (red) come, and whether they come although you left them alone.

## 5. Open doubts and known faults

- The four Axemen of the Sumerians stand at (7, 22), 66 tiles from where your Priest starts, and three of them stay as guards. Nobody is sent toward him before the first wave, which marches to his starting corner at minute 12 (Moderate).
- Where you settle is your choice, and nobody tells the towns. The three places that their waves look at are our choice.
- You start with a single Priest. When he dies before the first villager, nothing is left and you are defeated.
- The Akkadians train Bowmen from the Tool Age on. Until then Clubmen are all they have.
- Not built: that the Akkadians come at your Priest together when you convert, and give up when enough of their villagers are yours. A script cannot see either. What their villagers do then is what the game does.
