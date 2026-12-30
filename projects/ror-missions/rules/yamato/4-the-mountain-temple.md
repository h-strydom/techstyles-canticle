# The Mountain Temple

[Yamato, Empire of the Rising Sun](../README.md), mission 4.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: e642ba825c377b43 -->

## 1. Factions

Map: 120 x 120 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Homutawake (1) | blue | Yamato | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 |
| Izumo (2) | red | Shang | Iron Age | 50 (ours 200) | 200, 200, 0, 100 |
| Kibi (3) | yellow | Shang | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 (ours 200, 250, 0, 700) |
| Kibi (4) | brown (here purple) | Shang | Bronze Age | 50 (ours 200) | 200, 200, 0, 100 (ours 300, 375, 0, 100) |

- You: enemy of Izumo (2), Kibi (3), Kibi (4)
- Izumo (2): ally of Kibi (3), Kibi (4)
- Kibi (3): ally of Kibi (4)

On the map for **You**, Homutawake (1):

- (25, 9): 6 House, 4 Axeman, 3 Villager, Granary, Stable, Storage Pit, Town Center

On the map for Izumo (2):

- (52, 87): 67 House, 33 Trade Workshop, 15 Composite Bowman, 13 Cavalry, 10 Guard Tower, 8 Granary, 5 Barracks, 5 Market, 5 Town Center, 4 Storage Pit, 3 Ballista, 3 Priest, 2 Government Center, 2 Temple, Archery Range, Siege Workshop, Stable
- (41, 113): 4 Composite Bowman, 2 Guard Tower, Dock
- (14, 100): Granary
- (112, 35): Trade Workshop
- 131 pieces of Fortified Wall, (48, 46) to (65, 94)

On the map for Kibi (3):

- (11, 41): 7 Clubman, 4 House, 4 Villager, Barracks, Dock, Town Center

On the map for Kibi (4):

- (22, 89): 7 House, 4 Villager, 3 Axeman, 3 Bowman, 2 Dock, Archery Range, Barracks, Town Center

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Homutawake (1) | Bronze Age to Iron Age | nothing |
| Izumo (2) | Iron Age | Town Center |
| Kibi (3) | Bronze Age | Granary, Storage Pit, Dock, Barracks, Archery Range, Stable, Town Center |
| Kibi (4) | Bronze Age to Iron Age | Granary, Storage Pit, Stable |

The file also names, without effect: Kibi (3): Market, Temple, Government Center, Siege Workshop, Academy, already out by what is switched off before it.

