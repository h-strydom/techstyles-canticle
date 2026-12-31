# Changelog: versions up to 690

Newer versions are in [CHANGELOG.md](../CHANGELOG.md), which has the rules for lines.

## 690 - 2026-12-28

### Changed

- Landed enemy soldiers with nothing to do go to the player's nearest building or person.
- Landed enemies who see no player units search the land, walking as one group.
- Enemy soldiers are sent on from places reachable only by ship.
- Enemy escort warships wait in open water within 9 tiles of the beach.
- Enemy escort warships attack known buildings and people near the landing.
- A warship built during a landing joins the escort.
- The Siege of Syracuse: idle riders within 45 tiles join a fight with other riders.
- The Canyon of Death, Hard: idle guards within 20 tiles reinforce a post under attack.
- The Canyon of Death, Hard: reinforcements return after the fight; relic and far-post guards stay.

### Fixed

- Enemy ships wait long enough for a Stone Thrower to board.
- A landed Stone Thrower standing idle for a minute attacks player targets about 12 tiles away.
- Idle enemy escort ships move off when no player unit is near.
- Landed enemies no longer pace beside the Town Center for minutes.
- Coup: enemy warships no longer rest where they block their transport on the river.

## 672 - 2026-12-28

### Added

- Yamato, Empire of the Rising Sun is playable, all eight missions; `git take` installs it.

### Changed

- Units the player owns from the start get no join message.

### Fixed

- Enemy soldiers that attacked or sailed return to what they guard.

## 663 - 2026-12-28

### Added

- A centre-screen message says which town, village, unit or ship joins the player.

### Changed

- Coup: without buildings on the starting side, the Soga stop sending soldiers to the river.
- Enemy landing ships fill up with soldiers not already attacking.
- Enemies without villagers start two Farms at once when short of food.
- Farming: Small Walls are allowed, as far as the 100 stone goes.
- Farming, The Dawn of a New Age: Watch Towers are allowed, at 150 stone.
- On Hard, enemy attacks grow after minute 20, by up to half their size.

## 646 - 2026-12-28

### Fixed

- Claiming Territory: "Destroy all Pelasgian Farms" stays ticked until a Farm exists again.
- Alexander the Great: the enemies-defeated objective unticks only when an enemy Wonder returns.
- Fujiwara Revolts: the count of destroyed building kinds no longer drops.

## 640 - 2026-12-28

### Changed

- Idle enemy Stone Throwers and Catapults within 14 tiles of a player wall or gate attack it.

## 634 - 2026-12-28

### Changed

- Attacking enemy towns move villagers from unused resources to scarce ones, and back.
- Passive, weak, food-saving and Wonder-building enemies do not move villagers this way.

## 622 - 2026-12-27

### Fixed

- Capture: the unowned Light Transport near the Izumo guards reliably joins the player.

## 618 - 2026-12-27

### Changed

- Enemy guards return to their post about half a minute after the player leaves.

## 612 - 2026-12-27

### Added

- Voices of Babylon is playable, all eight missions; `git take` installs it.

### Changed

- Without a Town Center, the view starts at the hero, villagers or army.
- Vengeance: the player begins with four Composite Bowmen; six city Bowmen join when reached.
- Ave Caesar, Imperium Romanum, Enemies of Rome, The Conquest of Nineveh: small towns farm sooner.
- Those small towns need only as many villagers as they want, under 8, to farm.
- The Revolt of Spartacus, Hard: Crassus only replaces lost soldiers.
- Jinshin War: the Emperor comes by minute 12 on Moderate; every third wave hits Asuka.
- Fujiwara Revolts: the objective counts, and the list names, six building kinds to destroy.
- The Mountain Temple: the brown Kibi save wood for transports before warships.
- Coup: Soga warships escort their transport and upgrade to War Galleys and Triremes.

### Fixed

