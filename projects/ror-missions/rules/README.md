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

### Things that belong to nobody

In many missions soldiers, villagers or whole towns belong to nobody, and join the first player who comes to them. The facts list them. Single soldiers without an owner also join a player in Return of Rome, as far as we know. Buildings may not: in the owner's old version a trigger had to hand over the town in [Caesar's Revenge](ave-caesar/1-caesars-revenge.md). Such a trigger is the substitute where the game does not do it, and a computer player must not take these things first.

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
| 1 | [Claiming Territory](glory-of-greece/1-claiming-territory.md) | done | proposed |
| 2 | [Acropolis](glory-of-greece/2-acropolis.md) | done | proposed |
| 3 | [The Conquest of Crete](glory-of-greece/3-the-conquest-of-crete.md) | done | proposed |
| 4 | [The Trojan War](glory-of-greece/4-the-trojan-war.md) | done | proposed |
| 5 | [Colonization of Ionia](glory-of-greece/5-colonization-of-ionia.md) | done | proposed |
| 6 | [The Siege of Athens](glory-of-greece/6-the-siege-of-athens.md) | done | proposed |
| 7 | [Xenophon's March](glory-of-greece/7-xenophons-march.md) | done | proposed |
| 8 | [Alexander the Great](glory-of-greece/8-alexander-the-great.md) | done | proposed |

### Voices of Babylon

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | [Holy Man](voices-of-babylon/1-holy-man.md) | done | proposed |
| 2 | [The Tigiris Valley](voices-of-babylon/2-the-tigiris-valley.md) | done | proposed |
| 3 | [Vengeance](voices-of-babylon/3-vengeance.md) | done | proposed |
| 4 | [I Shall Return](voices-of-babylon/4-i-shall-return.md) | done | proposed |
| 5 | [The Great Hunt](voices-of-babylon/5-the-great-hunt.md) | done | proposed |
| 6 | [The Caravan](voices-of-babylon/6-the-caravan.md) | done | proposed |
| 7 | [Lord of the Euphrates](voices-of-babylon/7-lord-of-the-euphrates.md) | done | proposed |
| 8 | [The Conquest of Nineveh](voices-of-babylon/8-the-conquest-of-nineveh.md) | done | proposed |

### Yamato, Empire of the Rising Sun

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | [The Assassins](yamato/1-the-assassins.md) | done | proposed |
| 2 | [Island Hopping](yamato/2-island-hopping.md) | done | proposed |
| 3 | [Capture](yamato/3-capture.md) | done | proposed |
| 4 | [The Mountain Temple](yamato/4-the-mountain-temple.md) | done | proposed |
| 5 | [The Canyon of Death](yamato/5-the-canyon-of-death.md) | done | proposed |
| 6 | [Coup](yamato/6-coup.md) | done | proposed |
| 7 | [Jinshin War](yamato/7-jinshin-war.md) | done | proposed |
| 8 | [Fujiwara Revolts](yamato/8-fujiwara-revolts.md) | done | proposed |

### Reign of the Hittites

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | [Opening Moves](reign-of-the-hittites/1-opening-moves.md) | done | proposed |
| 2 | [Raid on Babylon](reign-of-the-hittites/2-raid-on-babylon.md) | done | proposed |
| 3 | [The Battle of Kadesh](reign-of-the-hittites/3-the-battle-of-kadesh.md) | done | proposed |

### The Rise of Rome

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | [The Birth of Rome](the-rise-of-rome/1-the-birth-of-rome.md) | done | proposed |
| 2 | [Pyrrhus of Epirus](the-rise-of-rome/2-pyrrhus-of-epirus.md) | done | proposed |
| 3 | [The Siege of Syracuse](the-rise-of-rome/3-the-siege-of-syracuse.md) | done | proposed |
| 4 | [The Battle of the Metaurus](the-rise-of-rome/4-the-battle-of-the-metaurus.md) | done | proposed |
| 5 | [The Battle of Zama](the-rise-of-rome/5-the-battle-of-zama.md) | done | proposed |
| 6 | [Mithridates](the-rise-of-rome/6-mithridates.md) | done | proposed |

### Ave Caesar

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | [Caesar's Revenge](ave-caesar/1-caesars-revenge.md) | done | proposed |
| 2 | [The Invasion of Britain](ave-caesar/2-the-invasion-of-britain.md) | done | proposed |
| 3 | [The Siege of Alesia](ave-caesar/3-the-siege-of-alesia.md) | done | proposed |
| 4 | [The Battle of Pharsalus](ave-caesar/4-the-battle-of-pharsalus.md) | done | proposed |

### Imperium Romanum

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | [The Battle of Actium](imperium-romanum/1-the-battle-of-actium.md) | done | proposed |
| 2 | [The Year of the Four Emperors](imperium-romanum/2-the-year-of-the-four-emperors.md) | done | proposed |
| 3 | [Ransom at Ctesiphon](imperium-romanum/3-ransom-at-ctesiphon.md) | done | proposed |
| 4 | [Zenobia, Queen of Palmyra](imperium-romanum/4-zenobia-queen-of-palmyra.md) | done | proposed |
| 5 | [The Coming of the Huns](imperium-romanum/5-the-coming-of-the-huns.md) | done | proposed |

### Enemies of Rome

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | [Crossing the Alps](enemies-of-rome/1-crossing-the-alps.md) | done | proposed |
| 2 | [The Third Macedonian War](enemies-of-rome/2-the-third-macedonian-war.md) | done | proposed |
| 3 | [The Revolt of Spartacus](enemies-of-rome/3-the-revolt-of-spartacus.md) | done | proposed |
| 4 | [Odaenathus, Lord of Palmyra](enemies-of-rome/4-odaenathus-lord-of-palmyra.md) | done | proposed |

### The First Punic War

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | [The Battle of Agrigentum](the-first-punic-war/1-the-battle-of-agrigentum.md) | done | proposed |
| 2 | [The Battle of Mylae](the-first-punic-war/2-the-battle-of-mylae.md) | done | proposed |
| 3 | [The Battle of Tunis](the-first-punic-war/3-the-battle-of-tunis.md) | done | proposed |

<!-- End of the facts. The rest is written by hand. -->