The limits are these buildings and ages. By [the tree of the original](../README.md#technology), this goes with them:

- Izumo (2): Already standing, and counted as working: Town Center.
- Kibi (3): Only this is left. Buildings: House; people, ships, walls and towers: Fishing Boat, Trade Boat, Light Transport, Scout Ship, Fishing Ship, War Galley, Merchant Ship, Clubman, Axeman, Short Swordsman, Broad Swordsman, Villager, Slinger. Already standing, and counted as working: Dock, Barracks, Town Center.
- Kibi (4): The Iron Age is out of reach, because too few buildings for it are left. Only this is left. Buildings: Dock, Barracks, Archery Range, Siege Workshop, House; people, ships, walls and towers: Fishing Boat, Trade Boat, Light Transport, Scout Ship, Fishing Ship, War Galley, Merchant Ship, Stone Thrower, Bowman, Improved Bowman, Composite Bowman, Clubman, Axeman, Short Swordsman, Broad Swordsman, Villager, Slinger.

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when all of this is true:

- the Temple of Izumo (2) at (112, 21) is destroyed
- own 1 Temple inside (109, 17) to (116, 25)

**You also win** when this is true: all enemies are defeated: Izumo (2), Kibi (3), Kibi (4).

**You lose** when you are defeated.


Read from the original with the SHA-256 `f38940c0d256f4b3c8cc3a95c6543be29a1425c8ac7007f7423df467b84bca85`.

<!-- End of the facts. The rest is written by hand. -->

### Won and lost otherwise than the file says

- **To defeat all enemies does not win.** Only your Temple does, in the place of the destroyed one of Izumo. The owner, 2026-12-27: "a mission that you are required to build something, or build something specifically somewhere shouldn't be winnable by conquest". The file counts it.

### Differences from the original

- **The first attacks come later.** The sources tell of raids from the first minutes on. The owner played it on Hard on 2026-12-30: "can't even get 1 tower up never mind train defenders". There 14 soldiers of both Kibi came before minute 5. Now the yellow Kibi come first, at minute 10 on Moderate and 7:30 on Hard, then the ships of the brown Kibi, then their landing.
- **A stronger start.** The owner, 2026-12-28, of the enemies who start about as poor as those of Colonization of Ionia: "Yes, all but Greece 1". The yellow Kibi get 2 villagers more, and 50 wood by a trigger. The brown Kibi get 4 villagers and 3 Farms more, and 100 food and 175 wood by a trigger. All of it stands on free ground, and nothing of the original moves. On Easy a trigger takes some of the added villagers away at the start, so that the yellow Kibi begin with 4.
- **Water lies between you and the brown Kibi** on our map. So the brown Kibi send Scout Ships at your boats and Docks, and a transport lands their soldiers beside your camp ([Landings](../README.md#landings)).

## 4. Intended behaviour

Status: proposed

### Izumo (2), red, Shang

- **Goal** (shown): Protect the Temple on the mountain at (112, 21).
- **Does** (shown): A very large, rich land with 32 soldiers, twelve Guard Towers and a wall. It has no villager, and may build neither a Town Center nor a Wonder.
- **Does** (assumed): Defends, with Composite Bowmen, Ballistas and Cavalry.
- **You** (shown): Mix your army: Cavalry against Archers and Ballistas, heavy infantry and Stone Throwers for the rest.
- **Does** (described, Wiki excerpt): The wiki names attacks by the brown and the yellow Kibi, and none by the Izumo.
- **Settings** (assumed): first attack minute 20; size 4 to 12; target your villagers, once one is seen; never takes the soldiers at the Temple, or more than the army beside its city.

### Kibi (3), yellow, Shang

- **Goal** (shown): Claim the resources near you.
- **Does** (shown): Four villagers and seven Clubmen. Every building and every age is switched off, so it can only use what stands.
- **Does** (assumed): Gathers, and trains Clubmen until its Barracks falls.
- **Does** (described, Full guide): Raids your camp from the first minutes on, and has nearly nothing to defend itself.
- **You** (shown): Attack it early, before the resources are gone.
- **Settings** (assumed): first attack minute 10; size 3 to 7; target your miners and villagers; never grows beyond its town.

### Kibi (4), brown (here purple), Shang

- **Goal** (shown): The same, further away and better armed.
- **Does** (shown): Four villagers, six soldiers and two Docks. It may not build a Granary, a Storage Pit or a Stable.
- **Does** (assumed): General opponent within these limits.
- **Does** (described, Wiki excerpt): Comes after a minute or two with its few Axemen and Bowmen.
- **Does** (described, Wiki excerpt): War Galleys of the brown Kibi patrol the river and attack villagers who build a Dock.
- **Settings** (assumed): first attack minute 12; size 1 to 3 ships, and a transport with up to 5 of its soldiers from minute 14; target your boats and Docks, and ashore your camp; never leaves its town without a guard.

**Watch in the original:** whether the brown Kibi come on foot or by ship, and whether Izumo attacks before you come.

## 5. Open doubts and known faults

- The brown Kibi build a lost Barracks, Archery Range or Dock again, as a general opponent does. The yellow Kibi may build none of them. While the brown Kibi have no transport, a ship of war is trained only with 300 wood.
- The place for your Temple is 8 by 9 tiles. The old Temple must be gone before a new one fits well.
- How do the brown Kibi come to you? The full guide needs a transport to reach them, and the wiki says that they attack after a minute or two. The map has no ford, so **the build's choice** is that they land: one transport from their Docks, first at minute 14 and then every 6 minutes.
- Cliffs part the land of the Izumo from your start, on the original map too, so no army of theirs walks to you, and no cutter or breaker opens a way. Their waves go only after villagers on their own side, and stay at home until one is seen there. So they stay on their mountain, as far as the wiki tells. They have a shore and a Dock, so a landing over the water can follow.
- **Since 2026-12-27 it knows where you are from the start.** A trigger gives it an unseen spot of 4 tiles where its ships go ([how](../../design.md#who-comes-over-the-sea)), and it goes when it has no soldier, no villager and no Dock left. Not seen in the game ([try 31](../../tries.md#the-suite)). One of its ships sails there a minute before its first wave, when neither its guards nor that wave need it. No water of theirs lies nearer to your town than 37 tiles, so they do not see the town itself.
- **Resources from buildings** (our choice, [the rule](../README.md#resources-from-buildings)): the Izumo get 70 food and 59 gold a minute on Moderate from their 149 standing buildings, 32 food and 27 gold on Standard and 122 food and 104 gold on Hard. They train Composite Bowmen again, as many as stand at the start. Each building that falls takes its share with it.
- **Seen in the game on 2026-12-28:** it can be won and lost, without a script error. The brown Kibi landed at 4:41 and attacked at 5:13 on Moderate, before their first landing moved to minute 14. To defeat all enemies does not win.
