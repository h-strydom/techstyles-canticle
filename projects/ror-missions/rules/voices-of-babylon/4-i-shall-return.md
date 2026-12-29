# I Shall Return

[Voices of Babylon](../README.md), mission 4.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 9af5d2c2598faa10 -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Babylonians (1) | blue | Babylonian | Iron Age | 50 (ours 200) | 450, 550, 300, 150 |
| Elamites (2) | red | Assyrian | Iron Age | 50 (ours 200) | 500, 500, 500, 450 |

- You: neutral towards Elamites (2)

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| **You**, Babylonians (1) | Elamites (2) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |
| Elamites (2) | **You**, Babylonians (1) | neutral | enemy | A fight from the start. Neutral soldiers fight on sight in Return of Rome, and no peace is offered here. |

On the map for **You**, Babylonians (1):

- (14, 35): 7 Composite Bowman, 7 House, 3 Cavalry, 3 Guard Tower, 2 Stone Thrower, Market
- (21, 57): 5 Villager, 3 Composite Bowman
- (23, 86): Dock, Light Transport
- 42 pieces of Fortified Wall, (0, 30) to (24, 63)
- 6 pieces of Medium Wall, (9, 40) to (9, 45)

On the map for Elamites (2):

- (47, 22): 13 House, 13 Improved Bowman, 8 Heavy Cavalry, 5 Catapult, 3 Villager, 2 Sentry Tower, Town Center
- (42, 46): 3 Improved Bowman, Catapult
- (57, 19): Sentry Tower

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Babylonians (1) | Iron Age | nothing |
| Elamites (2) | Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- Elamites (2) is defeated

**You lose** when you are defeated.


Read from the original with the SHA-256 `26796758efcbd83ce975c58a7661c92bdef90cb8be3feaa942e0b72b1e5095cf`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- Both sides are neutral in the file. They are enemies from the start here, because neutral units do not fight in Return of Rome, and the whole mission is the attack of the Elamites.
- **Our landing knows one beach.** A script cannot search for one, so the soldiers always go ashore at the same place, on the west shore of the far land, south of the old city. In the original the computer may choose.

## 4. Intended behaviour

Status: proposed

### Elamites (2), red, Assyrian

- **Goal** (shown): Take Babylon.
- **Does** (shown): Marches on the city with 30 soldiers and Catapults at the start. That is far more than you have.
- **Does** (seen): Attacks your second town only when it finds it, and only later on.
- **Does** (described, Full guide and Campaign guide): Before that it takes Babylon. Its soldiers attack the old city at the start, and nothing you have stops them.
- **Does** (described, Full guide and Campaign guide): Crosses the water with War Galleys, Triremes and transports full of soldiers.
- **You** (shown): Save what you can, flee by ship or down the river, build up elsewhere, and come back.
- **Does** (assumed): Whoever a ship has landed and has nothing left to do goes on to your nearest building or person on that land. On Hard on 2026-12-28 they stood still once your town there had fallen.
- **Does** (assumed): A Stone Thrower of theirs that stays still for about a minute with something of yours about 12 tiles away is told to attack it. On Hard on 2026-12-28 the first crew never left its beach, and why is not known.
- **Does** (assumed): Their warships wait off the beach, so that no hull shuts the landed in. Seen on Hard on 2026-12-28: a War Galley lay across the way out, and they stood.
- **Does** (assumed): Once they know of a building or person of yours near their landing, their warships attack from the water nearest to it that is not the beach.
- **Settings** (assumed): first attack minute 4, which is the first wave of the script, with 22 on foot and horse against Babylon, while the armies on the map fight from the first seconds; size 6 to 14 after it, and from minute 25 a transport with up to 5 soldiers and its warships; target your buildings and villagers, and the new coast for the transport; never leaves its town without guards.

## 5. Open doubts and known faults

- The way to your new town goes by ship, so this mission needs a landing. Our orders to transports landed nobody in earlier tests ([F-0013](../../../../research/findings/F-0013-transports-do-not-land-by-order.md)). The build has a landing all the same, which has been seen in a copy of this mission and not yet in the mission itself. See [the list](../README.md#landings).
- Who starts the first fight is settled: red attacks Babylon at the very start, as the guides say, and the owner agrees. What he saw stays true for your second town.
- Where you build your new town is your choice, and the landing does not follow it. Is the chosen beach near enough to where one settles?
- The Elamites have no Dock and no ship at the start. They must build both before they can cross.
- **The build's choice:** the Elamites' ship goes to (57, 22), beside their town, as soon as their Dock has built it.
- **Our choice:** the first wave of the script leaves in minute 4 (6 on Standard, 3 on Hard). It does not give you that long: the armies meet in the first seconds, as the guides say that red attacks at the very start. Seen on 2026-12-27 when nobody gives an order: of your 18 soldiers 9 live after 25 seconds, 5 after 1:45 and 1 after 4:03. So the people who are to flee must go at once.
- The file has no Dock for the Elamites, so their script builds one. It first failed in [the suite](../../tries.md), and a later test on 2026-12-27 showed why: a computer player builds a Dock only on a beach that somebody of his has seen. The Elamites start beside one. In a mission it is not seen yet.
- **Seen in the game on 2026-12-27:** the armies fight early, and in a copy of the mission the landing came off.
- **Seen in the game on 2026-12-28, on Hard:** five men are ashore at about 21:10 and all inland 20 seconds later, no ship in their way. A Town Center at (69, 82) without defence is gone at 23:56, and four villagers 20 tiles from it at 25:07. The ships killed people at the shore, but were not seen to harm that Town Center, which stands 12 tiles inland.
- **Open:** two landed Stone Throwers stood from 30:50 to 38:12 with nothing of yours near and read action 610, not idle, so no rule freed them.