- I Shall Return: the view starts at the player's villagers.
- Vengeance: the view starts at the player's villagers, not the ruined city.
- Vengeance: the Looters leave allied villages alone.
- Raid on Babylon: the four captives join even with a guard beside them.
- The Invasion of Britain: the Veneti and Picts have Markets; three tribes rebuild Barracks.
- The Siege of Alesia: the red Gauls rebuild Barracks and Stables and have a Market.
- The Battle of Pharsalus: Metellus Scipio rebuilds lost military buildings.
- Caesar's Revenge: the Cretans rebuild sunk transports before spending wood on warships.
- The Invasion of Britain: Cassivellaunus starts with Broad Sword.
- Crossing the Alps: the Tribesmen and Roman Army have Markets.
- The Third Macedonian War: Larissa rebuilds Archery Range, Siege Workshop and Temple.
- Odaenathus: Persia rebuilds lost Barracks.
- The Battle of Actium: Antony rebuilds Barracks and Docks; the Egyptians rebuild Docks.
- The Battle of Actium: Antony has a Market.
- The Battle of Actium: the Egyptians build their transport before warships take its wood.
- The Year of the Four Emperors: Vitellius and Otho have Markets; Galba rebuilds Barracks, Stables.
- Ransom at Ctesiphon: the Palmyrans have a Market.
- Zenobia: the Queen rebuilds Archery Range, Stable and Dock; the Alemanni have Markets.
- Zenobia: the Queen builds her landing transport before warships take its wood.
- The Birth of Rome: Umbrians and Samnites rebuild Barracks, Campanians Stables, Etruscans Archery Ranges.
- Pyrrhus of Epirus: Pyrrhus rebuilds Barracks, Stables, Docks and sunk transports.
- The Battle of the Metaurus: Hasdrubal rebuilds lost Barracks and Stables.
- The Battle of Zama: Carthage rebuilds Barracks and Stables while it has villagers.
- Mithridates: Pontus rebuilds Barracks, Stables and Docks; Armenia has a Market.
- The Battle of Agrigentum: the Romans rebuild lost Barracks and Docks.
- The Battle of Mylae: the Romans and Syracusans rebuild lost Barracks and Docks.
- The Battle of Mylae: the Romans build their transport before warships and Farms.
- The Battle of Mylae: the other victory objective counts the enemies gone.
- The Battle of Tunis: both Roman towns have Markets; the navy's town rebuilds Docks.
- The Battle of Tunis: the Romans build their landing transport before spending wood elsewhere.
- The Mountain Temple: the brown Kibi rebuild Barracks, Archery Range and Dock.
- Coup: the Soga rebuild Barracks and Archery Range.
- Jinshin War: the Emperor rebuilds military buildings.

## 583 - 2026-12-27

### Changed

- Waves of mixed armies include each kind of soldier.
- Alexander the Great: the Persian Army's first wave has about 3 Elephant Archers, 6 War Elephants.
- Without a Town Center, the view starts at the army.
- Alexander the Great: an unfinished Wonder counts for the objective and the next Wonder.
- Raid on Babylon: Babylon's Slingers stay home and its farms are guarded.
- The Revolt of Spartacus, Odaenathus: Crassus and the Persians attack towers too.
- The Revolt of Spartacus: Crassus searches onward and retaliates when hit.
- Coup, Jinshin War, Fujiwara Revolts: enemies train new Composite Bowmen or Broad Swordsmen.
- Holy Man: the single Sumerian wave is one Axeman.
- The Conquest of Nineveh: destroying the unfinished Wonder or defeating Nineveh also wins.
- The Conquest of Nineveh: Nineveh never starts a second Wonder.

### Fixed

- The Battle of Actium, Pyrrhus of Epirus: waves no longer call away boarding soldiers.
- Coup, I Shall Return: waves no longer call away boarding soldiers.
- Island Hopping: the enemy builds new War Galleys.

## 549 - 2026-12-27

### Changed

- Holy Man: Sumerian and Akkadian waves search where the player may have settled.
- Holy Man: the Akkadians build a Market and can farm.
- Voices of Babylon: other enemy towns rebuild Barracks, Archery Ranges and Stables.
- The Great Hunt: the player's flags belong to nobody.
- The Caravan: the player loses with the last unit, Priests included, despite found buildings.
- The Conquest of Nineveh: Nineveh begins its Wonder at once and runs a town beside it.
- The Conquest of Nineveh: Nineveh replaces sunk ships, up to its starting 12.

### Fixed

- Enemies starting without room for more people can train from the start.
- Enemy towns retry buildings that the game could not place.
- The Great Hunt: the view starts at the player's soldiers.

## 529 - 2026-12-27

### Changed

- Found towns take the player's architecture and age; the chat names each building.
- Found towns keep the old walls.

## 523 - 2026-12-27

### Changed

- Enemy warships know the player's water and scout it before their first wave.
- Naval Warfare: the enemy has three Docks and a growing fleet.
- The Conquest of Crete: the purple enemy trains villagers, gathers and keeps three Improved Bowmen.
- The Conquest of Crete: defeated posts do not return.

## 517 - 2026-12-27

### Fixed

- Enemies train full numbers of ships and soldiers that have upgraded forms.

## 515 - 2026-12-27

### Changed

- Mission versions appear after 25 seconds, clear of other messages.

### Fixed

- The Wonder countdown shows its number, not a name.

## 511 - 2026-12-27

### Changed

- Alexander the Great: the mission's own Wonder countdown returns in place of the game's.

## 509 - 2026-12-27

