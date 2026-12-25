# Rules of the missions

One document for each of the 61 missions. It says who plays, what is limited, how the mission is won and lost, and what each computer player is meant to do. We build towards these documents, and a playtest checks a mission against them.

**The original is the only reference.** We rebuild the missions of AoE1 DE faithfully. We add no way to win or lose, no limit and no role.

## The form

| Part | Who writes it |
|---|---|
| 1. Factions, 2. Technology limits, 3. Victory and defeat | A command, from the original file. Nobody edits them |
| Differences from the original | By hand, and empty in most missions. Only where Return of Rome cannot do what the original did: the closest substitute, and why |
| 4. Intended behaviour | By hand, one block for each computer player |
| 5. Open doubts and known faults | By hand. "The old version" is the owner's older conversion |

`uv run ror-missions rules INSTALLATION projects/ror-missions/rules` writes the facts and the table below. With `--only CAMPAIGN` it leaves other campaigns alone, and with `--check` it writes nothing and fails when a document differs. A test sees without the game when somebody changed the facts by hand.

The numbers behind the names are those of the players in the file. In a list of what stands on the map, a place is a Town Center or the middle of a camp, and things up to 8 tiles apart form one camp.

## How to read the behaviour

| Status | Meaning |
|---|---|
| not written | Only the facts are there |
| proposed | An agent wrote it. The owner has not approved it |
| approved | The owner approved it, so its AI can be written |
| built | A build has this behaviour |
| played | The owner played the build, and it behaves like this |

