# The Canyon of Death

[Yamato, Empire of the Rising Sun](../README.md), mission 5.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 0d21575ae692ca44 -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Prince Shotoku (1) | blue | Yamato | Iron Age | 50 (ours 200) | 0, 0, 0, 0 |
| Mononobe (2) | red | Yamato | Bronze Age | 50 (ours 200) | 0, 0, 0, 0 |

- You: neutral towards Mononobe (2)

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| **You**, Prince Shotoku (1) | Mononobe (2) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |
| Mononobe (2) | **You**, Prince Shotoku (1) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |

On the map for **You**, Prince Shotoku (1):

- (81, 83): 6 Cavalry, 4 Composite Bowman, 4 Horse Archer, 4 Short Swordsman, Prince Shotoku

On the map for Mononobe (2):

- (47, 54): 12 Composite Bowman, 8 Short Swordsman, 6 Sentry Tower, 3 Improved Bowman, 2 Axeman, 2 Bowman, 2 Horse Archer, 2 Stone Thrower
- (44, 14): 8 Composite Bowman, 7 Phalanx, 4 Horse Archer, 2 Cavalry, 2 Stone Thrower, Guard Tower, Sentry Tower
- (86, 34): 4 Composite Bowman, 2 Sentry Tower, Stone Thrower
- (82, 6): 4 Short Swordsman, 3 Sentry Tower
- (21, 60): 4 Composite Bowman, Horse Archer, Sentry Tower
- (91, 63): 2 Axeman, Bowman
- (71, 34): Composite Bowman, Horse Archer
- (59, 84): 2 Bowman
- (29, 13): Guard Tower
- 10 pieces of Medium Wall, (15, 57) to (15, 66)

Gaia, meant for you and for no computer player:

- (1, 38): 4 Composite Bowman, 3 Cavalry, 3 Horse Archer, 2 Priest, 2 Stone Thrower
- (6, 73): 2 Heavy Transport

Gaia, and owned by whoever captures it:

- (48, 12): Artifact

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Prince Shotoku (1) | Iron Age | nothing |
| Mononobe (2) | Bronze Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- the Artifact at (48, 12) is brought into (0, 32) to (7, 46)

To defeat every enemy does not win by itself.

**You lose** when you are defeated.


Read from the original with the SHA-256 `4f1ca27c1614b8a2856bd18ac6f2c4ab5e120a861a36c0bf4a37a94c6a3b70d2`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **Your Horse Archers and Composite Bowmen do 5 more damage to buildings,** walls and towers, also Heavy Horse Archers. Only here (the owner, 2026-12-31; [comfort.md](../../comfort.md)).
- Both sides are neutral in the file. They are enemies from the start here, because neutral units do not fight in Return of Rome.
- **Without a Transport** ([the rule](../README.md#losing-something-that-you-need)): the mission is lost when both Heavy Transports are gone and the Artifact is not on the island of the goal. There is no case that stays open.

## 4. Intended behaviour

Status: proposed

### Mononobe (2), red, Yamato

- **Goal** (shown): Keep the relic at (48, 12).
- **Does** (shown): 70 soldiers and five Stone Throwers in eight posts in the canyon, with 15 towers. It cannot grow.
- **Does** (assumed): Guard at every post. The largest post, in the middle, can be passed.
- **Does** (described, Wiki excerpt): On easy levels soldiers follow you, each at his own pace, so that you can beat them one by one.
- **Difficulty** (described, Wiki excerpt): On hard levels an attack calls the neighbours. They walk to the place where they last saw you.
- **You** (shown): Choose your fights, because you need not beat everybody. Look for friends on the way.
- **Settings** (assumed): first attack none; size one post; target who comes near; never marches. On Hard, when somebody of yours comes within 10 tiles of a post, whoever does nothing within 20 tiles of it comes there, once until it has had 30 seconds of peace. Who came goes back once his own post and those that he helps have had 30 seconds of peace. The guard of the relic and the two soldiers of the post at (28, 87) never leave, and nobody comes across the cliffs. Below Hard nobody is called.

## 5. Open doubts and known faults

- The mission asks for the Artifact in the flagged area only. To defeat the Mononobe does not win, in the original and with us: you can never build here ([the rule](../README.md#comfort)).
- When Prince Shotoku falls, the file says nothing.
- **When something joins you**, a message in the middle of the screen says so: "Soldiers have joined you", "Heavy Transports have joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
- **Seen in the game on 2026-12-28:** it can be won and lost, without a script error. To defeat all enemies won then, and no longer does.
