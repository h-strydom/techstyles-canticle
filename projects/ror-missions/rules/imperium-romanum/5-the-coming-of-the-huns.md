# The Coming of the Huns

[Imperium Romanum](../README.md), mission 5.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: d4c5d95c1d68b65a -->

## 1. Factions

Map: 200 x 200 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Flavius Aetius (1) | blue | Roman | Iron Age | 50 (ours 200) | 2000, 2000, 1000, 1000 |
| Huns (2) | red | Yamato | Iron Age | 50 (ours 200) | 4000, 4000, 3000, 1000 |
| Visigoths (3) | yellow | Greek | Bronze Age | 50 (ours 200) | 3000, 3000, 2000, 300 |
| Alans (4) | brown (here purple) | Hittite | Bronze Age | 50 (ours 200) | 3000, 3000, 2000, 150 |
| Ostrogoths (5) | orange | Greek | Bronze Age | 50 (ours 200) | 4000, 4000, 300, 500 |

- You: enemy of Huns (2), Ostrogoths (5); ally of Visigoths (3), Alans (4)
- Huns (2): enemy of Visigoths (3), Alans (4); ally of Ostrogoths (5)
- Visigoths (3): ally of Alans (4); enemy of Ostrogoths (5)
- Alans (4): enemy of Ostrogoths (5)

On the map for **You**, Flavius Aetius (1):

- (169, 34): 8 House, 6 Long Swordsman, 5 Improved Bowman, 4 Sentry Tower, 3 Villager, Barracks, Granary, Storage Pit, Town Center
- (186, 44): 2 Improved Bowman, Sentry Tower
- (154, 42): Improved Bowman, Sentry Tower
- 42 pieces of Medium Wall, (150, 27) to (187, 45)

On the map for Huns (2):

- (122, 154): 5 Horse Archer, 5 House, 5 Villager, 4 Cavalry, 2 Stable, 2 Town Center, Archery Range, Market

On the map for Visigoths (3):

- (100, 41): 9 House, 5 Villager, 3 Barracks, 3 Sentry Tower, Town Center
- (122, 22): Sentry Tower
- 133 pieces of Small Wall, (83, 16) to (123, 52)

On the map for Alans (4):

- (46, 153): 6 House, 6 Villager, 2 Archery Range, 2 Sentry Tower, Siege Workshop, Town Center
- (78, 162): Sentry Tower

On the map for Ostrogoths (5):

- (178, 132): 6 House, 6 Villager, 3 Watch Tower, 2 Barracks, Town Center
- (97, 115): Sentry Tower
- (130, 97): Sentry Tower
- (185, 93): Sentry Tower
- (154, 97): Sentry Tower

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Flavius Aetius (1) | Iron Age | nothing |
| Huns (2) | Iron Age | nothing |
| Visigoths (3) | Bronze Age to Iron Age | nothing |
| Alans (4) | Bronze Age to Iron Age | nothing |
| Ostrogoths (5) | Bronze Age to Iron Age | nothing |

[A Wonder](../README.md#wonders) may be built by: **You**, Flavius Aetius (1), Huns (2), Visigoths (3), Alans (4), Ostrogoths (5).

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- Huns (2) is defeated

**You also win** when this is true: all enemies are defeated: Huns (2), Ostrogoths (5).

**You also win** when this is true: a Wonder stands for 2000 years.

**You lose** when you are defeated.

The standard rules count for the others as well: an opponent wins when a Wonder stands for 2000 years.


Read from the original with the SHA-256 `39aede78fbe6824e393503f688cc9c0bf43c491ccdb67140d0b23ea7dff04144`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

None known.

## 4. Intended behaviour

Status: proposed

### Huns (2), red, Yamato

- **Goal** (shown): Sack Rome.
- **Does** (shown): Rich, with 4000 food and wood and 3000 gold, and quick. They rely on Horse Archers.
- **Does** (assumed): General opponent that always goes for Horse Archers with some Cavalry, and never stops training.
- **Does** (described, Full guide and Campaign guide): Starts a Wonder after some minutes. That brings your allies into the fight.
- **You** (shown): Muster a large army quickly. Scythe Chariots and Ballistas are good against them.
- **Settings** (assumed): first attack minute 8; size 6 to 20; target your town, or an ally that is weaker; never starts its Wonder before minute 10, and in any case at minute 14, which is our choice.

### Visigoths (3), yellow, Greek

- **Goal** (shown): Stay on the side that wins. They are your ally at the start.
- **Does** (shown): May change sides when they think that the other side is winning.
- **Does** (assumed): General opponent of the Ostrogoths until then.
- **Does** (described, Full guide): Fights the Huns with Phalanxes and Catapults, most of all when the Wonder begins.
- **Settings** (assumed): first attack minute 12; size 4 to 10; target the Ostrogoths; never you, as long as you are stronger than the Huns.

### Alans (4), brown (here purple), Hittite

- **Goal** (shown): The same as the Visigoths.
- **Does** (shown): May change sides too. They live next to the Huns.
- **Does** (assumed): General opponent of the Huns until then.
- **Does** (described, Full guide and Campaign guide): Does most of the work against the Huns, with Horse Archers.
- **Settings** (assumed): first attack minute 12; size 4 to 10; target the Huns; never you, as long as you are stronger than the Huns.

### Ostrogoths (5), orange, Greek

- **Goal** (shown): Invade the Empire beside the Huns.
- **Does** (assumed): General opponent.
- **Does** (described, Full guide): Helps the Huns when they are attacked, and they help it.
- **Settings** (assumed): first attack minute 10; size 4 to 12; target your town; never the Huns.

## 5. Open doubts and known faults

- This mission plays with large stocks. A limit of 50 is part of how it feels in the original. Our build gives 200 to everybody, so armies grow much larger on both sides.
- The file holds no change of alliance, and the full guide says that the allies never leave you without a reason of your own. So the hint only frightens, and we build no change of sides.
- The standard rules count for every player, so the Huns win by a Wonder that stands long enough. Two guides saw them start it. Whether the other three ever do is not known.
- **You see what your ally sees only after you research Writing** at your Government Center ([the rule](../README.md#an-allys-sight)). Writing is off in your options and on again by a trigger.
