# Coup

[Yamato, Empire of the Rising Sun](../README.md), mission 6.

<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: d0dddb26c3adfc55 -->

## 1. Factions

Map: 96 x 96 tiles. Places are (x, y).

| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |
|---|---|---|---|---|---|
| **You**, Prince Naka no Oe (1) | blue | Yamato | Tool Age | 50 (ours 200) | 200, 200, 0, 100 |
| Soga (2) | red | Yamato | Iron Age | 50 (ours 200) | 200, 200, 0, 100 (ours 320, 400, 0, 100) |
| Fujiwara (3) | yellow | Yamato | Tool Age | 50 (ours 200) | 200, 200, 0, 100 |

- You: ally of Soga (2), Fujiwara (3)
- **Not the same both ways:** Soga (2) sees Fujiwara (3) as ally, and Fujiwara (3) sees Soga (2) as enemy

Here the stances differ from the original:

| Who | Towards | In the original | Here | Why |
|---|---|---|---|---|
| **You**, Prince Naka no Oe (1) | Soga (2) | ally | enemy later | The Soga ask for tribute again and again. A missed payment or ending the alliance begins the war. |
| Soga (2) | **You**, Prince Naka no Oe (1) | ally | enemy later | The Soga ask for tribute again and again. A missed payment or ending the alliance begins the war. |
| Soga (2) | Fujiwara (3) | ally | enemy later | The Soga ask for tribute again and again. A missed payment or ending the alliance begins the war. |
| Fujiwara (3) | Soga (2) | enemy | enemy later | The Soga ask for tribute again and again. A missed payment or ending the alliance begins the war. |

On the map for **You**, Prince Naka no Oe (1):

- (62, 23): 4 House, Market, Town Center
- (57, 34): 2 Villager, Granary
- (73, 14): 2 Villager, Storage Pit

On the map for Soga (2):

- (40, 36): 33 House, 15 Composite Bowman, 7 Trade Workshop, 4 Stone Thrower, 2 Archery Range, 2 Barracks, 2 Granary, 2 Guard Tower, 2 Storage Pit, 2 Temple, Government Center, Market, Stable, Town Center
- 2 pieces of Fortified Wall, (42, 13) to (46, 13)
- 44 pieces of Medium Wall, (37, 14) to (50, 27)

On the map for Fujiwara (3):

- (81, 64): 4 House, 3 Villager, 2 Sentry Tower, Dock, Town Center
- 6 pieces of Medium Wall, (70, 76) to (82, 90)

Gaia, meant for you and for no computer player:

- (77, 87): 4 House, Granary, Town Center

## 2. Technology limits

| Player | Ages | Switched off |
|---|---|---|
| **You**, Prince Naka no Oe (1) | Tool Age to Iron Age | nothing |
| Soga (2) | Iron Age | nothing |
| Fujiwara (3) | Tool Age | nothing |

