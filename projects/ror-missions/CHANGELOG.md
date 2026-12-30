# Changelog

What a player notices, newest first in each part. `git take` prints the lines that are new since your last one, and the page of a mod gets them when a version goes out.

Whoever changes what a player sees adds a line here in the same commit, in plain words: the mission, what happens now, and what it was before when that helps. A line that was already taken is not changed: a correction is a new line. When a version is published, `## Not published yet` becomes its number and date, and a new empty one goes on top.

## Not published yet

### All missions

- A wave that stands half a minute before a closed wall, without a fight, now attacks it: who fights by hand takes one piece together, archers shoot at towers and at who is behind, and through the wall the towers come first. A wave that gets nowhere for two minutes goes home. Opponents who may have Stone Throwers build them once their men have seen a wall, except in Voices of Babylon. On Hard the throwers come on top of a wave.

### Voices of Babylon

- Vengeance: Hittites who came ashore no longer walk to your shore for a building on your island, which they cannot reach.
- Babylon 1: yellow is the town that you convert. It does not attack, and gives up a minute after its last villager, also while its few Clubmen stand. Red is the enemy, and its waves leave at their minutes.
- Vengeance: the purple Hittite Army now attacks with ships, on Moderate from about minute 15. Before, it never came.
- Vengeance: a few Hittite soldiers walk a round over their island all the time. Land, and you meet them.
- Vengeance: from about minute 22 on Moderate the Hittites also set a few soldiers ashore below the walls of Babylon, and again every few minutes. They do not come to a camp in the west.
- Vengeance: the Hittites see where you are, so their ships head for your island.
- The Caravan: defeating all enemies no longer wins, and the objective that said so is gone. You can never build there, so only the goal of the mission wins.

### Yamato

- Fujiwara Revolts, Hard: the Fujiwara wait 3 minutes between their waves, 15 seconds longer than before, because their new archers cost more.
- Island Hopping, Capture and The Canyon of Death: defeating all enemies no longer wins, for the same reason. In The Assassins nothing changes for you.
- The Assassins, Island Hopping, Capture and The Canyon of Death: when your last Transport is gone and you can no longer win, the mission is lost, and a message says why. When it cannot be said for sure, the message only tells you that no Transport is left. A hint asks you to keep the Transports. Before, you could play on without a way to win.

### Ave Caesar

- The Invasion of Britain: defeating all enemies no longer wins, for the same reason.
- The Invasion of Britain: the same for your Transports. It is lost when nobody of yours is in Britain any more and nothing can take you there, and a hint asks you to keep the Transports.

### All missions

