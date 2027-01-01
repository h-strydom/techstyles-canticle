# Comfort on top of the original

The maps, the start, victory and defeat stay those of AoE1 DE. This one list comes on top, the same for all missions. [comfort.json](src/ror_missions/comfort.json) switches each item on or off, and names missions that keep the original with a reason. `convert --original` leaves all of it out.

| Item | On | What it does |
|---|---|---|
| Population limit 200 | yes | Everybody may have 200 instead of 50, also every opponent: many start with more than 50, and could train nobody. How large their waves are stays with their settings |
| Defeating all enemies wins too, where that makes sense | yes | In the 10 missions that [the rules](rules/README.md#comfort) name, where the file does not count it. The players who must fall are named one by one |
| What Return of Rome has and AoE1 DE has not | yes | Gates, Trade Cart, City Watch, Conscription, Urbanization, Theocracy and the like. We switch none of them off. Each follows its trunk: no walls, no gates, and no Market, no Trade Cart. This item has no switch in the file, because leaving them in is what the game does |
| The far Government Center in Xenophon's March is safe | yes | In AoE1 DE the orange Triremes can destroy it within minutes, before you are anywhere near, and then the mission is lost. Here they never attack it. The owner calls it a good improvement. This item has no switch in the file: the opponent's own AI follows [the rules](rules/glory-of-greece/7-xenophons-march.md) |
| Fishing boats go on to the next fish | yes | Those of everybody look 30 tiles around themselves for it, as in AoE2, and not 8. The owner, 2026-12-27: "enable/fix the ability for fishing ships in RoR to automatically go to different" fish. A trigger does it, and nobody has seen it in the game yet. By the data a boat takes every kind that gives food. [The whales](substitutes.md) are marlins here, so they count too. This item has no switch in the file |
| Your Horse Archers and Composite Bowmen do 5 more damage to buildings, in The Canyon of Death | yes | Also walls, towers and Heavy Horse Archers. Only yours, and only in [The Canyon of Death](rules/yamato/5-the-canyon-of-death.md): the file names the mission. Archers outrange the towers and take long over them. The owner, 2026-12-31: "the 5 extra damage to building is only for that one no build mission in the yamato campaign, not all of them". A trigger does it ([against_buildings.py](src/ror_missions/against_buildings.py)). Seen on a test map ([try 113](tries.md)) |

No mission has an exception yet.

**Where trade can work.** You may build what it needs, and another player has the same building from the start. Whether a road or a waterway leads there is not checked.

| | Missions |
|---|---|
| Trade Cart, 29 | Ascent of Egypt 7, 11; Glory of Greece 4 to 8; Voices of Babylon 2, 7, 8; Yamato 4, 6, 7, 8; Reign of the Hittites 2, 3; The Rise of Rome 1, 2, 3, 5, 6; Ave Caesar 4; Imperium Romanum 1, 4, 5; Enemies of Rome 2, 4; The First Punic War 1, 2 |
| Trade Boat, 28 | Ascent of Egypt 6, 7, 9, 11; Glory of Greece 2, 4 to 8; Voices of Babylon 2, 7, 8; Yamato 4, 6, 8; Reign of the Hittites 3; The Rise of Rome 2 to 6; Ave Caesar 4; Imperium Romanum 1, 4; The First Punic War 1 to 3 |

## Proposals

None of these is built. The owner picks.

| | Item | Where it comes from |
|---|---|---|
| 1 | The view starts over your Town Center or your largest group, and not at the middle of the map | Older version |
| 2 | Each goal stands as a line on the screen, with its count | Older version |
| 3 | A goal of an opponent shows too, as something to prevent | Older version |
| 4 | A won mission can be played on | Older version, in its second edition |
| 5 | An opponent that you see as neutral and that sees you as an enemy counts as your enemy, so that your units fight back | Older version, as a repair |
| 6 | A defeat when nothing can win any more, only where that is certain, such as both Priests dead before the first villager in Opening Moves. Low priority. The owner accepts it in principle | [The rules](rules/README.md) |

## Also decided

**The Wonder is off** for everybody who has no use for it. That is a rule for all missions and not comfort, so `--original` keeps it. [The rules](rules/README.md#wonders) list who may build one.

That opponents follow the difficulty of the game is decided, and stands in [the rules](rules/README.md).

Return of Rome is said to bring queues, attack-move and farms that are planted again by itself. We have not checked that.
