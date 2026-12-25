# Opening Moves

[Reign of the Hittites](../README.md), mission 1.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 599895855266e3b6 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|
| **You**, Hittites (1) | Hittite | Stone Age | 50 | 1000, 1000, 400, 0 |
| Hurrians (2) | Assyrian | Tool Age | 50 | 50, 250, 250, 0 |
| Hattians (3) | Assyrian | Stone Age | 50 | 250, 250, 500, 0 |

- You: enemy of Hurrians (2), Hattians (3)
- Hurrians (2): neutral towards Hattians (3)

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
| **You**, Hittites (1) | Stone Age to Bronze Age | Wonder |
| Hurrians (2) | Tool Age to Iron Age | nothing |
| Hattians (3) | Stone Age to Iron Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- Hattians (3) is defeated
- Hurrians (2) is defeated

**You also win** when this is true: all enemies are defeated.

**You lose** when you are defeated.

Read from the original with the SHA-256 `670536d9d2cef08fbf518ba93a86b5ddf2ac124bf54aaa40a603dd3664226d40`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: proposed

### Hurrians (2)

- **Goal** (shown): Wipe out the Hittites. They are the stronger of the two opponents, and you should expect them at your narrow places.
- **Does** (assumed): Has two villagers, 50 food and no soldier at the start, so it builds its economy first. It trains from the Barracks, the Archery Ranges and the Stables of both towns, and attacks by land.
- **Never** (assumed): Leaves its towns empty. The five Sentry Towers and some soldiers stay at home.
- **You** (shown): Towers and walls at narrow places wear its attacks down, before you go forward.
- **Settings** (assumed): first attack minute 12; size 4 to 12; target your nearest building; never by ship.

### Hattians (3)

- **Goal** (shown): Live on. This is the weak people whose villagers you take.
- **Does** (shown): Works with two villagers at each of three places. One Clubman is all it has.
- **Does** (assumed): Builds a Barracks and a few Clubmen. They walk to a villager who is attacked or converted.
- **You** (shown): Be quick. The pair at (38, 63) is nearest to your Priests and far from the town.
- **Settings** (assumed): first attack none; size 1 to 6; target whoever attacks a villager; never your settlement.

**Watch in the original:** when the Hurrians first come, by which road and with what. Whether the Hattians ever attack, and what they do when a villager is converted.

## 5. Open doubts and known faults

- Can a converted villager found a Town Center in the Stone Age ([try 3](../../tries.md))?
- Do two Priests, a Granary and a Storage Pit count as a living player ([try 2](../../tries.md))?
- When both Priests are dead before the first villager is yours, you can no longer win. The file calls that no defeat.
- Nobody played the old version to its end, as far as the records say.