- A beaten enemy gives up sooner. Without villagers he stays only while he has a Town Center and can still pay for a villager or a soldier. With 3 or more soldiers left and nothing to pay, they all attack you once, and he gives up when that has failed. With fewer he gives up at once. The last attack ends 10 minutes after it left at the latest, also before a wall of yours. Before, soldiers, a Dock or a Temple could keep him in for minutes or for good.
- A new tool, `tools/userfolder/clear.cmd`, moves scenarios, campaigns, data mods and campaign banks out of the game, and `clear.cmd --put-back` brings them back.
- Reign of the Hittites is on the mod site now: subscribe there. `git take` no longer installs or updates it. If you still have the local version, the last line of the take says how to remove it.
- You see an enemy's Wonder from the moment its foundation lies there, and no longer only once it is finished.
- The objectives no longer explain that an enemy Wonder wins when its counter ends.
- A beaten enemy now gives up, and a message says so: after about a minute without soldiers, villagers and the means for new ones, or without any building that trains, however many houses and towers still stand. With one or two soldiers left it takes three minutes. Also a town whose buildings you must destroy gives up, and its buildings stay. Allies, guards without a town of ours and enemies from whom you must take something never do. Nor does the enemy to whom a defeat of yours is given as his victory, as when Caesar dies or your last Transport is gone.
- Whoever waits for you stands on the map from the start again, and no white flag stands for him. In Raid on Babylon the four captive villagers can be killed before you come, so fetch them early; their hint says where they are.
- An enemy soldier or ship whom your Priest converts is yours at once: the enemy gives him no more orders. Before, one who was out in a wave, a raid or a landing could still be sent on or home. In The Siege of Athens the same goes for the Spartans who storm the city.
- An enemy with a harbour keeps no more warships than its next wave, its guards and its landing need, and two more. Ships that survive a wave take part in the next one. Its wood goes to soldiers and buildings, and it raises fewer Docks. Ship waves come at the same minute with the same number. The Tigris Valley and I Shall Return are not changed by this limit.
- Enemy transports no longer sail empty: one leaves only with soldiers aboard, and tries again later when they do not get there. With two or more transports the order to land goes to the loaded one. Before, it sailed after 40 seconds whether or not anybody was on it.
- Enemy landings waste less time: a transport sails as soon as its soldiers are aboard and turns home as soon as they are ashore, and its warships wait beside it while they board. It waits for its Slingers too, they march on once they are ashore, and with half its soldiers aboard it waits 30 seconds longer for the rest. The missions of Voices of Babylon are approved as they are and are not changed.
- Enemy waves on land bring soldiers who shoot, about a third of each, as soon as the enemy can train them. Enemies who trained none now train Bowmen, or Slingers where the mission allows no Archery Range.
- On Hard, an enemy that still has an age to pay keeps its farmers for it, and its villagers change between food and wood less often.
- An enemy with a weak town that has no food left for a villager, with wood to spare, now moves some of its woodcutters to food, so that it can recover after a fight.
- The Battle of Kadesh: red digs no gold any more and cuts more wood, so that on Hard it no longer sits on food and gold with no wood.
- Enemies who attack by ship keep their ship waves when their soldiers at home are lost, and no ship is held back for a missing guard. A transport waits on the water beside its dock, not on it.
- A soldier who stands as far from two posts of guards is called back to one of them, where before each left him to the other. A soldier set ashore is not sent with a wave at the same moment.
- An enemy who lands soldiers lands again after the first time: the guards he leaves at home are so many of his soldiers, not everybody near them, and his ship fetches the next ones from his Dock.
- An enemy who waits until he has seen you now remembers it, on every level, and attacks at his time also after he has lost sight of you; his wave goes to where he last saw you. Before, you had to be in sight at that very moment, and often no attack ever came (seen in the Raid on Babylon).
- An enemy who lands soldiers keeps the wood for a transport from a few minutes before a landing is due, also after he has lost one. Before, his warships could take it all, and no soldiers ever came (seen in the Tigris Valley, yellow).
- Whoever waits for you where an enemy throws stones is under a flag now, and appears when you come near, also beside the spot when somebody has built on it. Before, he could die before you reached him: in Raid on Babylon the four captive villagers were gone after a wave had walked by.

### Ascent of Egypt

