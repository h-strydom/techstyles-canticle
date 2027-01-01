# Changelog

What a player notices. `git take` prints the versions since your last one, and Unreleased. Older versions are in [changelog/](changelog/first-versions.md).

A change that a player notices adds a line under Unreleased, in the same commit:

- One change, one line, one sentence: about 15 words, 25 at most.
- Under `### Added`, `### Changed`, `### Fixed` or `### Removed`.
- The mission or campaign first, unless it is for all. Names as in the game.
- Present tense. Say what happens; name "the player" or "you" only where needed.
- Only what happens now, with the minutes, sizes and levels a player needs. No reason, no story, no "before".

Good: `- Converted units no longer follow orders from their previous owner.`

Bad: `- An enemy with a harbour keeps no more warships than it needs. Before, you could see them fill the sea.`

The mod site takes the same lines. A mod's change note is the lines of its campaign and those for all missions, since the version that is online, copied without rewording. An entry there can only be added, never edited.

A handover gives Unreleased its number: `uv run ror-missions release`, as [AGENTS.md](../../AGENTS.md#handing-over-work) says. When this file grows too long, its oldest sections move to a file in changelog/.

## Unreleased

## 1389 - 2027-01-01

### Added

- The menu lists The Rise of Rome, Ave Caesar, Imperium Romanum, Enemies of Rome and The First Punic War as for testing.

### Changed

- All missions: no small plants stand on the faces and top edges of cliffs.
- Claiming Territory: on Hard the Danaans reach the Tool Age and train up to 7 Bowmen.
- Claiming Territory: on Hard the Danaans and Achaeans search farther for food and build beside it.
- The extra damage of Horse Archers and Composite Bowmen to buildings is only in The Canyon of Death.
- A beaten enemy without a Dock is not kept in the game by fishing or trade ships.
- Fujiwara Revolts: each kind of building to destroy has its own objective and counter.
- Caesar's Revenge: the objective says that one of the Cilician Docks does not count.
- The Battle of the Metaurus: the objective names both enemies, who count only when defeated.
- `git take` also updates an unfinished campaign that you installed.
- The Birth of Rome: the Campanians first attack at minute 15 on Moderate and 11:15 on Hard.
- Pyrrhus of Epirus and The Battle of Mylae: the first landing comes at minute 14 on Moderate, 10:30 on Hard.
- Ave Caesar and The Siege of Syracuse: objectives say that Caesar or Archimedes must survive.
- The Siege of Syracuse: only the ten Legions win, not the defeat of all enemies.
- The Battle of Mylae and The Battle of Tunis: the Roman warships go with their transport.
- Crossing the Alps: your four far villagers join you only when you reach them.
- Zama, Mithridates, The Year of the Four Emperors, Ransom at Ctesiphon and The Coming of the Huns: you see what your allies see only after researching Writing.

### Fixed

- A new wave forgets that the last one stood still or found nobody.
- A wave beside an open way through a wall goes in without attacking the wall first.
- The Roman campaigns: a message says why when you lose somebody or a building that you need.

## 1214 - 2026-12-31

### Added

- The Crucible is ready to try: Grand Melee against up to seven opponents. Double-click `crucible.cmd`.
- `canticle`, `git take` and the Crucible write log files into `logs`, for reporting faults.
- `uv run canticle logs FOLDER` has a copy of the logs put into another folder too.
- `uv run canticle status` says how much is kept in `canticle-kept`.

### Changed

- Glory of Greece, Voices of Babylon and Yamato are on the mod site; subscribe there to play them.

### Fixed

- Removing or updating a campaign keeps a copy only if you changed a file, and clears away earlier needless copies.
- `uv run canticle remove` says first what it removed.

## 1130 - 2026-12-31

### Added

- The player's Horse Archers and Composite Bowmen do 5 more damage to buildings.
- Capture: three Villagers live in the big village of your ally.
- A wave stopped at a closed wall or gate attacks it within seconds.
- At a wall, melee units attack one piece together, and archers shoot towers and defenders.
- A wave that breaks through a wall attacks towers first.
- Opponents allowed Stone Throwers build them after seeing a wall, except in Voices of Babylon.
- On Hard, Stone Throwers come in addition to a wave's usual soldiers.
- `uv run canticle` installs, removes and clears from one menu, or double-click `canticle.cmd`.
- `uv run canticle clear` moves scenarios, campaigns, data mods and campaign banks out of the game.
- `uv run canticle put-back` restores what `clear` moved out.

### Changed

- All missions have far fewer small plants, and none beside units or buildings at the start.
- The Assassins: red is neutral and trains no soldiers.
- Island Hopping: red trains nothing and attacks only with the ships it starts with.
- Objectives say who must survive, and Xenophon's March counts the first villagers alive.
- The Assassins: both Blind Lame Priests and the Light Transport join only when you reach them.
- Alliances are locked in every mission except Coup.
- A defeated enemy without villagers holds out only with a Town Center and resources for a villager or soldier.
- A defeated enemy with waves and 3 or more soldiers, or warships if it sails, attacks once, then resigns.
- A defeated enemy with fewer than 3 of them resigns at once.
- A defeated enemy's last attack ends after 10 minutes at the latest, also at a wall.
- A wave that gets nowhere at a wall for two minutes goes home.
- Enemy transports sail once loaded and return once unloaded, except in Voices of Babylon.
- Enemy warships wait beside their transport while it loads, except in Voices of Babylon.
- Enemy transports wait for Slingers, and 30 seconds longer once half loaded, except in Voices of Babylon.
- Alexander the Great: the Satrapy of Eber-Nari begins its Wonder at minute 35 on every level.
- The Mountain Temple: the first attack comes at minute 10 on Moderate and 7:30 on Hard, the first landing at minute 14 and 10:30.
- Reign of the Hittites and Ascent of Egypt are on the mod site; subscribe there to play them.
- `git take` no longer installs or updates campaigns on the mod site, and shows how to remove them.

### Fixed

- Jinshin War: you see what your ally Asuka sees only after researching Writing.
- Fujiwara Revolts: a destroyed kind of building stays counted when red rebuilds it, and six of six wins.
- Capture: your ally Villagers is no longer defeated at the start.
- Capture: your Temple trains no Priest and researches nothing.
- Capture: you and your ally Villagers do not share sight.
- Landed enemy Slingers march on, except in Voices of Babylon.

### Removed

- `install.cmd`; use `canticle.cmd` or `uv run canticle`.

## 1024 - 2026-12-30

### Added

- Defeated enemies resign, with a message. Their buildings remain.
- A town whose buildings must be destroyed can give up too; the buildings remain to destroy.
- Island Hopping, Capture, The Canyon of Death, The Assassins: losing every Transport needed to win loses.
- Island Hopping, Capture, The Canyon of Death, The Assassins: a message explains the defeat.
- The same four missions: when defeat is uncertain, a message only reports no Transports left.
- The same four missions: a hint says to keep the Transports.
- The Invasion of Britain: the mission is lost when nobody is left in Britain or able to get there.
- The Invasion of Britain: a hint says to keep the Transports.
- Vengeance: the Hittite Army attacks with ships, from about minute 15 on Moderate.
- Vengeance: a few Hittite soldiers patrol their island.
- Vengeance: from about minute 22 on Moderate, Hittites repeatedly land soldiers below Babylon.
- Vengeance: those landings do not reach a camp in the west.

### Changed

- Enemies resign after a minute without soldiers or means for new ones.
- Enemies with no building that trains soldiers or villagers resign, despite other buildings.
- Enemies with one or two soldiers left resign after three minutes.
- Allies, guards without a town, enemies holding something to be taken, and declared victors never give up.
- Enemies with harbours keep only the warships for waves, guards and landings, plus two.
- Enemy ships that survive a wave join the next one.
- Enemies with harbours build fewer Docks and spend the wood on soldiers and buildings.
- The warship limit does not apply to The Tigris Valley or I Shall Return.
- Enemy land attacks include ranged units, about one third, once the enemy can train them.
- Enemies without ranged soldiers train Bowmen, or Slingers where Archery Ranges are not allowed.
- Units that join you are on the map from the start, without a flag marker.
- Raid on Babylon: The four captive villagers can be killed before you reach them.
- Raid on Babylon: a hint says where the captive villagers are.
- A soldier landed by ship is not sent with a wave at the same moment.
- Trade: the yellow Canaanites are enemies from the start; the Minoans stay allies.
- Trade: the Canaanites first attack at minute 20 on Moderate, 16 on Hard.
- The Great Hunt: the red Elamites are enemies from the start, at the same posts.
- Holy Man: both towns are enemies from the start, and the diplomacy hint is gone.
- Holy Man: the Sumerians first attack at minute 12, the Akkadians at minute 8, on Moderate.
- Lord of the Euphrates: red first attacks at minute 12 on Moderate, 18 Easy, 9 Hard.
- Babylon 1: yellow, the town to convert, never attacks; red is the enemy.
- Babylon 1: yellow gives up a minute after its last villager, even with Clubmen left.
- Fujiwara Revolts, Hard: the Fujiwara wait 3 minutes between waves.
- Island Hopping, Capture, The Canyon of Death: defeating all enemies no longer wins.
- The Invasion of Britain: defeating all enemies no longer wins.
- The Caravan: defeating all enemies no longer wins.

### Fixed

- An enemy Wonder is visible as soon as its foundation is placed.
- Alexander the Great: Persian and Eber-Nari Wonders are visible from the foundation, and stay visible.
- Converted units no longer follow orders from their previous owner.
- The Siege of Athens: converted Spartans stop taking orders to storm the city.
- Enemy transports leave only with soldiers aboard, and retry when boarding fails.
- With several enemy transports, the landing order goes to the loaded one.
- A soldier equally far from two guard posts returns to one of them.
- Vengeance: landed Hittites no longer walk to the player's shore for unreachable buildings.
- Vengeance: the Hittite ships head for the player's island.
- Babylon 1: red's waves leave on time.

### Removed

- Objectives no longer explain that an enemy Wonder wins when its counter ends.
- The Caravan: the objective to defeat all enemies is gone.

## 928 - 2026-12-29

### Changed

- On Hard, enemies with an age to research keep farmers and switch villagers less often.
- Weak enemy towns out of food with spare wood move some woodcutters to food.
- The Battle of Kadesh: red mines no gold and cuts more wood.
- Enemies keep sending ship waves after losing home soldiers, and hold no ship back.
- Enemy transports wait beside their dock, not on it.
- Farming: Lower Egypt cannot win by stored food, and its farmers stay on Farms.
- Naval Warfare, Hard: the enemy keeps only the warships its waves need.
- Alexander the Great: the Persian Army begins its Wonder at minute 20, Eber-Nari at 25.
- Alexander the Great: destroying a Wonder no longer brings the next one sooner.

### Fixed

- Enemies keep landing after the first time, fetching new soldiers from the Dock.
- Naval Warfare and Siege in Canaan, Hard: landless enemies keep full-size waves to the end.

## 792 - 2026-12-29

### Fixed

- Enemies that have seen the player attack on time, toward where the player was last seen.
- Flagged units waiting to join appear even when the spot beside the flag is built over.
- Naval Warfare and Siege in Canaan, Hard: enemies without House space keep training and attacking.

## 783 - 2026-12-29

### Added

- Farming, Religion, Naval Warfare: an objective says that defeating the enemy also wins.
- Discoveries: a hint identifies the narrator's white horses as stone circles.
- Raid on Babylon: Gutian buildings produce food once few villagers remain.
- Raid on Babylon, The Battle of Kadesh: an objective says defeating all enemies wins too.
- The Tigris Valley, Vengeance, The Great Hunt, The Caravan: objectives show that defeating enemies wins.
- The Conquest of Nineveh: an objective says an enemy Wonder wins when its counter ends.
- The Assassins: an objective says Xu Fu must live.
- The Assassins: a message explains Xu Fu's death, and defeat follows after 8 seconds.
- Island Hopping, Capture, The Canyon of Death: an objective says defeating all enemies wins too.
- Fujiwara Revolts: objectives say that any Wonder wins when its counter ends.
- The Battle of Zama: an objective says Scipio must live; his death is announced.
- The Siege of Syracuse, The Battle of Zama: an objective says defeating all enemies wins too.
- The Battle of the Metaurus: an objective says an enemy Wonder wins when its counter ends.
- The Invasion of Britain: an objective says defeating all enemies wins too.
- Ransom at Ctesiphon: an objective says defeating all enemies wins too.
- The Coming of the Huns: objectives say that any Wonder wins when its counter ends.
- Crossing the Alps: an objective says defeating all enemies wins too.
- Crossing the Alps: an objective counts lost Hannibal and elephants; a message explains defeat.
- Xenophon's March: an objective counts the first four villagers lost.
- Xenophon's March: the fourth death shows a message and loses the mission after 8 seconds.
- Alexander the Great: hints and objectives explain that Wonders win, but defeating enemies does not.
- The Trojan War: a hint says the Treasure of Priam looks like an Artifact.
- The Conquest of Crete, The Trojan War, The Siege of Athens: objectives show defeat also wins.

### Changed

- Farming: the food of Lower Egypt rises evenly to 2000.
- The Birth of Rome: the Etruscans research Watch Tower and can build one more.
- Holy Man: the towns are not allies at the start, so Priests convert at once.
- Holy Man: war starts when the player converts, destroys or sets a town to Enemy.
- Holy Man: player soldiers attack soldiers of peaceful towns on meeting.
- Alexander the Great: Wonders start at minute 14 and 26 on Moderate, 10.5 and 19.5 Hard.
- Alexander the Great: Wonders start at minute 21 and 39 on Easy.
- Alexander the Great: a Wonder starts sooner when the one before falls; missing resources are given.
- Alexander the Great: Lydia's counter and Wonder are visible from the first seconds.
- Alexander the Great: each Persian or Eber-Nari Wonder shows its own counter when finished.
- Alexander the Great, Hard: the Persian Army and Eber-Nari keep attacking after starting Wonders.
- Imperium Romanum 5, Hard: the Huns keep attacking after starting their Wonder.
- Colonization of Ionia: yellow pirates and red Luwians start with 8 villagers and a working economy.
- Colonization of Ionia: Luwian ships come 2 to 5 on Moderate, 1-3 Easy, 3-7 Hard.
- Alexander the Great: all three enemies start with more villagers, buildings and stock.
- Alexander the Great: "enemies defeated, or no Wonder left" waits until every enemy has built.
- Farming, Trade, Religion: poor enemies start with more villagers, buildings and stock.
- Holy Man, Lord of the Euphrates: poor enemies start with more villagers and stock.
- Opening Moves, Raid on Babylon: Hurrians, Babylon and Yamhad start with more villagers, stock.
- The Mountain Temple, Coup: the Kibi and Soga start with more villagers.
- Raid on Babylon: the Gutians farm and start with 150 more food and 120 more wood.
- Raid on Babylon: red trains a small army and attacks from minute 30 on Moderate.
- Raid on Babylon: red's raids start at minute 25 on Hard, 35 on Easy.
- Raid on Babylon: red also raids on Easy.
- Raid on Babylon: late raids use new soldiers, so two can be out at once.
- Raid on Babylon: late raids have 2-4 soldiers on Easy, 3-6 Moderate, 3-8 Hard.
- Raid on Babylon: raiders who cannot get on walk home.
- On Easy, enemies given extra starting villagers do not start with all they want.
- Enemy towns have more villagers on Moderate and Hard, and farm when other food runs short.
- Enemy towns that attack more often have up to half more villagers.
- Some enemy towns attack slightly less often; Colonization of Ionia keeps its larger fleets.
- Enemy towns that attack often keep training villagers between waves.
- Enemy towns send fewer villagers to unused gold, and train villagers sooner.
- Enemies attack a third more often on Moderate, with landings and warships too.
- On Hard, most enemies pause two fifths less between attacks.
- On the easiest level, enemies pause a fifth less between attacks.
- Attack pauses never drop below two and a half minutes; first attacks are unchanged.
- Early enemy attacks keep their size, and reach the largest size sooner.
- Weak or saving enemies, Trade, Holy Man and Coup's tribute keep their attack pauses.
- On Hard, enemy waves leave on time if enough soldiers are home.
- On Hard, rich enemies research more and grow waves by up to half each time.
- On Hard, enemy attacks grow from minute 15 by one soldier a minute, up to double.
- On Hard, two of every five extra home soldiers stay behind.
- Attack growth skips sea attacks, weak enemies, Trade, Coup and Holy Man.
- On Hard, strong enemy towns build up to four to six military buildings or Docks.
- On Hard, enemies move villagers from surplus resources to scarce ones.
- On Hard, enemy soldiers no longer wait for villagers while food lies unused.
- On Hard, enemies stop extra Farms when food piles up and build Houses early.
- Enemy guards at Wonders, War Chests and home stay, and are replaced when killed.
- Enemy soldiers wait in open places, away from their Barracks.
- New enemy soldiers move away from the building door, except guards posted there.
- Enemy buildings built mid-mission do not trap their new soldiers.
- Required-destroy buildings and soldiers, such as the Fujiwara Barracks, are not added to.
- While a Wonder counts, the game's counter shows the seconds left out of 1000.
- While an enemy Wonder counts, the player sees it and its surroundings.
- A message names the enemy that begins a Wonder.

### Fixed

- The River Outpost: a hint gives the island's correct direction, west of the town.
- Farming: the last hint names Lower Egypt, the enemy, not Upper Egypt.
- Religion: a message and hints say the Libyans keep the Stone Thrower in camp.
- Enemies whose wave dies or gets stuck send waves again.
- Enemies with guards and Slingers no longer hold back too many soldiers.
- On Hard, enemies short of wood move villagers there, limit Farms and keep training.
- Enemies who land soldiers save wood for a transport, even after losing one.
- Units waiting where stones fly stand under flags, and join when the player approaches.
- New enemy attacks take along the last one's survivors; with many out, they shrink or wait.
- A few stragglers delay the next enemy attack by at most two minutes.
- Enemies no longer stop attacking for good.
- Overdue enemy attacks leave with as few as three soldiers.
- Weak enemies no longer wait 15 minutes for survivors of their last attack.
- Stuck enemy soldiers go home after about a minute.
- A first attack waiting for war keeps its size.
- Six enemies that attack only after seeing the player attack again.
- Enemy guards walk home after a chase and ignore warship orders.
- Enemies attacking by sea keep no ships home.
- Attackers no longer leave while still destroying a building.
- Guards of War Chests and Wonders no longer walk back and forth.
- Idle enemy Slingers return home, and landings no longer recall warships that are attacking.
- Enemies whose transport finds no passengers keep attacking by land.
- The Battle of Kadesh: Ramesses no longer runs out of room for people.
- Naval Warfare, Siege in Canaan, The Conquest of Crete, The Tigris Valley: rich enemies keep training.
- The Conquest of Nineveh: the extra Nineveh villager stands on the hill, not in it.

### Removed

- The 2000-year countdown objective, replaced by the game's Wonder counter.
