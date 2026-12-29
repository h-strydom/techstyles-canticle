# Discoveries

[Ascent of Egypt](../README.md), mission 3.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: b0c31ad341dc8e1b -->

## 1. Factions

Map: 48 x 48 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Your Tribe (1) | blue | Egyptian | Stone Age | 50 (ours 200) | 200, 200, 0, 100 |
| Libyans (2) | red | Egyptian | Stone Age | 50 (ours 200) | 200, 200, 0, 100 |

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

- The story and the narrator tell of a white horse. The slides keep the words, and a message and the hints say that here it is a stone circle ([our_words.json](../../src/ror_missions/our_words.json)).
- A Discovery: Return of Rome has the object, but in the owner's playtest its count stayed at 0. A trigger sees who comes near, and counts for each player. How near one must come in the original is not known. We take 3 tiles, because the ruins that stand for it fill the nearest ones.

## 4. Intended behaviour

Status: approved

### Libyans (2), red, Egyptian

- **Goal** (shown): Find all five Discoveries before you do. That is their victory in the file.
- **Does** (shown): Starts with two Clubmen and one Scout, and no villager and no building.
- **Does** (seen): Only guards. The owner, 2026-12-26: "The AI is completely docile in this mission they just act as guards." Nobody searches for a Discovery, so their victory does not come.
- **Does** (described, Wiki excerpt): Is set to defensive, and does little harm when you keep away.
- **You** (shown): Train villagers and explore in a group, because lions, crocodiles and Libyans attack single ones.
- **Settings** (assumed): first attack none; size 1 to 2; target who comes near; never leaves its place for long, and never searches. It has no script of ours, only the defensive stance.

## 5. Open doubts and known faults

- In the game of 1997 the Libyans had a Town Center and one Scout who mostly stayed near it. The mission of AoE1 DE gives them no Town Center, and asks them to find the Discoveries.
- One guide says that you also win by defeating the Libyans. The file says no, and the owner agreed that it does not win here, because it would skip the search.