Each line has a mark. **Shown**: the mission itself shows it, by its units, places, goals and limits, or by its objectives and hints, which we retell. **Assumed**: our guess. Every number in *Settings* is a first guess unless marked otherwise ([OPP-3](../../../standards/opponents.md#opp-3)). Each document says what to watch for when the original is played, so that guesses become facts. Its AI files stay closed ([OPP-2](../../../standards/opponents.md#opp-2)).

*Settings* always has four parts: the first attack, the size of an attack, its target, and what the player never does.

### General opponent

Where a document says "General opponent", nothing in the mission asks for more than this. The player gathers, builds Houses and what its army needs, advances as far as its limits allow, and rebuilds what it loses. It defends its own places first. From its first attack on, it sends groups of the given size at the given target, and each next group is a little larger. It trains from what it gathers, never from nothing. It does not scout with villagers, and does not resign. *Settings* holds the rest.

### Guard

A guard stands at its places, fights what comes near, and goes back. It has no economy, and does not come to the player.

## What goes for all missions

### Players who are neutral

In the original, a neutral player answers an attack. In Return of Rome, units of players who are neutral to each other did not fight at all, as the owner saw in Skirmish. The closest substitute depends on the mission, and its document says which one:

- When the mission is a fight from the start, both sides are enemies from the start.
- When the player can choose peace, the sides stay neutral until the player attacks, and are then at war both ways.

### Technology

Every civilization, age and building that the original can switch off exists in Return of Rome. A switched-off building takes with it what is made there:

| Switched off | What goes with it |
|---|---|
| Granary | Small Wall, Watch Tower, and all later walls and towers |
| Storage Pit | Toolworking, Metalworking, Metallurgy, all armor and shields |
| Dock | All ships |
| Barracks | Clubman, Axeman, Slinger, and all swordsmen |
| Market | Farm, and the technologies for wood, gold, stone, farming, the Wheel and siege |
| Archery Range | Bowman and all later archers, also on horses, chariots and elephants |
| Stable | Scout, Camel Rider, Chariot, Cavalry, War Elephant, and what follows them |
| Temple | Priest, and all technologies for Priests |
| Government Center | Its technologies, and in the original also a second Town Center |
| Siege Workshop | Stone Thrower, Catapult, Ballista, and what follows them |
| Academy | Hoplite, Phalanx, Centurion |
| Tool, Bronze or Iron Age | That age and all later ones |
| Town Center | A new Town Center. One that stands goes on training villagers |

Return of Rome has things that the texts of AoE1 DE do not know: gates, the Trade Cart, City Watch, Conscription, Urbanization and Theocracy. For a faithful mission they would be switched off for everybody. That is a proposal, because a gate is also comfort.

**Not known:** in the original the Archery Range and the Stable need a Barracks, and Market needs a Granary. What each game does with them when the first building is switched off must be tried. It matters in [The Dawn of a New Age](ascent-of-egypt/4-the-dawn-of-a-new-age.md).

### Comfort

The original limits every player in every mission to a population of 50. The owner wants some comfort, such as a limit of 200. That is one list for all missions, `comfort.md` beside this folder. A document names an item of it only where the item would break that mission.

### Losing something that you need

Some goals need one thing, such as a hero or a War Chest. The file names no defeat when it is lost, and the original may then go on without a way to win. We copy that, and say so under the doubts of a mission.

### Players that never build

Some computer players start with no villager and no Town Center. Whether they stay in the game and fight in Return of Rome is [try 2](../tries.md).

## The missions

<!-- The missions, made by `ror-missions rules`. Do not edit them. -->

### Ascent of Egypt

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | [Hunting](ascent-of-egypt/1-hunting.md) | done | proposed |
| 2 | [Foraging](ascent-of-egypt/2-foraging.md) | done | proposed |
| 3 | [Discoveries](ascent-of-egypt/3-discoveries.md) | done | proposed |
| 4 | [The Dawn of a New Age](ascent-of-egypt/4-the-dawn-of-a-new-age.md) | done | proposed |
| 5 | [Skirmish](ascent-of-egypt/5-skirmish.md) | done | proposed |
| 6 | [Farming](ascent-of-egypt/6-farming.md) | done | proposed |
| 7 | [Trade](ascent-of-egypt/7-trade.md) | done | proposed |
| 8 | [Religion](ascent-of-egypt/8-religion.md) | done | proposed |
| 9 | [The River Outpost](ascent-of-egypt/9-the-river-outpost.md) | done | proposed |
| 10 | [Naval Warfare](ascent-of-egypt/10-naval-warfare.md) | done | proposed |
| 11 | [A Wonder of the World](ascent-of-egypt/11-a-wonder-of-the-world.md) | done | proposed |
| 12 | [Siege in Canaan](ascent-of-egypt/12-siege-in-canaan.md) | done | proposed |

### Glory of Greece

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | Claiming Territory | no | not written |
| 2 | Acropolis | no | not written |
| 3 | The Conquest of Crete | no | not written |
| 4 | The Trojan War | no | not written |
| 5 | Colonization of Ionia | no | not written |
| 6 | The Siege of Athens | no | not written |
| 7 | Xenophon's March | no | not written |
| 8 | Alexander the Great | no | not written |

### Voices of Babylon

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | Holy Man | no | not written |
| 2 | The Tigiris Valley | no | not written |
| 3 | Vengeance | no | not written |
| 4 | I Shall Return | no | not written |
| 5 | The Great Hunt | no | not written |
| 6 | The Caravan | no | not written |
| 7 | Lord of the Euphrates | no | not written |
| 8 | The Conquest of Nineveh | no | not written |

### Yamato, Empire of the Rising Sun

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | The Assassins | no | not written |
| 2 | Island Hopping | no | not written |
| 3 | Capture | no | not written |
| 4 | The Mountain Temple | no | not written |
| 5 | The Canyon of Death | no | not written |
| 6 | Coup | no | not written |
| 7 | Jinshin War | no | not written |
| 8 | Fujiwara Revolts | no | not written |

### Reign of the Hittites

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | [Opening Moves](reign-of-the-hittites/1-opening-moves.md) | done | proposed |
| 2 | [Raid on Babylon](reign-of-the-hittites/2-raid-on-babylon.md) | done | proposed |
| 3 | [The Battle of Kadesh](reign-of-the-hittites/3-the-battle-of-kadesh.md) | done | proposed |

### The Rise of Rome

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | The Birth of Rome | no | not written |
| 2 | Pyrrhus of Epirus | no | not written |
| 3 | The Siege of Syracuse | no | not written |
| 4 | The Battle of the Metaurus | no | not written |
| 5 | The Battle of Zama | no | not written |
| 6 | Mithridates | no | not written |

### Ave Caesar

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | Caesar's Revenge | no | not written |
| 2 | The Invasion of Britain | no | not written |
| 3 | The Siege of Alesia | no | not written |
| 4 | The Battle of Pharsalus | no | not written |

### Imperium Romanum

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | The Battle of Actium | no | not written |
| 2 | The Year of the Four Emperors | no | not written |
| 3 | Ransom at Ctesiphon | no | not written |
| 4 | Zenobia, Queen of Palmyra | no | not written |
| 5 | The Coming of the Huns | no | not written |

### Enemies of Rome

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | Crossing the Alps | no | not written |
| 2 | The Third Macedonian War | no | not written |
| 3 | The Revolt of Spartacus | no | not written |
| 4 | Odaenathus, Lord of Palmyra | no | not written |

### The First Punic War

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | The Battle of Agrigentum | no | not written |
| 2 | The Battle of Mylae | no | not written |
| 3 | The Battle of Tunis | no | not written |

<!-- End of the facts. The rest is written by hand. -->