No counterpart in Return of Rome: nothing in this mission alone. See [what goes for all](../README.md#technology).

## 3. Victory and defeat

**You win** when this is true:

- the Government Center of Soga (2) at (44, 13) is destroyed

The file also counts conquest, but it gives you no enemy, so it does not say who would have to fall. Whether it wins with us is in [the rules](../README.md#comfort).

**You lose** when you are defeated.


Read from the original with the SHA-256 `3c763b9b9ea9b6dabc79051dff6f6f971e70348bc654689586eef48c971a86e7`.

<!-- End of the facts. The rest is written by hand. -->

### Differences from the original

- **A stronger start.** The owner, 2026-12-28, of the enemies who start about as poor as those of Colonization of Ionia: "Yes, all but Greece 1". The Soga gets 8 villagers and 3 Farms more, and 120 food and 200 wood by a trigger. The file gives them no villager, and nothing in the mission asks for that. All of it stands on free ground, and nothing of the original moves.
- To defeat the Soga wins, as [comfort](../README.md#comfort). The file names no enemy.
- The file knows nothing of the tribute, so the original does it in another way. Here triggers do it: they ask, count the time, and make both of you enemies.
- **A camp of nobody with a building** comes to you as a whole, when something of yours comes within 4 tiles of anything in it. A trigger does it ([Gaia](../README.md#gaia)).

## 4. Intended behaviour

Status: proposed

**Approved already: the tribute of the Soga.** The owner told it from play, and it is complete. The rest is proposed.

### Soga (2), red, Yamato

- **Goal** (shown): Keep their power over the throne. They are your ally in name, and suspicious.
- **Does** (shown): Holds the capital right beside you, with 15 Archers and four Stone Throwers, and is two ages ahead of you.
- **Does** (seen): Asks for 200 gold at minute 3, and again every 3 minutes, always the same amount. With the fee you pay 250.
- **Does** (seen): Gives you 30 seconds to pay. The first missed payment makes it your enemy for good, and then you have to fight it.
- **Does** (described, Full guide): As your enemy it follows you over the water with Triremes and Catapult Triremes, and lands Archers, Horse Archers and Catapults.
- **Does** (assumed): While you have no building left on the side of the water where you start, it comes by ship only: a wave by land stood at the river (seen on 2026-12-28, from minute 6 to 30). With a building there, also beside one across, it comes by land as well.
- **You** (shown): Pay, trade for gold with the Fujiwara, or move to the empty town beside them at (77, 87).
- **Settings** (assumed): first attack minute 1, counted from the start of the war; size 5 to 15; target your town; never as long as you pay.

### Fujiwara (3), yellow, Yamato

- **Goal** (shown): Trade with you and shelter you. They hate the Soga.
- **Does** (shown): A small town with a Dock and three villagers that stays in the Tool Age.
- **Does** (assumed): General opponent of the Soga that mostly defends.
- **Does** (described, Full guide): Its towers shelter you only until the first Catapult of the Soga lands.
- **Settings** (assumed): first attack none; size none, all stay at home; target who hits them; never attacks you.

## 5. Open doubts and known faults

- **Known fault of the old version:** the Soga never ask for tribute.
- Winning asks the same before and after the break: the Government Center of the Soga at (44, 13) must fall. The file never asks whether you are allies or enemies. In our build only diplomacy starts the war: the first missed payment, or you when you set the Soga to Neutral or Enemy. An attack does not, because nobody can attack an ally.
- **The build needs a clock.** At minutes 3, 6, 9 and so on it asks for 200 gold more than before, and 30 seconds later it looks whether they came. Return of Rome has a trigger condition for tribute. That it counts gifts to a computer player, and takes a fee of 50 as in the original, must be tried.
- After a move of yours the Soga must land. See [the list](../README.md#landings).
- **The build's choice:** your start and theirs are one land, and the Fujiwara and the empty town are another. So once you are at war and have a Town Center at (77, 87), a transport of the Soga sails from (45, 52) and lands up to 5 of them at (53, 85). The Soga have no Dock at the start and must build one, and whether a script of ours gets one built must be seen in the game. Their ship goes to (45, 52) as soon as it exists, however late that is. Without a Dock nobody lands: the mission stays winnable, because the Government Center of the Soga stands on the land of your start, but a town across the water is then safe from them.
- **The fleet of the Soga** (assumed): they train 3 Scout Ships at their Dock, which sail beside the transport. War Galleys come from minute 20 and Triremes from minute 30, with the steps of their army. While they have no transport, a ship is trained only with 300 wood. **Not built:** Catapult Triremes.
- The Soga build a lost Barracks or Archery Range again, as a general opponent does.
- The tribute counts all that you ever sent to the Soga. Whoever sends more at once is paid up for the next times.
- Until your war the Soga see the Fujiwara as an ally and the Fujiwara see the Soga as an enemy, as in the file. From then on both are enemies.
- **To look at in the game:** the tribute is read from the stock number 452, "P2 Tribute". A trigger stores it as a resource, and it counts what you sent in every resource and not only gold. The game has no count of gold alone.
- **Since 2026-12-27 the town that you find looks like your own**, in architecture and age: its buildings are made anew as yours, and the chat names each one. Walls keep the look of nobody ([Gaia](../README.md#gaia)). Not seen in this mission.
- **When something joins you**, a message in the middle of the screen says so: "A town has joined you". With one of a group it names one ([Gaia](../README.md#gaia)). Not seen in the game.
- **Seen in the game on 2026-12-28:** it can be won and lost, without a script error. The Soga land at about minute 21.