### Changed

- Enemies that attack without a town get resources from buildings and train new units.
- Destroying their buildings slows them; higher levels give them more.
- Alexander the Great: the game's Wonder victory applies, giving about 25 minutes against Lydia's Wonder.
- Trade, The River Outpost: enemies build new warships, fewer as their buildings fall.
- A Wonder of the World: the Canaanites keep training and landing all mission.
- The Siege of Athens: the Spartan Navy keeps building warships.
- Caesar's Revenge: both pirate fleets build new warships.
- The Revolt of Spartacus: Crassus trains new soldiers.
- Zenobia, Queen of Palmyra: the Gatae train new soldiers.
- The Siege of Syracuse: Syracuse builds new warships.
- The Mountain Temple: the Izumo train new Composite Bowmen and Cavalry.

## 498 - 2026-12-27

### Added

- A countdown of 2000 years shows while a Wonder, all Ruins or all Artifacts are held.

### Changed

- Attacking enemy towns upgrade weapons, armour, units and ships from minute 15 on Moderate.
- Trade, Religion: the enemy gets only one armour upgrade.
- Acropolis: the enemy does not get Broad Sword, but Bronze Shield.

## 485 - 2026-12-27

### Added

- Each mission shows its version in the first seconds and in the last hint.

## 483 - 2026-12-27

### Changed

- A Wonder of the World: the only objective is to build a Wonder.
- A Wonder of the World: the hints name the Iron Age and 1000 wood, stone, gold.

## 481 - 2026-12-27

### Fixed

- Ruins fill 3 by 3 tiles instead of blocking 4 by 4.

## 479 - 2026-12-27

### Changed

- Siege in Canaan: enemy upgrades are free while the building stands, the last at minute 45.
- Siege in Canaan: the first enemy wave has 6 soldiers, or 4 if not ready.
- Siege in Canaan: the enemy builds a second Archery Range before Chariot Archers.
- Siege in Canaan: the enemy gets Long Sword only in the Iron Age.
- Acropolis: each enemy upgrade is free at its time, while the building stands.
- Acropolis: the first enemy wave has 4 soldiers, or 3 if not ready.

## 470 - 2026-12-27

### Fixed

- Trees, mines and bushes sit centred in their square and no longer trap units.

## 465 - 2026-12-27

### Changed

- Counting objectives show the number first, such as "3/7 villagers trained".
- First attacks on Moderate have 5 soldiers in Trade, 9 in Alexander the Great.
- Hittite missions' first attacks have 5 to 11 soldiers on Moderate.

## 459 - 2026-12-27

### Changed

- Colonization of Ionia: yellow pirates train villagers, fish, and repeatedly send 2-6 ships.
- Colonization of Ionia: red Luwians send ships from minute 15 and land from minute 18.

## 454 - 2026-12-27

### Changed

- Siege in Canaan, Acropolis: enemy upgrades never delay or shrink a wave.
- Siege in Canaan: the upgraded army keeps coming after its first soldiers fall.
- Acropolis: an enemy with little income skips upgrades.

## 444 - 2026-12-27

### Added

- `git take` names the version installed.

## 441 - 2026-12-27

This section also holds the changes made before the changelog existed.

### Changed

- Whales are marlins with 350 food.
- The Return of Rome whale gives gold, only to Oystering Boats.
- Fishing boats seek their next fish 30 tiles away, of any kind.
- On Hard, enemy town resources last 50% longer at the same income.
- Rocks have six looks, rarely repeated side by side.
- Where the player must build something, defeating everybody no longer wins.
- Enemies march to open ground in the player's camp.
- Departed waves continue to their target instead of being recalled at once.
- Small road patches take the surrounding ground.
- Each goal has its own tick and, where countable, a count.
- The victory conditions of shared missions cannot be changed.
- Discoveries: the places to find are ruins, and the goal counts them.
- The Dawn of a New Age, Farming: walls and towers are not allowed.
- Farming: gold and stone cannot be mined.
- Skirmish: the Raiders no longer stand their ground.
- Religion: the Libyans keep their Stone Thrower home, where it can be converted.
- Naval Warfare: the enemy lands soldiers and sends ships.
- A Wonder of the World: the enemy lands soldiers, and the Wonder builds about four times faster.
- Siege in Canaan, Acropolis: the enemy army improves over time.
- The Siege of Athens: all Spartans attack at minute 1, fields first, then the city.
- The Siege of Athens: the Thebans are enemies from the start and guard their camp.
- The Conquest of Crete: the town joins when the player reaches it.
- Raid on Babylon: enemy mounted archers attack in waves.

### Fixed

- The Siege of Athens: no Spartan stays behind at the small Houses by their camps.
