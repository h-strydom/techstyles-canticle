# Holy Man

[Voices of Babylon](../README.md), mission 1.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 20bbfbba54153875 -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Babylonians (1) | blue | Babylonian | Stone Age | 50 (ours 200) | 50, 320, 0, 0 |
| Sumerians (2) | red | Sumerian | Stone Age | 50 (ours 200) | 500, 2000, 200, 200 |
| Akkadians (3) | yellow | Babylonian | Stone Age | 50 (ours 200) | 200, 200, 200, 200 (ours 200, 250, 200, 200) |

- You: neutral towards Sumerians (2), Akkadians (3)
- Sumerians (2): neutral towards Akkadians (3)

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| Sumerians (2) | **You**, Babylonians (1) | neutral | ally | They see you as their ally until war, so they leave your lone Priest alone. You see them as neutral. |
| Akkadians (3) | **You**, Babylonians (1) | neutral | ally | They see you as their ally until war, so they leave your lone Priest alone. You see them as neutral. |
| Sumerians (2) | Akkadians (3) | neutral | ally | Computer players who should live in peace are allies, because neutral soldiers fight on sight. |
| Akkadians (3) | Sumerians (2) | neutral | ally | Computer players who should live in peace are allies, because neutral soldiers fight on sight. |
| **You**, Babylonians (1) | Sumerians (2) | neutral | enemy later | War begins in the mission, by a trigger. The original has none, because a neutral player is attacked as he is. |
| Sumerians (2) | **You**, Babylonians (1) | neutral | enemy later | War begins in the mission, by a trigger. The original has none, because a neutral player is attacked as he is. |
| **You**, Babylonians (1) | Akkadians (3) | neutral | enemy later | War begins in the mission, by a trigger. The original has none, because a neutral player is attacked as he is. |
| Akkadians (3) | **You**, Babylonians (1) | neutral | enemy later | War begins in the mission, by a trigger. The original has none, because a neutral player is attacked as he is. |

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
- **You are no ally of the towns, and they are yours.** Everybody is neutral in the original. In [a rehearsal](../../tries.md#what-the-rehearsal-showed) of Return of Rome neutral soldiers fought on sight, so each town sees you as an ally until its war begins, and leaves your lone Priest alone. You see them as neutral, so your Priest converts at once: a Priest cannot convert an ally. When [one side only](../README.md#players-who-are-neutral) calls the other an ally, the other one still attacks. So your own soldiers, once you have some, attack the men of a town that is still at peace with you as soon as they meet them, and that begins its war. Set it to Ally in the window for diplomacy when you do not want that. The towns are allies of each other.
- **War begins with one town** when you convert or destroy something that it has at the start, when your first man comes from its half of the map (the west is the Sumerians', the east the Akkadians') and is none who stood there from the start, or when you set it to enemy yourself. The Sumerians also begin it, a minute before their first wave. The original does not have this, because there a neutral player is attacked as he is.
- **A hint of ours** says how war begins: "To go to war with the Sumerians or the Akkadians, convert one of theirs, or set them to Enemy." The original does not have it.

## 4. Intended behaviour

Status: proposed

### Sumerians (2), red, Sumerian

- **Goal** (shown): Stay free of Babylon.
- **Does** (shown): The stronger town, with four Axemen, a Barracks and much wood.
- **Does** (described, Wiki excerpt and Campaign guide): Comes by itself. First a single Axeman looks around, and then raids follow, on foot through the ford.
- **Does** (described, Full guide and Forum): Goes to the Bronze Age early, with Chariots, Chariot Archers and many Priests.
- **Does** (described, Wiki excerpt): Builds no ships.
- **You** (shown): Leave it for later.
- **Settings** (assumed): first attack minute 12, or 5 minutes after you begin the war when that is sooner; size 1 to 8, so that a single Axeman comes first; target your villagers and buildings; never by ship. A wave that sees nobody looks where you may be: each goes to the next of the corner where your Priest starts, the east near the Akkadians, and the ford.

### Akkadians (3), yellow, Babylonian

- **Goal** (shown): Stay free of Babylon.
- **Does** (shown): The weaker town in the east, with three villagers and no soldier and no Barracks.
- **Does** (described, Wiki excerpt and Forum): Trains no soldiers in the Stone Age. When you convert a villager in sight of others, they come at the Priest together.
- **Does** (described, Full guide): Gives up when enough of its villagers are yours.
- **You** (shown): Convert its villagers first. They are your way to a base.
- **Does** (assumed): Weak town. It keeps the shares of its settings.
- **Settings** (assumed): first attack minute 8 after you begin the war; size 2 to 5; target your villagers and buildings; never before you begin the war. A wave that sees nobody looks near their own town first, then where your Priest starts. They build a Market, so that they can farm.

**Watch in the original:** in which minute the first Sumerians (red) come, and whether they come although you left them alone.

## 5. Open doubts and known faults

- Where you settle is your choice, and nobody tells the towns. The three places that their waves look at are our choice.
- You start with a single Priest. When he dies before the first villager, nothing is left and you are defeated.
- A villager or soldier whom a town trains is named by no trigger. After your first man, converting or killing only such ones of the other town begins no war with it, until you take or destroy something that it had at the start.
- For the same reason only the half of the map says whose your first man is when he was trained later. A Sumerian of that kind converted in the east begins war with the Akkadians in place of the Sumerians, and an Akkadian in the west the other way round. A trigger cannot see whom a convert belonged to, and we found no cheap way around it.
- **Not seen in the game:** that your Priest converts while the town calls you an ally (seen with a Priest of ours in the suite, not in this mission), and that he converts nobody by himself before you send him.
- The Akkadians train Bowmen from the Tool Age on, so that they have no soldier in the Stone Age (Wiki excerpt).
- Not built: that the Akkadians come at your Priest together when you convert, and give up when enough of their villagers are yours. A script cannot see either. What their villagers do then is what the game does.
- **Seen in the game on 2026-12-27:** the war came at 11:15.
