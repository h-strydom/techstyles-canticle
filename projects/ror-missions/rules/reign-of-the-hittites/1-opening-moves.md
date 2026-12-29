# Opening Moves

[Reign of the Hittites](../README.md), mission 1.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 7470afef8d8cada7 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Hittites (1) | blue | Hittite | Stone Age | 50 (ours 200) | 1000, 1000, 400, 0 |
| Hurrians (2) | red | Assyrian | Tool Age | 50 (ours 200) | 50, 250, 250, 0 (ours 400, 500, 250, 0) |
| Hattians (3) | yellow | Assyrian | Stone Age | 50 (ours 200) | 250, 250, 500, 0 |

- You: enemy of Hurrians (2), Hattians (3)
- Hurrians (2): neutral towards Hattians (3)

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| Hurrians (2) | Hattians (3) | neutral | ally | Computer players who should live in peace are allies, because neutral soldiers fight on sight. |
| Hattians (3) | Hurrians (2) | neutral | ally | Computer players who should live in peace are allies, because neutral soldiers fight on sight. |

On the map for **You**, Hittites (1):

- (12, 95): 2 Priest, Granary, Storage Pit

On the map for Hurrians (2):

- (106, 47): 4 House, 2 Sentry Tower, Archery Range, Barracks, Dock, Granary, Stable, Storage Pit
- (82, 99): 2 Sentry Tower, 2 Villager, Archery Range, Barracks, Granary, Market, Stable, Storage Pit, Town Center
- (105, 104): 6 House, Sentry Tower

On the map for Hattians (3):

- (85, 19): 2 House, 2 Villager, Dock, Fishing Boat, Granary, Storage Pit
- (21, 18): 2 House, 2 Villager, Clubman, Granary, Town Center
- (38, 63): 2 Villager, House, Storage Pit
- (28, 71): House

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Hittites (1) | Stone Age to Bronze Age | nothing |
| Hurrians (2) | Tool Age to Iron Age | nothing |
| Hattians (3) | Stone Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- Hattians (3) is defeated
- Hurrians (2) is defeated

**You lose** when you are defeated.


Read from the original with the SHA-256 `670536d9d2cef08fbf518ba93a86b5ddf2ac124bf54aaa40a603dd3664226d40`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **A stronger start.** The owner, 2026-12-28, of the enemies who start about as poor as those of Colonization of Ionia: "Yes, all but Greece 1". The Hurrians get 8 villagers and 3 Farms more, and 350 food and 250 wood by a trigger. All of it stands on free ground, and nothing of the original moves.
- The Hurrians and the Hattians are neutral to each other. Here they are allies, because neutral soldiers fought on sight in [a rehearsal](../../tries.md#what-the-rehearsal-showed) of Return of Rome.

## 4. Intended behaviour

Status: approved

### Hurrians (2), red, Assyrian

- **Goal** (assumed): Wipe out the Hittites. They are the stronger of the two opponents, and you should expect them at your narrow places.
- **Does** (assumed): Has two villagers, 50 food and no soldier at the start, so it builds its economy first. It trains from the Barracks, the Archery Ranges and the Stables of both towns, and attacks by land.
- **You** (shown): Towers and walls at narrow places wear its attacks down, before you go forward.
- **Settings** (assumed): first attack minute 12; size 6 to 12; target your nearest building; never by ship, and never with its towns left empty.

### Hattians (3), yellow, Assyrian

- **Goal** (shown): Live on. This is the weak people whose villagers you take.
- **Does** (shown): Works with two villagers at each of three places. One Clubman is all it has.
- **Does** (assumed): Builds a Barracks and a few Clubmen. They walk to a villager who is attacked or converted.
- **You** (shown): Be quick. The pair at (38, 63) is nearest to your Priests and far from the town.
- **Settings** (assumed): first attack none; size 1 to 6; target whoever attacks a villager; never your settlement.

**Watch in the original:** when the Hurrians first come, and by which road.

**Proposed, and not approved yet.** The wiki and guides add this. Nothing of it is built before the owner accepts it.

- Hattians (3) (described, Wiki excerpt): They come to your settlement after some time, when you took only one or two villagers and left. *Settings* would be: first attack minute 15; size 1 to 6 Clubmen. The approved ones say that they never come.
- Hattians (3) (described, Full guide): Three or four Clubmen stand there when your Priests arrive, and the Barracks trains more. Villagers may gang up on a Priest.
- Hurrians (2) (described, Wiki excerpt): They come mostly with infantry.

## 5. Open doubts and known faults

- When both Priests are dead before the first villager is yours, you can no longer win. The file calls that no defeat. See [the general rule](../README.md#losing-something-that-you-need).
