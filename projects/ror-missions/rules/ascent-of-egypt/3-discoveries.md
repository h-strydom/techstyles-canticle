# Discoveries

[Ascent of Egypt](../README.md), mission 3.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: 8a4e64b42ad28285 -->

## 1. Factions

Map: 48 x 48 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Your Tribe (1) | blue | Egyptian | Stone Age | 50 | 200, 200, 0, 100 |
| Libyans (2) | red | Egyptian | Stone Age | 50 | 200, 200, 0, 100 |

- You: enemy of Libyans (2)

On the map for **You**, Your Tribe (1):

- (16, 13): Town Center, Villager

On the map for Libyans (2):

- (15, 33): Clubman, Scout
- (38, 3): Clubman

Gaia, and owned by whoever captures it:

- (9, 34): Discovery
- (3, 7): Discovery
- (28, 24): Discovery
- (42, 6): Discovery
- (40, 40): Discovery

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Your Tribe (1) | Stone Age | Dock, Barracks |
| Libyans (2) | Stone Age to Iron Age | nothing |

The limits are these buildings and ages. By [the tree of the original](../README.md#technology), this goes with them:

- **You**, Your Tribe (1): Also gone. People, ships, walls and towers: Fishing Boat, Trade Boat, Clubman.

No counterpart in Return of Rome:

- A Discovery: Return of Rome does not count it, so a trigger sees who comes near

## 3. Victory and defeat

**You win** when this is true:

- hold 5 Discoveries

To defeat every enemy does not win by itself.

**You lose** when you are defeated, or when one of these reaches its goal:

- Libyans (2): hold 5 Discoveries


Read from the original with the SHA-256 `5b6c333330c852c4bfd6ffb8b8501a00c2951abdcd913b4e6e01e6e18ae675c5`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- A Discovery: Return of Rome has the object, but in the owner's playtest its count stayed at 0. A trigger sees who comes near, and counts for each player. How near one must come in the original is not known, and we take 2 tiles.

## 4. Intended behaviour

Status: proposed

### Libyans (2), red, Egyptian

- **Goal** (shown): Find all five Discoveries before you do. That is their victory.
- **Does** (shown): Starts with two Clubmen and one Scout, and no villager and no building.
- **Does** (assumed): The Scout walks from one Discovery to the next. The Clubmen fight explorers who come near them.
- **You** (shown): Train villagers and explore in a group, because lions, crocodiles and Libyans attack single ones.
- **Settings** (assumed): first attack none; size 1 to 2; target explorers near them; never your Town Center.
- **Difficulty** (assumed): It has no economy, so only its pace changes. On Standard the Scout sets off in minute 6 and waits 3 minutes at each Discovery. On Moderate it sets off in minute 4 and waits a minute and a half. On Hard it does not wait. So that you still have a chance, it sets off there in minute 5.

**Watch in the original:** how fast the Scout finds the Discoveries, and in which order. Whether you can hold a Discovery that they have also found.

## 5. Open doubts and known faults

- In the game of 1997 the Libyans had a Town Center and one Scout who mostly stayed near it. The mission of AoE1 DE gives them no Town Center, and asks them to find the Discoveries.
- One guide says that you also win by defeating the Libyans. The file says no, and the owner agreed that it does not win here, because it would skip the search.
- Our script knows where the five Discoveries lie, and sends the Scout to the nearest one first. So only its pace leaves you time. Its way is about 120 tiles. By our reckoning it has all five at about 6:30 on Hard, at 11:30 on Moderate, and at about 19:00 on Standard, and then you lose. Nobody has measured it.