- Trade: the yellow Canaanites are your enemy from the first second, not your ally, so there is nothing to change in the window for diplomacy any more. Their first attack comes at minute 20 on Moderate and 16 on Hard. The Minoans stay your ally and trade partner.
- Farming: Lower Egypt can no longer win by its food, and its farmers stay on their Farms. Before, you lost when it had stored 2000.
- Naval Warfare, on Hard: the enemy keeps no more warships than its waves need, so it no longer fills the sea or leaves its landings without wood.
- Naval Warfare and Siege in Canaan, on Hard: the room for people of an enemy without land counts all the ships and soldiers that its buildings add, so that its waves stay as large to the end.
- Naval Warfare and Siege in Canaan, on Hard: an enemy whose town has no land for Houses no longer stands without room for more people, so his ship waves and soldiers go on.
- Where defeating the enemy wins too, an objective now says so: Farming, Religion and Naval Warfare.
- Discoveries: a hint says that the white horses of which the narrator tells are stone circles here.
- Farming: the last hint says Lower Egypt, the enemy. Before, it said to destroy Upper Egypt, which is you.
- Religion: a message and the hints say that the Libyans keep the Stone Thrower in their camp. The story says that they bring it to your walls.
- An enemy whose wave died as it was picked, or stood stuck as the next one was picked, sends waves again. Before, none came ever after (seen at Kadesh).
- An enemy with guards and Slingers no longer holds back more soldiers than he has guards (seen in the model: yellow of the Raid lost a wave on the easier levels).
- Hard: an enemy who is out of wood moves villagers to it from a smaller heap of food, and they stay there for longer than a moment, builds no more Farms than he has farmers, and trains villagers on while food piles up (seen in Naval Warfare: no ships' wood for twenty minutes).
- The River Outpost: a hint says that the island lies west of your town. The story says south.

### Glory of Greece

- Claiming Territory, Hard: when the Danaans or the Achaeans run out of food, three of their villagers go for food farther away that they have seen. While they have seen none, one villager walks around the town to look.
- Alexander the Great: yellow, the Satrapy of Eber-Nari, begins its Wonder at minute 35 instead of 25, on every level.
- Alexander the Great: the Wonders that the Persians and Eber-Nari build are shown to you from their foundation on. The ground there stays in your sight.
- Alexander the Great: the Persian Army begins its Wonder at minute 20 and the Satrapy of Eber-Nari at minute 25, on every level. Destroying a Wonder no longer brings the next one sooner, and until their minute they go on training and attacking. Before, they came at minute 14 and 26 on Moderate, 10.5 and 19.5 on Hard, or sooner.
- Xenophon's March: an objective counts your first four villagers that are dead, from the start. When the fourth dies, a message says why the mission is lost, and it ends 8 seconds later. Before, nothing told you. In those seconds you can no longer win.
- Alexander the Great: the hints and the objectives say that defeating your enemies alone does not win, that any Wonder of yours wins when its counter ends, and that one of theirs does too.
- The Trojan War: a hint says that the Treasure of Priam looks like an Artifact.
- The Conquest of Crete, The Trojan War and The Siege of Athens: an objective says that defeating all enemies wins too.

### Reign of the Hittites

- Raid on Babylon: when the Gutians are down to a few villagers, their buildings bring food, so that an early attack on their town does not end their waves.
- Raid on Babylon: the Gutians start with 150 food and 120 wood more, and farm now. Before, they could have no food for ten minutes, trained nobody and never attacked.
- Raid on Babylon and The Battle of Kadesh: an objective says that defeating all enemies wins too.

### Voices of Babylon

- The Great Hunt: the red Elamites are your enemy from the first second, not your ally. Their posts stand where they did, so nobody fights before you move, and you can still walk past them.
- Holy Man: you and both towns are enemies from the first second, so there is no peace to break any more and no hint about diplomacy. The first attack of the Sumerians comes at minute 12 and that of the Akkadians at minute 8, counted from the start (on Moderate).
- Lord of the Euphrates: red's first attack comes at minute 12 on Moderate, 18 on Easy and 9 on Hard. Before, it was 8, 12 and 6.
- The Tigris Valley, Vengeance, The Great Hunt and The Caravan: an objective says that defeating all enemies wins too.
- The Conquest of Nineveh: an objective says that an enemy Wonder wins when its counter ends.

### Yamato

- The Assassins: an objective says from the start that Xu Fu must live. When he dies, a message says why the mission is lost, and it ends 8 seconds later. In those seconds you can no longer win.
- Island Hopping, Capture and The Canyon of Death: an objective says that defeating all enemies wins too.
- Fujiwara Revolts: objectives say that a Wonder wins when its counter ends, yours or theirs.

### The Rise of Rome

- The Battle of Zama: an objective says from the start that Scipio must live. When he dies, a message says why the mission is lost, and it ends 8 seconds later. In those seconds you can no longer win.
- The Siege of Syracuse and The Battle of Zama: an objective says that defeating all enemies wins too.
- The Battle of the Metaurus: an objective says that an enemy Wonder wins when its counter ends.

### Ave Caesar

- The Invasion of Britain: an objective says that defeating all enemies wins too.

### Imperium Romanum

- Imperium Romanum 5, on Hard: the Huns go on attacking at their pauses once their Wonder is begun.
- Ransom at Ctesiphon: an objective says that defeating all enemies wins too.
- The Coming of the Huns: objectives say that a Wonder wins when its counter ends, yours or theirs.

### Enemies of Rome

- Crossing the Alps: an objective says that defeating all enemies wins too.
- Crossing the Alps: an objective counts Hannibal and the elephants lost. When one dies, a message says why the mission is lost, and it ends 8 seconds later. In those seconds you can no longer win.

### Voices of Babylon

- Holy Man: you are no longer allied to the two towns at the start, so your Priest converts at once. War begins with a town when you convert or destroy something of its, or set it to Enemy in the window for diplomacy. Before, you had to make it neutral or an enemy first. Your own soldiers now attack the soldiers of a town still at peace with you when they meet.

### The Rise of Rome

- The Birth of Rome: the Etruscans research Watch Tower, so they can build one more with the stone that they start with. Before, they could build none.

### All missions

- When an enemy begins a Wonder, a message in the middle of the screen says who, such as "The Persian Army has begun a Wonder."
- On Easy, the enemies who now start with more villagers do not start with all that they want.
- Towns that now attack more often have more villagers where their income would not have paid for attacks of the same size, up to half as many again, and some of them attack a little less often than the others. Colonization of Ionia keeps its larger fleets.
- Towns that attack often go on training villagers between their waves.
- On Hard an enemy wave leaves on its minute although some of the last one are still out, when enough are at home for it. A rich enemy sends larger waves, each at most half as large again as the last, and researches more.
- Enemy soldiers who stand guard, at a Wonder, a War Chest or at home, stay there: no attack or landing takes them along, and who dies is replaced. Before, an attack could take all of them.
- Slingers are called home like the other soldiers, warships that are out attacking are no longer ordered off by a landing, and an enemy whose transport finds nobody to board goes on attacking by land.
- Guards of a War Chest or a Wonder are no longer sent to and fro between it and their old place.
- On Hard, what an enemy lets lie unused now goes to what he is short of: villagers move over, no further Farm is built while food piles up, a House is built before the room runs out, and his soldiers no longer wait for villagers while food lies there.
- A building that the enemy raises during a mission sends its new soldiers away from its sides too, so it cannot be shut in by them.
- Six enemies who attack only once they have seen you had stopped attacking altogether. They attack again.
- Enemy guards no longer get the orders of their warships, and they walk home again after a chase.
- Red in the Raid on Babylon raids on Easy too.
- Enemies who come by sea keep no ship back at home.
- Attacking enemy soldiers no longer walk home after a minute while they are still knocking down a building.
- A new enemy attack no longer leaves the men of the last one standing without orders: they join it. When many are still out, the next attack is smaller or waits.
- Raid on Babylon: each late raid is made of new men, so two can be out at once. Raiders who cannot get on walk home. Easy sends 2 to 4, Moderate 3 to 6, Hard 3 to 8.
- A first attack that waits for a war is no longer made smaller while it waits.
- Raid on Babylon: red trains a small army from a small income, and from minute 25 on Hard, 30 on Moderate and 35 on Easy sends a few of them at you. Before, it never left its city until you took the War Chest.
- No enemy stops attacking for good. Weak enemies no longer wait a quarter of an hour for the last of their old attack, a long overdue attack leaves with as few as three, and soldiers who stand stuck before a wall or water go home after about a minute. Before, Ramesses of The Battle of Kadesh could stop for that long.
- Ramesses of The Battle of Kadesh no longer runs out of room for his people.
- The Libyan Raiders of Naval Warfare, the Canaanites of Siege in Canaan, the Minoans of The Conquest of Crete and the Mari Raiders of The Tigris Valley no longer stop training villagers and soldiers while they are rich. Their towns need no more Houses for that.
- In every mission, the soldiers whom an enemy trains walk from the door of their building to a place nearby, so no row of them stands in front of it. Guards who start at a door stay there.
- Enemy towns send fewer villagers to gold that they do not use, and get their villagers sooner.
- Buildings and soldiers that you must destroy to win are not added to, such as the Barracks in Fujiwara Revolts.
- Enemy towns have more villagers on Moderate and Hard, and farm more where their berries and animals are not enough.
- Enemy soldiers who wait at home stand in a few open places and no longer crowd around their Barracks, so their villagers get through.
- On Hard, a fighting enemy town with a full economy builds up to four or five buildings that train soldiers, a small one fewer and a very large one six, and trains more soldiers in them, as far as its wood, food and population allow. A town by sea does the same with Docks. The easier levels, weak and calm enemies stay as they were.
- Enemies with a town attack more often: the pause between two attacks is a third shorter on Moderate, two fifths on Hard for most and a fifth on the easiest level, and never under two and a half minutes. Landings and warships too. The first attack and the size of each early attack are as before, and attacks reach their largest size sooner. Weak enemies, those who save for a Wonder or for food, Trade, the tribute of Coup and Holy Man stay as they were.
- A few survivors of an attack who stand about no longer hold up the next one for a quarter of an hour: it leaves two minutes after its time at the latest.
- While a Wonder counts, the game's own kind of counter stands under the objectives, red for an enemy and blue for yours, with the seconds left out of 1000. It goes when the Wonder falls. It takes the place of the line that counted down 2000 years among the objectives.
- While the Wonder of an enemy counts, you see it and the ground around it. Before, you had to find it.
- Enemy soldiers who have once attacked or sailed are called back to what they guard, like the others. Before, they may have stayed where a fight had ended.
- Enemy soldiers whom a ship has landed and who have nothing left to do go on to your nearest building or person on their land. Before, they stood still once your town there had fallen.
- Enemy ships that take a Stone Thrower aboard wait long enough for it. Before, one that stood some way off came after its ship had gone.
- A Stone Thrower that came by ship, stands still for a minute and has something of yours about 12 tiles away is told to attack it. Before, it was left there for good.
- Where only ships take an enemy, his soldiers there are sent on to you, also one whom the end of a voyage had not counted.
- Enemy warships that go with a transport wait in open water off the beach, and no longer lie on it, where one could shut their own soldiers in. A ship that does nothing there while nothing of yours is near moves off.
- Enemy soldiers who have reached the place they were sent to after landing go on to your nearest building or person. Before, some stepped to and fro there for minutes beside your Town Center.
- When landed enemy soldiers see nothing of yours, they walk around that land and look, in place of standing where they arrived.
- The warships that go with an enemy transport go for your buildings and people near the landing once they know of them, and stay at it. They wait no farther than 9 tiles from the beach.
- Landed enemy soldiers who look around for you walk as one group to each place.
- A warship that an enemy builds during a landing joins the others, and Coup no longer has a ship rest where it would close the river to its own transport.
- Coup: while you have no building left on the side of the water where you start, the Soga no longer send soldiers who stand at the river. A town on each side brings them by land as before.
- Enemy ships that land soldiers take up to as many as they hold of those who are not already out in an attack. Before, some sailed with one or two.
- Enemies who start without a villager begin two Farms at once when they run short of food. The Soga of Coup starved for twenty minutes.
- Farming: you may build Small Walls again, as the original allows, as far as your 100 stone goes. A Watch Tower is allowed too, but costs 150, and the map has no stone. The Dawn of a New Age allows both too, but it is won before you can build one.
- On Hard, the attacks of an enemy with a town grow from minute 15 by about one soldier for every minute, up to twice their largest size, out of the soldiers who would only stand at home. Two in five of them stay. Attacks by sea, weak enemies, Trade, Coup, Holy Man and the easier levels stay as they were.
- When something joins you, a message in the middle of the screen says what: a town or village that you find, and men and ships who were waiting for you. A group says it once, and two lines come one after the other. What is yours from the start gets none.
- A Stone Thrower or Catapult of an enemy attack that does nothing while a wall or gate of yours is within 14 tiles is told to attack it. Before, two could stand 10 tiles from your wall once their riders were dead.
- An enemy with a town who attacks now sends some villagers over when he is short of food, wood or gold while another lies unused, and back later. He moves none to a mine or wood that is not near, or to the food without wood for a Farm. Those who never attack stay as they were, and so do weak enemies and those who save for food or build a Wonder: Lower Egypt, Eber-Nari, the Persian Army, Nineveh and the Huns of The Coming of the Huns.
- Enemy soldiers who guard a place go back to it, about half a minute after you are gone. Before, they stayed where the fight had ended, so you could draw them away.
- Enemies who started with no room for one more person can train from the start. Before, some could train nothing until they lost men.
- An enemy town tries again when the game cannot place a building that it ordered. Before, it asked once and then waited for good. It can still stop early: in Naval Warfare it got to 44 people in place of 40.
- A town that you find and get is of your architecture and your age, and the chat names each building as built. Its walls keep the old look. Before, the whole town looked Egyptian and of the first age.
- Enemies train as many ships and soldiers as they should. Before, those whose kinds have better forms, such as ships or swordsmen, stopped at a half, a third or a quarter of their number.
- Enemies who come with ships of war know where your water is from the start, and one ship looks there before their first wave. Before, they had to run into you first.
- An enemy who attacks and has no town gets a trickle of resources from his buildings, and trains new ships and soldiers. Each building that you destroy slows him down, and a higher level gives him more.
- Each mission says its version in the first seconds, and in the last line of the hints.
- The line that counts down the years of a Wonder shows its number. In version 513 it showed a name in its place.
- The version of a mission stands on the screen after 25 seconds, so that it covers no other message.
- While somebody holds a Wonder, all Ruins or all Artifacts, a line on the screen counts down the 2000 years.
- Enemies with a town who attack get better with time, from minute 15 on Moderate: new weapons, armour and shields that their people have, better swordsmen and bowmen, ships and siege weapons. Their waves keep their times, sizes and targets. Some stay as they were. In Trade and Religion, which teach, the enemy gets one armour.
- Ruins stand on the grid too. They fill 3 by 3 tiles, and in four missions they blocked 4 by 4.
- Trees, mines and bushes stand in the middle of their square. Many stood beside it and blocked up to four tiles, so units got stuck.
- Goals that count show the number first, such as "3/7 villagers trained".
- First attacks are between the size of the first versions and the smaller one since then: Trade 5, the last mission of Greece 9, the Hittite missions 5 to 11, on Moderate.
- `git take` names the version that you play.
- A wave of a mixed army holds each kind of soldier. Before, one kind could stay at home all the time. In Alexander the Great, the first wave of the Persian Army has about 3 Elephant Archers and 6 War Elephants in place of 9 Elephant Archers.
- Where you have no Town Center, the view starts at your hero, or else at your villagers and whoever stands with them, or without any at your army. It does not start at a flag far away.
- Whales are marlins now: a big fish with 350 food. The whale of Return of Rome gives gold, and only to an Oystering Boat.
- Fishing boats look 30 tiles around themselves for their next fish, and not 8, so they go on to another kind too.
- On Hard, the resources of an enemy with a town last 50% longer, at the same income.
- Rocks have six looks, picked at random, and the same one is almost never close by.
- Where you must build something, defeating everybody does not win any more.
- Enemies march for open ground in your camp. For 15 of them the goal lay under one of your buildings.
- A wave that has left goes on to its target. Before, it could be called home at once.
- Small spots of road that stood for another ground of AoE1 take the ground around them.
- Each goal has its own line with a tick, and a count where there is something to count.
- Nobody can change how a shared mission is won.

### Voices of Babylon

- Holy Man and Lord of the Euphrates: the enemies who started poor have more villagers and stock at the start.
- The Conquest of Nineveh: the villager that Nineveh gets on top at the start stands on the hill, and no longer sunk in it.
- The campaign Voices of Babylon is there to play: all eight missions, and `git take` installs it.
- Holy Man: the waves of the Sumerians and Akkadians look for you where you may have settled. Before, they only walked to the corner where your Priest starts.
- Holy Man: the Akkadians build a Market, so that they can farm.
- The towns of the other missions build a lost Barracks, Archery Range or Stable again.
- The Great Hunt: the view starts at your soldiers, and not about 100 tiles away at a flag. Your flags belong to nobody now.
- The Caravan: you lose with your last unit, also when you have found buildings. A Priest is a unit.
- The Conquest of Nineveh: Nineveh begins its Wonder at once, with two villagers, and runs a town beside it. It replaces the ships that you sink, up to the 12 of the start.
- I Shall Return: soldiers who are going aboard a transport are not called away by a wave.
- I Shall Return: the view starts at your villagers.
- Holy Man: the single wave of the Sumerians is an Axeman.
- The Conquest of Nineveh: you also win when you destroy the Wonder while it is being built, and Nineveh does not begin a second one.
- The Conquest of Nineveh: you also win when you defeat Nineveh.
- Vengeance: the view starts at your villagers, and not in the ruined city.
- Vengeance: you begin with four Composite Bowmen. The six in the city wait there until you come to them. Before, they were dead after half a minute.
- Vengeance: the Looters leave the villages of your ally alone. Before, "Babylon defeated" stood on the screen after a minute.

### Ascent of Egypt

- Farming, Trade and Religion: the enemies who started poor have more villagers, buildings and stock at the start.
- Naval Warfare: the enemy has three Docks and a fleet that grows, so you fight at sea from its first attack. Before, it had no wood for ships and stayed at two.
- Trade: the Libyans build new warships as long as their Dock stands.
- The River Outpost: the Nubians build new warships, more slowly with each building that falls.
- A Wonder of the World: the Canaanites keep training new ships and soldiers from their buildings, and their landings go on for the whole mission.
- Discoveries: the places to find are ruins, and the goal counts them.
- The Dawn of a New Age and Farming: no walls and towers. In Farming, no mining of gold and stone either.
- Skirmish: the Raiders do not stand their ground any more.
- Religion: the Libyans keep their Stone Thrower at home, so that you can convert it there.
- Naval Warfare: the enemy lands soldiers, and sends its ships.
- A Wonder of the World: the only objective is to build a Wonder. The Iron Age and the 1000 wood, stone and gold are in the hints.
- A Wonder of the World: the enemy lands soldiers, and your Wonder goes up about four times as fast.
- Siege in Canaan: the enemy's army gets better with time.
- Siege in Canaan: the better army does not stop coming any more, when its first soldiers have fallen. Its upgrades never hold back a wave.
- Siege in Canaan: the enemy now surely gets each upgrade at its time, for free, while it has the building for it. The last one comes at minute 45 on Standard, not 60.
- Siege in Canaan: the first wave of the enemy is 6 soldiers, not 4. If he cannot raise them in time, 4 still come.
- Siege in Canaan: the enemy builds a second Archery Range before its Chariot Archers, and gets Long Sword only once it is in the Iron Age.

### Glory of Greece

- Alexander the Great: the Persian Army and the Satrapy of Eber-Nari begin their Wonder on time: at minute 10.5 and 19.5 on Hard, 14 and 26 on Moderate, 21 and 39 on Easy, or sooner after the Wonder before theirs has fallen. What they lack of its price by then they are given. Before, the Persians could be 9 minutes late.
- Alexander the Great: the goal "enemies defeated, or no Wonder of theirs left" is not ticked while an enemy has yet to build his Wonder. Before, it was ticked after Lydia's fell and opened again without a word.
- Alexander the Great: all three enemies start with more villagers, buildings and stock.
- Colonization of Ionia: the yellow pirates and the red Luwians start with 8 villagers each, a Storage Pit, a Granary, 3 Farms and more wood, so they are at work at once. Before, the pirates took 15 minutes to get going.
- Colonization of Ionia: the ships of the Luwians come 2 to 5 at a time on Moderate, 1 to 3 on Easy and 3 to 7 on Hard. Before, 1 to 3 on Moderate.
- Alexander the Great: Lydia's counter and the sight of its Wonder are there from the first seconds. The Wonders of the Persian Army and of Eber-Nari get both once they are finished, each with its own counter.
- Claiming Territory: the box "Destroy all Pelasgian Farms" stays ticked, and opens again only when they have a Farm again. Before, the tick was taken back at once.
- Alexander the Great: the line "enemies defeated, or no Wonder of theirs left" is taken back only when an enemy has a Wonder again. Before, it was taken back at once.
- The Conquest of Crete: the purple enemy trains villagers, gathers, and keeps three Improved Bowmen around its town. Posts that you beat do not come back. Before, it had one villager and did nothing with it.
- The Siege of Athens: the Spartan Navy keeps building warships from its buildings. The Spartan Army is as before.
- Colonization of Ionia: the yellow pirates train villagers, send 2 to 6 ships after your boats again and again, and fish. Before, they were broke after a ship or two.
- Colonization of Ionia: the red Luwians train villagers, send ships from minute 15, and land soldiers in your camp from minute 18. Before, they hardly attacked.
- Alexander the Great: a Wonder that is still being built counts, for the goal and for the next one.
- The Siege of Athens: no Spartan stays behind at the small Houses beside their camps.
- The Siege of Athens: all Spartans attack at minute 1, first your fields and then the city.
- The Siege of Athens: the Thebans are your enemy from the start, and guard their camp. They were your ally.
- The Conquest of Crete: you get the town when you reach it, and not at the start.
- Acropolis: the enemy's army gets better with time.
- Acropolis: the upgrades of the enemy never make a wave later or smaller. With little income it does without them.
- Acropolis: a correction. The enemy does not go without upgrades any more: it gets each one at its time, for free, while it has the building for it.
- Acropolis: the first wave of the enemy is 4, not 3. If he cannot raise them in time, 3 still come.
- Acropolis: a correction. The enemy does not get Broad Sword, which Greeks do not have. It gets Bronze Shield at its place.

### Reign of the Hittites

- Opening Moves and Raid on Babylon: the Hurrians, Babylon and Yamhad start with more villagers and stock.
- Raid on Babylon: the four captive villagers join you when you come to them, also with a guard beside them.
- Raid on Babylon: the Slingers of Babylon stay at home, and its farms keep a guard.
- The second mission: the mounted archers of the enemy attack in waves. Before, they may never have had an order.

### Ave Caesar

- Small towns farm: a farm needs only as many villagers as the town wants, where that is under 8. This also holds in Imperium Romanum, Enemies of Rome and The Conquest of Nineveh.
- Caesar's Revenge: both pirate fleets build new warships from their buildings.
- The Invasion of Britain: the Veneti and the Picts have a Market for their farms, and three tribes build a lost Barracks again.
- The Siege of Alesia: the red Gauls build a lost Barracks or Stable again, and a Market for their farms.
- The Battle of Pharsalus: Metellus Scipio builds his lost military buildings again.
- Caesar's Revenge: the Cretans get a new transport built when theirs are sunk, before their warships take its wood.
- The Invasion of Britain: Cassivellaunus has Broad Sword from the start, so he replaces his Broad Swordsmen with the same.

### Enemies of Rome

- The Revolt of Spartacus: Crassus trains new soldiers from his buildings.
- The Revolt of Spartacus and Odaenathus: Crassus and the Persians attack towers too.
- The Revolt of Spartacus: Crassus goes on to the next place when he finds nobody, and comes for you when you hit him.
- Crossing the Alps: the Tribesmen and the Roman Army have a Market for their farms.
- The Third Macedonian War: Larissa builds a lost Archery Range, Siege Workshop or Temple again.
- Odaenathus: Persia builds a lost Barracks again.
- The Revolt of Spartacus: on Hard Crassus no longer asks for more soldiers than he starts with. He replaces the ones that he loses.

### Imperium Romanum

- The Battle of Actium: soldiers who are going aboard a transport are not called away by a wave.
- Zenobia, Queen of Palmyra: the Gatae train new soldiers from their buildings.
- The Battle of Actium: Antony builds a lost Barracks or Dock again and has a Market; the Egyptians build a lost Dock again.
- The Year of the Four Emperors: Vitellius and Otho have a Market, and Galba builds a lost Barracks or Stable again.
- Ransom at Ctesiphon: the Palmyrans have a Market for their farms.
- Zenobia: the Queen builds a lost Archery Range, Stable or Dock again, and the Alemanni have a Market.
- The Battle of Actium: the Egyptians get the transport for their landing built before their warships take its wood.
- Zenobia: the Queen gets the transport for her landing built. Before, her warships could take its wood first.

### The Rise of Rome

- The Siege of Syracuse: when you fight where riders of Syracuse stand, their other idle riders within 45 tiles come, and stay there. Before, they may not have come.
- Pyrrhus of Epirus: soldiers who are going aboard a transport are not called away by a wave.
- The Siege of Syracuse: Syracuse builds new warships from its buildings.
- The Birth of Rome: the Umbrians and Samnites build a lost Barracks again, the Campanians a lost Stable and the Etruscans a lost Archery Range.
- Pyrrhus of Epirus: Pyrrhus builds a lost Barracks, Stable or Dock again, and a new transport when all of his are sunk.
- The Battle of the Metaurus: Hasdrubal builds a lost Barracks or Stable again.
- The Battle of Zama: Carthage builds Barracks or Stables again when you have destroyed all of them, as long as it has villagers.
- Mithridates: Pontus builds a lost Barracks, Stable or Dock again, and Armenia has a Market for its farms.

### The First Punic War

- The Battle of Agrigentum: the Romans build a lost Barracks or Dock again.
- The Battle of Mylae: the Romans get the transport for their landing built. Before, their warships and farms could take its wood first.
- The Battle of Mylae: the Romans and Syracusans build a lost Barracks or Dock again.
- The Battle of Mylae: the objective of the other way to win counts the enemies that are gone.
- The Battle of Tunis: both Roman towns have a Market for their farms, and the Roman navy's town builds a lost Dock again.
- The Battle of Tunis: the Romans get the transport for their landing built before their warships, Ballistas, Siege Workshop, Market and farms take its wood.

### Yamato

- The Mountain Temple and Coup: both Kibi and the Soga start with more villagers, so their towns work at once.
- The Canyon of Death, on Hard: when you fight at a post, soldiers who do nothing at the posts within 20 tiles come there, and go back to their posts once it is quiet. The guard of the relic and two soldiers at one far post stay. Before, nobody came.
- The campaign Yamato, Empire of the Rising Sun is there to play: all eight missions, and `git take` installs it.
- Fujiwara Revolts: the number of kinds of Fujiwara buildings that you destroyed stays. Before, it went up and was taken back at once.
- Capture: the Light Transport of nobody near the guards of the Izumo comes to you surely.
- Coup: soldiers who are going aboard a transport are not called away by a wave.
- The Mountain Temple: the Izumo train new Composite Bowmen and Cavalry from their buildings.
- Island Hopping: the enemy builds new War Galleys. Before, it could not.
- Coup, Jinshin War and Fujiwara Revolts: the enemy trains new Composite Bowmen or Broad Swordsmen. Before, it could not.
- The Mountain Temple: the brown Kibi build a lost Barracks, Archery Range or Dock again.
- Coup: warships of the Soga sail beside their transport, and become War Galleys and Triremes. Before, they had none.
- Coup: the Soga build a lost Barracks or Archery Range again.
- Jinshin War: the Emperor comes for you from minute 12 on Moderate at the latest, and every third wave of his still goes to Asuka. Before, he might never have found you.
- Jinshin War: the Emperor builds his military buildings again.
- Fujiwara Revolts: the objective counts the six kinds of buildings that you have to destroy, and the full list names them.
- The Mountain Temple: the brown Kibi keep wood for their transport before they build ships of war.

### The Glory of Greece

- Alexander the Great, on Hard: the Satrapy of Eber-Nari and the Persian Army go on attacking at their pauses once their Wonder is begun. Before, a few survivors of one wave held back the next for many minutes.
