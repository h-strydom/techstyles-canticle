# Rules of the missions

One document for each of the 61 missions. It says who plays, what is limited, how the mission is won and lost, and what each computer player is meant to do. We build towards these documents, and a playtest checks a mission against them.

**The original is the only reference.** We rebuild the missions of AoE1 DE faithfully. We add no way to win or lose, no limit and no role.

## The form

| Part | Who writes it |
|---|---|
| 1. Factions, 2. Technology limits, 3. Victory and defeat | A command, from the original file. Nobody edits them |
| Ours beside the original | In part 1, the population limit and the stock show what a player gets here where that differs. [One list](../src/ror_missions/start_differences.json) says why, and a test compares it with every built mission |
| Differences from the original | By hand, and empty in most missions. Only where Return of Rome cannot do what the original did: the closest substitute, and why |
| 4. Intended behaviour | By hand, one block for each computer player. The heading gives colour and civilization, and a test compares them with the facts |
| 5. Open doubts and known faults | By hand. "The old version" is the owner's older conversion, and never the original |

`uv run ror-missions rules projects/ror-missions/rules` writes the facts and the table below. With `--only CAMPAIGN` it leaves other campaigns alone, and with `--check` it writes nothing and fails when a document differs. A test sees without the game when somebody changed the facts by hand.

The numbers behind the names are those of the players in the file. In a list of what stands on the map, a place is a Town Center or the middle of a camp, and things up to 8 tiles apart form one camp.

## How to read the behaviour

| Status | Meaning |
|---|---|
| not written | Only the facts are there |
| proposed | An agent wrote it. The owner has not approved it |
| approved | The owner approved it, so its AI can be written |
| built | A build has this behaviour |
| played | The owner played the build, and it behaves like this |

Each line has a mark. **Shown**: the mission itself shows it, by its units, places, goals and limits, or by its objectives and hints, which we retell. **Seen**: somebody saw it while playing the original, and the line names the level. So far that is the owner. An answer about something else names no level. **Described**: a guide or a wiki tells it, and the line names [which one](#guides-that-we-read). What we know of the wiki is only what a search engine shows of it, so those lines say *Wiki excerpt*. **Assumed**: our guess. Every number in *Settings* is a first guess unless marked otherwise ([OPP-3](../../../standards/opponents.md#opp-3)). Each document says what to watch for when the original is played, so that guesses become facts. The [watch list](watch-list.md) collects these questions for somebody who plays. Its AI files stay closed ([OPP-2](../../../standards/opponents.md#opp-2)).

**Every time is game time.** A minute or second in these documents is what the timer in the game shows, at every speed of the game. That goes for *Settings*, for the owner, who always reads it off there, and for the guides, unless a guide says otherwise. A countdown in years is the game's own, and the document says so.

### Which source decides

**For how a mission plays, and how it is won or lost: first the wiki, then the owner, then the file.** He said so on 2026-12-25. The other guides rank below what he saw or decided, and fill in where he and the wiki are silent. An answer that he gives to just this disagreement decides it.

**What he has approved changes only with his word.** What the wiki or a guide would add to an approved document stands below its behaviour as *Proposed, and not approved yet*, and no build uses it.

**What the owner did not see can still happen.** He wins fast, as he says himself. So "not seen" from him means that it does not come early in a mission, and not that it never comes. What he did see stands.

**For what stands on the map, the file is the only source:** places, units, the starting stock, civilizations and ages, and what is switched off.

Part 3 of a document always tells what the file says, because a command writes it. In eleven missions that is not how they are won or lost. There the heading *Won and lost otherwise than the file says* stands right below, and a build follows it.

| Mission | What counts instead |
|---|---|
| [Farming](ascent-of-egypt/6-farming.md) | Lower Egypt does not win by its 2000 food: only your defeat loses the mission |
| [The River Outpost](ascent-of-egypt/9-the-river-outpost.md) | To destroy all Nubians does not win: only the two Sentry Towers and the Town Center do |
| [Claiming Territory](glory-of-greece/1-claiming-territory.md) | To defeat all enemies does not win: only the Farms do, five of yours and none of the Pelasgians |
| [Acropolis](glory-of-greece/2-acropolis.md) | To defeat Tiryns does not win: only the two Sentry Towers and the Ruins do |
| [Alexander the Great](glory-of-greece/8-alexander-the-great.md) | To defeat all enemies does not win: only a Wonder does |
| [The Caravan](voices-of-babylon/6-the-caravan.md) | You lose with your last unit, also while the buildings of a camp are yours. To defeat all enemies does not win: you can never build |
| [The Conquest of Nineveh](voices-of-babylon/8-the-conquest-of-nineveh.md) | You also win when the unfinished Wonder is destroyed (assumed), and lose when the finished one has stood through its countdown |
| [Island Hopping](yamato/2-island-hopping.md) | To defeat all enemies does not win: you can never build |
| [Capture](yamato/3-capture.md) | To defeat all enemies does not win: you can never build |
| [The Assassins](yamato/1-the-assassins.md) | You lose at once when Xu Fu dies |
| [The Mountain Temple](yamato/4-the-mountain-temple.md) | To defeat all enemies does not win: only your Temple in the place of that of Izumo does |
| [The Birth of Rome](the-rise-of-rome/1-the-birth-of-rome.md) | To defeat all enemies does not win: only the twelve Sentry Towers do |
| [The Siege of Syracuse](the-rise-of-rome/3-the-siege-of-syracuse.md) | To defeat all enemies does not win: that takes the death of Archimedes, so only the ten Legions do |
| [The Battle of Zama](the-rise-of-rome/5-the-battle-of-zama.md) | You lose at once when Scipio dies |
| [The Battle of Tunis](the-first-punic-war/3-the-battle-of-tunis.md) | You win with both Wonder goals, also when Romans still live |


*Settings* always has four parts: the first attack, the size of an attack, its target, and what the player never does. They are the middle level of [difficulty](#difficulty). A line *Difficulty* stands only where a player differs from the general table.

### Guides that we read

All of this is retold in our own words. Read on 2026-12-25.

| Name in a line | What it is | Which game |
|---|---|---|
| Wiki excerpt | The page of the mission in the [Age of Empires Series Wiki](https://ageofempires.fandom.com/wiki/Age_of_Empires:_Definitive_Edition) (CC BY-SA). The site refuses automated readers, so we know only the excerpts that a search engine shows, and never a whole page | It mixes the game of 1997, AoE1 DE and Return of Rome. We take what it says of AoE1 DE, or what fits its map |
| Full guide | A Spanish walkthrough of every campaign but Ascent of Egypt: [part 1](https://steamcommunity.com/sharedfiles/filedetails/?id=1854082676), [part 2](https://steamcommunity.com/sharedfiles/filedetails/?id=2104340782) | AoE1 DE on Hardest, 2020 |
| Campaign guide | Walkthroughs of one campaign each: [Greece](https://steamcommunity.com/sharedfiles/filedetails/?id=1845433159), [Babylon](https://steamcommunity.com/sharedfiles/filedetails/?id=1926111894), [Ave Caesar](https://steamcommunity.com/sharedfiles/filedetails/?id=2836813834), [Imperium Romanum](https://steamcommunity.com/sharedfiles/filedetails/?id=2838088322) | AoE1 DE on Hardest, 2019 to 2022 |
| Hints guide | [Short notes on each mission](https://brendonsmith8888.github.io/RTSGamesGuidelines/pages/AgeOfEmpires/AgeOfEmpires1/AgeOfEmpires1Campaign.html) of Egypt and Greece | AoE1 DE |
| Forum | Players in the official forum ([1](https://forums.ageofempires.com/t/ridiculous-difficulty-on-first-mission/32642), [2](https://forums.ageofempires.com/t/i-finally-beat-raid-on-bablyon/41845), [3](https://forums.ageofempires.com/t/age-of-empires-de-babylon-holy-man/51732), [4](https://forums.ageofempires.com/t/aoe-de-raid-on-babylon-how-update/107695)) and on Steam ([5](https://steamcommunity.com/app/1017900/discussions/0/3159763879067449837/), [6](https://steamcommunity.com/app/1017900/discussions/0/3051734364744094268/), [7](https://steamcommunity.com/app/1017900/discussions/0/2968398851795821860/)). In 4 the maker of the mission answers | AoE1 DE, from its release in 2018 to 2021. Updates changed some opponents in that time |
| FAQ | [A walkthrough](https://www.cyberly.org/game-cheats/pc-walkthroughs/age-of-empires.html) of Egypt and the first missions of Greece | The game of 1997. Its maps differ, so a line rests on it only where it fits the map of AoE1 DE |

StrategyWiki and Age of Empires Heaven refuse automated readers too. A doubt names them where an excerpt told something new.

### General opponent

Where a document says "General opponent", nothing in the mission asks for more than this. Where it attacks, and while it has under 100 of food, wood or gold and over 800 of another (1500 of food), some of its villagers change over: 15%, only from a resource that has so many, to wood first, to a mine or wood within 30 tiles, and to the food only with 300 wood for a Farm ([gatherers.py](../src/ror_missions/gatherers.py), one match of an older form). It cannot sell at a Market, as nobody could in the original. Not where it saves food for a goal or builds a Wonder, and not where the mission's sheet says `Weak town.` of it. The player gathers, builds Houses and what its army needs, advances as far as its limits allow, and rebuilds what it loses. It defends its own places first. From its first attack on, it sends groups of the given size at the given target, and each next group is a little larger. It trains from what it gathers, never from nothing. It does not scout with villagers. It gives up only as [below](#giving-up). *Settings* holds the rest. On Hard it also moves them when more than 1000 of one lies there while another is under 500, no further Farm is built from 1000 food on, a House is built before the room runs out, and with 500 food nobody waits for villagers. The food of an age that he has still to pay stays where it is, and a move is taken back after two and a half minutes at the soonest. A weak town has one emergency of its own, on every level: with under 50 food, 300 wood and fewer villagers than it wants, some of those at the wood gather food until 200 food lie there or the wood is down to 100.

**His army gets better** as the mission goes on, when he has a town and attacks. His own kinds grow along their lines (Clubman to Short, Broad and Long Swordsman, Bowman to Improved and Composite Bowman), his ships and siege weapons too (War Galley, Trireme, Catapult), and Heavy Cavalry and Phalanx. Weapon, armour and shield technologies come with them in four steps, at minutes 15, 20, 25 and 30 on Moderate, as far as his people and his ages allow. Nothing comes that his people lack. A better soldier who stands at the start does not count against how many he trains. A newer kind needs Bronze Age and gold, and without it he trains the older one. No minute, size or target of a wave changes. Who starts after the Iron Age has every upgrade already. Where a document names other steps or none, they count, and they may add kinds on top. The minutes and numbers follow [the level](#difficulty). **The technologies are a gift:** a trigger gives each one at its minute, at no price and at once, as long as the opponent owns the building where it is researched, and only in the age that it asks for. Destroy that building, and it waits until there is one again. So a technology takes nothing from a wave. **Kinds of soldiers are paid for,** as all soldiers are: one on top is trained only while food for one whole wave of the largest size, and a fifth more, stays over, and one of a kind at a time. In a model of what comes in and what is paid, no wave of [Siege in Canaan](ascent-of-egypt/12-siege-in-canaan.md) and [Acropolis](glory-of-greece/2-acropolis.md), which have their own steps, is later or smaller than without them, and each kind on top comes at the income that we assume. Nobody has seen it in the game. The owner asked for it on 2026-12-27.

Two abilities belong to every general opponent, and no document repeats them. Both are planned and not proven:

- An army before a closed wall or gate is meant to break through it. Where a wave has a wall within 5 tiles that is in its way and, for one order of 6 seconds (two without a tower there or with the target 2 tiles away), nobody of it gets nearer to where it goes and nobody fights, who fights by hand attacks one piece together, a damaged one first, who shoots takes a tower or who is behind, and through the wall the towers come first. A piece is in the way only if it is nearer to the wave than the target is, so that a wave which hits a House or a tower stays on it, and a wave that has broken one piece breaks no second one beside it. Soldiers near them are answered first, unless they are behind the wall; after two minutes without headway it goes home ([breach.per](../src/ror_missions/scripts/general/breach.per) and [breach-strike.per](../src/ror_missions/scripts/general/breach-strike.per); the breach was seen to work with Hoplites and Bowmen ([tries 112 and 121](../tries.md))). Who may have Stone Throwers in his mission trains two once a wave of his has seen a wall: on Hard they come on top of a wave, below Hard they take places, one at most for each three men ([siege.py](../src/ror_missions/siege.py)); an approved mission gets none ([approved.json](../src/ror_missions/approved.json)). Scripts with calls have no breach.
- Villagers who are hit by towers or archers leave. They do not walk back into the same fire one after the other, and work elsewhere until it is safe.

#### Giving up

The owner, 2026-12-29: "no production buildings should also cause a resign. What happens now is it has a full complete town, but no units, no resources, no villagers and it stays in until you defeat every house." A beaten opponent of ours gives up, so that nobody hunts his last House. A message in the middle of the screen says so. He counts as defeated, so this wins no mission that his defeat does not win ([gives_up.py](../src/ror_missions/gives_up.py)). He leaves by resigning alone: nothing of ours destroys, removes or gives away what he leaves standing, so that its Market and Dock may still serve for trade. Seen at ef65ce5: his Dock, Market and Tower stay his, you can trade with the Dock and the Market at war and at peace, and his Tower goes on shooting ([try 107](../tries.md#what-the-tests-answer)).

**A town that you are meant to convert** (`converted`, yellow of [Holy Man](voices-of-babylon/1-holy-man.md)) gives up a minute after its last villager or its last building that trains, whatever soldiers and stock it has.

The owner, 2026-12-30 (ticket 4338): "No resources and no villagers: instantly give up. Production and resources: give up if no villagers and no TC. Resources and production buildings it doesn't use? Like docks or temple, instantly resign. It should only stay in the game if it has a active economy, has the ability to get back a economy, or has resources left to field an army." And: "If the army gets small to the point where they can't produce more they should do a final hail mary attack and if it fails resign."

**Who had an economy** (his sheet gives him a town, or his [buildings feed him](#resources-from-buildings)) stays only while one of these holds. A villager or a Fishing Boat that is being trained counts as there.

- He has villagers. Whom his buildings feed needs a building that trains his soldiers instead.
- He has a Town Center and 50 food for a villager. When none comes within 3 minutes, he is beaten too, and stays so until he has one.
- He has a Town Center, a building that trains his soldiers, and the price of one. He stays until that is spent.

A building whose soldiers he never trains, such as a Dock or a Temple of a land army, counts for nothing. Whether soldiers of his still stand does not matter. Otherwise he is **beaten**:

- **With fewer than 3 soldiers**, or without waves of his own (a town that only guards, one who goes after a thing or waits for a war), he goes at once.
- **With 3 or more**, all of them, guards too, leave together for his usual target, ships for that of his ships, once. No message announces it. He goes when 2 or fewer of them are left. Before they have met anybody, he goes when they have not moved for a minute (a closed wall, another island) or 5 minutes after they left. Once they have met somebody, he goes when nothing has changed for 2 minutes: none of his fell, nobody came nearer and nothing of yours fell near them. 10 minutes after they left he goes in any case. No wave, raid, landing or call is picked meanwhile. Who gets a villager again calls it off and plays on; beaten again, he goes without a second one.
- **With villagers but no building that trains**, he goes after a minute, or 3 minutes with up to 2 soldiers and 2 warships, as before.

**Who never had an economy**, because the mission only stands him there as guards, or with villagers and buildings that you are meant to convert, is no beaten economy. The owner, 2026-12-30, of red in The Great Hunt: "They don't technically have a economy, the villagers and buildings are there to be converted." He makes no last attack and goes only as before: after a minute with no soldier and no way to a new one, and 3 minutes with up to 2 soldiers and warships.

Never in the first 5 minutes, and never while a Wonder of his stands.

Where this is less than one might expect:

- A town that only guards has no waves of its own, so it goes at once, although soldiers stand.
- The last attack takes guards from their posts.
- A group holds 40. Whoever is beyond that stays at home.
- Soldiers aboard a ship do not count and join no last attack.
- Who attacks by ship lives across the water from your town in every mission: only his warships count and sail. His soldiers stay, also the few whom a mission posts on your land, so he may resign with soldiers standing.
- With fewer than 3 left he goes, also while a wave of his stands at your gate.

**A town whose buildings you must destroy gives up too.** What he leaves stands, so the goal stays to be done, and nobody hunts his Houses. Where his defeat is the goal or part of it, his giving up counts as that. A Wonder of his that stands keeps him until it is gone.

**Ships without a Dock** (the owner, 2026-12-31: "fishing ships shouldn't keep them in the game if there's no dock"): a fishing ship keeps a beaten opponent who gives up in the game only while he has a Dock, and a trade ship never does. Whoever could still build one has a villager, who keeps him anyway. Warships and Transports count as soldiers as before. An opponent who never gives up and whose defeat you need loses those ships to a trigger, once nothing else of his is left but Houses, walls and towers (a War Chest that he still holds stops it too), so that the game holds him defeated ([last_ships.py](../src/ror_missions/last_ships.py)): such as the two who hold a War Chest in [The Battle of Kadesh](reign-of-the-hittites/3-the-battle-of-kadesh.md). Not where you do not need his defeat. The Tribesmen of Enemies of Rome 1 lose theirs only once the other three enemies are defeated: their victory over you when Hannibal dies is theirs alone and might not end the match once they are out. Warships and Transports are never taken. Not seen in the game.

**Who never gives up:**

- Whom no script of ours plays: he only stands and guards.
- Who is not your enemy from the start, also one who becomes it later.
- Who holds a War Chest, an Artifact or Ruins: whether you can still take it from one who resigned is not yet seen ([try 101](../tries.md#what-the-tests-answer)).
- Who has a thing that a goal of yours takes or brings (the Stone Thrower of the Libyan Raiders).
- Who gets new soldiers sent to him (Carthage, yellow, in the fifth mission of The Rise of Rome).
- One enemy for each defeat of yours that is declared as his victory, as when Caesar dies or your last Transport is gone: whether that still ends the game once he resigned is not yet seen ([try 109](../tries.md#what-the-tests-answer)).

### Guard

A guard stands at its places, fights what comes near, and goes back. It has no economy, and does not come to the player. Soldiers of a general opponent who stay at home are guards too: 25 seconds after the last enemy near their post is gone, each goes back to the post nearest to him ([guards_home.py](../src/ror_missions/guards_home.py); seen on the Acropolis from 16 and 20 tiles after 25 seconds, not seen with a landing).

### Difficulty

The mission, its map, its stocks and its goals are the same on every level. *Settings* are for Moderate, and the other levels change them as this table says. All numbers are first guesses. The level is always the one that the player chose for the game.

| | Standard | Moderate | Hard |
|---|---|---|---|
| How long its sources last | See [below](#sources-that-last-longer) | The same as on Standard | Half as long again |
| Villagers and ages | Two thirds of the villagers. Waits a few minutes before each new age | As the document says | Half as many villagers again. Advances as soon as it can |
| How often it attacks | First attack after 1.5 times the minutes, and pauses 1.2 times the minutes | First attack as the document says, and pauses two thirds of the minutes where a town [attacks](#attacks-come-more-often) | First attack after three quarters of the minutes, and pauses half the minutes |
| How large | Two thirds of the soldiers | As the document says | A third more |
| Better habits | None beyond the general opponent | It rebuilds lost villagers first, and calls soldiers home when its town is attacked | Also builds towers beside its mines and woods, and sends small raids against villagers who work outside |

- **Every level keeps the character of an opponent.** What a document says it *never* does counts on Hard too, and so do the limits of its technology. An opponent that may not build towers builds none.
- **The two abilities of the general opponent are on every level.** They are repairs and no difficulty.
- **More villagers and better habits come before gifts.** A player pays for its soldiers with what it gathers. Whoever has a town gets no trickle from us, and whoever attacks and has none gets one [from his buildings](#resources-from-buildings). A gift once at the start is the last resort, the same on every level: the Libyans of [Naval Warfare](ascent-of-egypt/10-naval-warfare.md) get wood and food for their ships, the Minoan Scouts of [The Conquest of Crete](glory-of-greece/3-the-conquest-of-crete.md) food for their first villagers, and the pirates of [Colonization of Ionia](glory-of-greece/5-colonization-of-ionia.md) food. Its line *Difficulty* says so openly, with the amount.
- **The population limit is 200 for everybody**, on every level ([comfort](../comfort.md)). Many opponents start with more than the original 50, and at their limit they train nobody and replace no villager. How large a wave is stays with *Settings*.
- **Late on Hard the waves are larger.** From minute 15 a wave of a town that attacks by land takes one soldier more for every minute, up to twice its largest wave, and never more than three in five of those who may leave, so the others stay with the guards. A group of the game holds 40. A rich town, with 800 of food and of wood unused, takes four in five and does so at once, but no wave is more than half as large again as the last; who is still out does not count among those who may leave; whoever builds a monument takes none of this; it also keeps half a sheet more at home and researches what its document gives it later. Whoever keeps his times under [Attacks come more often](#attacks-come-more-often) keeps the smaller help: from minute 20 a quarter of those beyond the size, up to half the largest wave. Not for attacks by sea. The owner, 2026-12-28: only on Hard and late, and after playing it "Still too easy" ([surplus.py](../src/ror_missions/surplus.py)).
- **A guard stays the same on every level.** A mission with only guards, such as [The Caravan](voices-of-babylon/6-the-caravan.md), has no difficulty of its own today.

#### Attacks come more often

Where a town stands behind the attacks, the pause between two of them is shorter than the document says (2026-12-28, after most of an army stood at home in Siege in Canaan): 0.8 times the pause of the level on Standard, two thirds of it on Moderate and half on Hard, and never under two and a half minutes unless the document says less. A town that could not pay for its attacks at that rate waits longer, at most as long as the document says ([Attacks are paid for](#attacks-are-paid-for)). It counts for waves, landings and fleets, and stands in [settings.py](../src/ror_missions/settings.py) alone. First attacks and the sizes of the waves stay. A wave still grows by so much with each wave, so it reaches its largest size earlier. The larger waves late on Hard grow by the minute. **As before:** a weak town, a town that saves for a goal of its own (Farming, a Wonder), an enemy who is at first no enemy (the trade of Trade, the tribute of Coup, Holy Man) and everybody without a town.

### No more warships than they use

The owner, 2026-12-29, of Lord of the Euphrates: "yellow overbuilds navy". In every mission and on every level, a town with a harbour owns at most its next ship wave, its guards, two ships that go with a transport and two more ([ship_limit.py](../src/ror_missions/ship_limit.py)). Ships of an earlier wave that still live at sea count, and the next wave takes them, so only the lost ones are built anew. The ships of a wave are ordered only shortly before it: 45 seconds for each, and 90 more. A town raises at most two Docks beyond need, or as many as the document gives it. Minutes and sizes of the ship waves stay. Ships that stand on the map at the start are not taken away. The Tigris Valley and I Shall Return are left as in version 930, which the owner calls perfect (2026-12-30): no limit there.

### Transports leave with soldiers

The owner, 2026-12-29, of Lord of the Euphrates: "en sends empty transports". The ship sailed 40 seconds after its soldiers were told to board, whether or not anybody was aboard. Now it leaves only with half a ship or with all who were picked, when those are fewer. Otherwise they are told again, three times with 30 seconds each, then those on land go home and it is tried again after the pause; who is aboard stays aboard and counts for the next voyage. It counts as aboard whoever is no longer found on land, so one who died on the way counts too ([loading.py](../src/ror_missions/loading.py)). Every opponent who lands does this. Not seen in the game.

The voyage waits less (2026-12-30): the ship leaves once nobody of the picked has stood on land for 5 seconds, and no longer only when the 40 seconds to board are over; where some still walk then, they are told again and have 30 seconds more before half a ship is enough; it turns home within 5 seconds of the last man stepping ashore; and an escort comes to the harbour while the men board and then follows the ship every 5 seconds. Not in an approved mission, at present all eight of Voices of Babylon: the owner approved them on 2026-12-30, and the scripts of their opponents stay as in version 1024 until he says otherwise ([approved.json](../src/ror_missions/approved.json)). Not seen in the game.

**Survivors** of a wave hold the next one up past its time for two minutes on Standard, one on Moderate and not at all on Hard; where a town keeps its times, a weak or calm one, for one pause. Nobody calls them home: the next wave may take them along. Only who goes after a stolen thing, takes turns or waits for a war holds back until his wave is gone, at most 15 minutes. **No attacker stops for good** (2026-12-29, after Ramesses stopped): a wave that is a whole pause late goes with the men there are, from three on, and the next one is as large as planned again. A wave on land that stands for about a minute with nothing in front of it to hit goes home.

#### Attacks are paid for

Attacks that come more often must not become smaller. For each opponent whose attacks press, and each level, the sum is taken: what the largest wave and the voyages ask in a minute, all lost, against what the villagers bring. With the document's pause a town pays for some part of that size. With the shorter pause it must pay for as much: where it does not, it gets more villagers, up to half as many again (at most 40), and only where that is not enough a longer pause, never longer than the document's ([economy.py](../src/ror_missions/economy.py)). So on Moderate and Hard many towns have more villagers than their document says. No stock is given. After his first wave such a town saves for soldiers in the last third of a pause only, and never while it has fewer than two thirds of the villagers that it wants. The incomes are our assumption, and nobody has measured them. In such a town soldiers of a wave's kinds beyond the next wave wait until it has its villagers, not while it is under attack, not on Easy, and not where soldiers land. Gold above 500, or the price of one of its largest waves where that is more, goes to wood and food; while it saves for the Iron Age, only gold above its price of 800 and one wave (we assume the price of the original game). So that each gatherer of food can bring his, such a town builds a Farm for each of them for whom no berries or animals are left within 40 tiles of home, with 300 wood or more. The higher numbers of soldiers that come with more buildings are not in the sum: they are the most that he may have at home, not what he loses in a minute, so they cost once and do not make a wave smaller.

#### Where trained soldiers wait

Idle soldiers do not stay around the building that trained them, where villagers could not get through (2026-12-28). Each such building sends whoever it trains to its place, and whoever stands idle at its door is sent there, also where guards of the start have a post nearby. A guard who started at a door stays. Nobody is sent while an enemy is near the door or the place, and the same door not again for 25 seconds. This holds in every mission; where attacks do not press, nothing else changes. A town has up to eight places with room for them, away from the Dock, the mines, the Town Center, the places that take what villagers bring, gates and doors, and nearer to you than the building where it can. Where a town is crowded a place is small. It is reached on foot from the building and no farther from it than soldiers go to help each other. Whoever lands keeps them where the transport can take them, and whoever sends only those from near home keeps them near home. A building with no such place keeps its soldiers as before. Every 25 seconds, while no enemy is near a place, whoever stands idle and in no wave is called to the nearest one. Soldiers who stood guard at the start keep their places ([rally.py](../src/ror_missions/rally.py), [guards_home.py](../src/ror_missions/guards_home.py)). A training building that was not there at the start does the same: it sends whoever stands at its sides to the nearest gather place ([built_later.py](../src/ror_missions/built_later.py)).

#### Buildings that train

On Hard a town whose attacks press (above) goes for as many buildings that train as its economy can feed (2026-12-28, after playing: 4 or 5 on a full economy, fewer on a smaller one, more on a larger one). By the villagers who work: up to 15, two; up to 22, three; up to 32, four; up to 39, five; from 40, six. A full economy is that of a town on Hard, mostly 23 to 36 villagers; six is for the few largest. No more than the villagers can feed, a building for every 100 that they bring in a minute. Only kinds that it trains from the start, the ones it uses most first, and Docks alone for who attacks by ship, two of them at most or as many as the document gives. What stands and what the sheet builds counts, and is the least. A building or a kind of soldier that a condition of the mission wants razed or killed is not added to, and his other buildings take the places; where all of them are wanted razed, as with the Fujiwara of Yamato 8, he gets nothing more. Siege weapons, healers and transports keep the document's numbers, and the extra soldiers stop while the free places in the population are no more than what those still lack. One at a time, and only with 300 wood or more, after the wood of a first transport. They train at once, and each number of soldiers grows by a quarter for every building that the town goes for beyond two, as far as the population allows ([production.py](../src/ror_missions/production.py)). Where nothing can be placed, nothing is built. Easy and Moderate are as before. Not seen in the game.

#### Room for people

Room for people comes from Houses and Town Centers, and whoever cannot build them gets it by a trigger. So do four towns that find no land for more Houses and stopped training although they were rich (seen 2026-12-28; that lack of room is the reason is our reading of an earlier test, not seen here): the Libyan Raiders of Naval Warfare, the Canaanites of Siege in Canaan, the Minoans of The Conquest of Crete and the Mari Raiders of The Tigris Valley. They get room for all the villagers and soldiers that they want ([room.py](../src/ror_missions/room.py)).

#### Resources from buildings

The owner, 2026-12-27: "In missions where the enemy is expected to attack you, and they have no way to build an economy we should give them a small trickle of resources, the resources should be tied to their buildings, so that destroying a building (even a house or tower) slows down how quickly they can build. For example in the trading missions the enemy dock should give them wood needed for warships, wonder of the world a mix so that they can train new units. A destroyed production build still helps, and any destroyed building slows down the rate. This should also be tied to difficulty, trickle is higher the higher the difficulty. Missions with no production stay the same."

- **Who:** every computer player who attacks by himself, has no town that gathers, and owns a building that trains what he attacks with. His script trains up to his numbers, and his waves are as before. Whoever leaves only when you take his thing, as Babylon does for its War Chest, gets none. Babylon of the Raid on Babylon, which also raids late, does get it. So do the Gutians there while they have 4 villagers or fewer (#4319).
- **What:** the price of what he trains, by the game's data. A fleet gets wood, and soldiers get food, wood and gold.
- **How much:** every building that stands at the start brings the same share, houses and towers too, walls and gates not. With all of them he gets, in the pause between two waves of a level, the price of one wave of middle size. Waves are larger and come sooner on a higher level, so he gets more there. A player who lands also gets the soldiers of the voyages in that time.
- **Only what he lacks:** he gets a resource only while he has less of it than about one wave costs, and at least as much as the dearest thing that he trains. Without that limit his stock would pay for wave after wave, and a lost building would change nothing. Whoever starts rich gets nothing until he has spent it.
- **How:** one trigger for each building, level and resource, which gives while the building is his ([trickle.py](../src/ror_missions/trickle.py)). The trigger of the level asks the game for the difficulty. A building that he adds brings nothing, and one that is destroyed or converted brings him nothing more.

Each sheet names the amounts.

#### Sources that last longer

An opponent gets more out of each tree, mine, bush and farm than you do, and gathers it more slowly. It is the idea of the Maya in AoE2: what they gather lasts longer, and they do not get it faster. The owner wants it for three reasons. The opponent does not run dry and lose its force. A base that you take still has something left for you. And its villagers stay at home, instead of walking far for the next mine and dying on the way.

| First guess | You | Opponent |
|---|---|---|
| What 100 wood in a tree gives in the end | 100 | 150 |
| How fast a source gets smaller | 100% | 60% |
| What a villager brings home in a minute | 100% | 90% |

**On Hard its sources last half as long again**, at the same income: 100 wood in a tree give 225, and the villagers take 40% as fast. The owner, 2026-12-27: "for all hard missions can we make then enemies resources last 50% longer? We should decrease the rate to compensate, just so they don't run out of steam". We read "hard missions" as the level Hard.

**The rule behind the numbers:** the income of a villager is never above yours, on no level. So this is no gift, and Hard gets its strength from more villagers. What is left in a source when you take it is yours at your own rate.

**How the build does it:** by two kinds of trigger, without a script of the game. The data gives each player a factor for what he gets out of a source, and each trade of a villager its own speed. The technologies "Resources last +15%" to "+300%" of the game change the same numbers, and leave the income of all trades but farmers as it is. **Not known:** whether triggers change both in play. [Try 11](../tries.md#sources-that-last-longer) asks that. The missions have it already. If only the speed changes, it goes out again, because slower villagers alone would only weaken the opponent.

#### The original and the game

**The original.** AoE1 DE has five levels: Easy, Standard, Moderate, Hard and Hardest. Its own help says that computer players on higher levels attack earlier, more often and with larger armies, and that on easier levels their economy is weaker and they advance more slowly. It says nothing about single missions, and names no better habits. So the first three rows follow the original, and the fourth is the owner's wish.

**What we can ask in the game.** This is what public documents say about AoE2 DE. Nobody has tried it in Return of Rome.

- A trigger has the [condition Difficulty Level](https://ugc.aoe2.rocks/scenarios/triggers/conditions/conditions/), so a scenario can give an order on one level only.
- An AI script has the [fact `difficulty`](https://airef.github.io/commands/commands-details.html#difficulty). It counts backwards: 4 is the easiest level, 3 Standard, 2 Moderate, 1 Hard, 0 Hardest and -1 Extreme. A script can also load whole parts for one level only.
- In a scenario the game itself makes some attack numbers of a script smaller: to 0.8 of the number on Hard, 0.6 on Moderate and 0.4 on Standard. Our scripts must switch that off with [`sn-do-not-scale-for-difficulty-level`](https://airef.github.io/strategic-numbers/sn-details.html#sn-do-not-scale-for-difficulty-level), or our own table would count twice.
- To try first: which of these values each level of the menu gives in Return of Rome, and whether that switch works.

**Later, for AoE2 DE.** The rows stay, and a game gets its own columns and habits. AoE2 DE has more levels, and a script there can also ask how well shooters keep their distance and dodge. The owner calls difficulty a critical question for that game, so nothing in this table is a promise for it.

## What goes for all missions

### Enemies of each other

Every opponent goes for you. Opponents who are enemies of each other do not seek each other out, but fight when they meet. The owner, 2026-12-26: "All enemies focus you, but if they do run into each other they should fight."

### Answered by the owner

The owner has played every campaign of AoE1 and AoE2. What he remembers comes after the wiki and before the file ([which source decides](#which-source-decides)), and the test suite proves it for Return of Rome.

- A converted villager can found a Town Center in the Stone Age, as at a nomad start ([try 3](../tries.md)).
- Any surviving unit keeps a player in the game. He saw it in [The Caravan](voices-of-babylon/6-the-caravan.md), which is lost when you have no unit left. [Holy Man](voices-of-babylon/1-holy-man.md) starts with one Priest, and some Roman missions with a unit or two ([try 2](../tries.md)).

### Players who are neutral

In the original, a neutral player answers an attack, and you attack him as he is. In Return of Rome, units of players who are neutral to each other did not fight at all, as the owner saw in Skirmish. In [a rehearsal](../tries.md#what-the-rehearsal-showed) on a map of ours, soldiers did fight as soon as they met. So:

- **An opponent who is neutral in the original starts as your enemy**, both ways, except where a mission is about peace. The owner, 2026-12-29: "Babylon 1: start as enemies", and of the Canaanites in [Trade](ascent-of-egypt/7-trade.md): "make them enemies here as well".
- One exception is the Soga in [Coup](yamato/6-coup.md): they are your ally in the original too, and ask for tribute. War begins when a payment is missed, or when you have them no longer as an ally. A test reads the built files and names this exception.
- The other is red of [The Assassins](yamato/1-the-assassins.md), neutral both ways by the owner's word: "Red can be neutral". It has no soldier and trains none, so only its buildings stand there.
- Computer players who are neutral to each other are allies.

Every stance that differs from the original stands with its reason in [alliances.json](../src/ror_missions/alliances.json), and in the facts of its mission. A test reads the built files and compares.

The owner, 2026-12-26: "You'll need to by hand change diplomacy with them to enemy first, then you can attack them". So it is with the Soga: neutral or enemy ends the alliance.

Nobody wins by an alliance: our maps count only the goals of the mission. In [our second look](../tries.md#the-second-look) an order to attack an ally did nothing, so attacking cannot begin the war. Not known before a test: what an ally shows you of his land.

### Locked alliances

**Alliances are locked in every mission** (the owner, 2026-12-30: "otherwise you can unfriend red and cheat the map"): no stance can be changed by hand. Coup is the one exception, because there you may end your alliance with the Soga yourself. The goals of every mission are triggers of ours, so a won mission does not depend on the game's allied victory, and no mission but Coup asks you to send anything or changes a stance by a trigger. What the lock does in the game must be seen ([try 119](../tries.md)).

### An ally's sight

**You do not see what your ally sees before you research Writing** (the owner, 2026-12-30, of Capture: "No shared vision with red"). A start in the Iron Age comes with Writing ([F-0056](../../../research/findings/F-0056-a-start-in-the-iron-age-shares-an-allys-sight.md)). So where you start so late and have an ally, Writing is off in your options, and a trigger switches it on again where you can have a Government Center. A start in an earlier age needs nothing. No trigger touches resource 50 ([F-0057](../../../research/findings/F-0057-a-change-of-resource-50-shows-an-allys-sight.md)). [writing.py](../src/ror_missions/writing.py) does it for every mission.

### Landings

**Computer players must be able to land soldiers from ships.** The owner saw two missions where they do, and guides tell it of thirteen more. So this is no wish for later. Without it these missions lose their main danger, or much of it. Our orders to transports landed nobody in earlier tests ([F-0013](../../../research/findings/F-0013-transports-do-not-land-by-order.md)). In [a rehearsal](../tries.md#what-the-rehearsal-showed) a script of ours landed four soldiers on a beach. The game did not do it by itself. The part for the missions is written, and its [test](../tries.md#landing) was good on 2026-12-27. Seventeen opponents in fifteen missions use it, so that a look in the game shows it: Ascent of Egypt 10 and 11, Glory of Greece 5, Voices of Babylon 2, 4 and 7, Yamato 4 and 6, The Rise of Rome 2, The First Punic War 2 and 3, Ave Caesar 1, and Imperium Romanum 1, 2 and 4.

| Mission | Who lands | How we know |
|---|---|---|
| [Naval Warfare](ascent-of-egypt/10-naval-warfare.md) | Libyan Raiders (2) | seen |
| [A Wonder of the World](ascent-of-egypt/11-a-wonder-of-the-world.md) | Canaanites (2), "one of the most oppressive parts of the mission" | seen |
| [The Trojan War](glory-of-greece/4-the-trojan-war.md) | Troy (2) | Full guide, Hints guide |
| [Trade](ascent-of-egypt/7-trade.md) | Not said who. The owner saw none | Hints guide |
| [Colonization of Ionia](glory-of-greece/5-colonization-of-ionia.md) | Luwians (2) | Full guide |
| [The Tigiris Valley](voices-of-babylon/2-the-tigiris-valley.md) | Mari Raiders (3), Elam Raiders (4), a few | Full guide |
| [I Shall Return](voices-of-babylon/4-i-shall-return.md) | Elamites (2), on your new coast | Full guide, Campaign guide |
| [Lord of the Euphrates](voices-of-babylon/7-lord-of-the-euphrates.md) | Western Aramaeans (3), the main danger | Full guide |
| [Coup](yamato/6-coup.md) | Soga (2), when you have moved | Full guide |
| [Pyrrhus of Epirus](the-rise-of-rome/2-pyrrhus-of-epirus.md) | Army of Pyrrhus (2), with elephants | Full guide, Wiki excerpt |
| [Caesar's Revenge](ave-caesar/1-caesars-revenge.md) | Cretan Pirates (3) | Wiki excerpt, Full guide |
| [The Battle of Actium](imperium-romanum/1-the-battle-of-actium.md) | Marc Antony (2) and Egyptian Forces (4), on your new coast | Full guide, Campaign guide |
| [The Year of the Four Emperors](imperium-romanum/2-the-year-of-the-four-emperors.md) | Otho (4), a few Archers | Wiki excerpt |
| [The Battle of Mylae](the-first-punic-war/2-the-battle-of-mylae.md) | Romans (2) | Wiki excerpt |
| [The Battle of Tunis](the-first-punic-war/3-the-battle-of-tunis.md) | Romans (3) | Wiki excerpt |

### The versions of the studio

Return of Rome has two of these campaigns already. The studio [added Ascent of Egypt and The First Punic War](https://ageofempires.com/news/additional-campaigns-come-to-return-of-rome) in September 2023, and announced Glory of Greece and Voices of Babylon for later. Whether those two came, we have not found out. By their titles they are the missions of 1997, such as *Naval Battle*, and not those of AoE1 DE. So AoE1 DE stays our only reference. But they show what Return of Rome can do, for example whether soldiers land in its *Naval Battle*. Nobody of us has looked yet.

### Gaia

Many missions hold soldiers, villagers or whole towns of Gaia. They are there for the person, who gets them by finding them. **A computer player never gets them**, unless the mission shows that it should, and today none does. The facts list them. Artifacts, Ruins, Discoveries and War Chests of Gaia are another thing: they belong to whoever captures them, and a goal of a computer player can ask for them.

**Who waits for you stands there from the start** (#4341). The owner, 2026-12-29: "For things like this just place gaia units, the only thing we need to do weird is for buildings." and "For buildings we can use gaia as well, just swap the buildings out when it's time". So people, animals and machines of nobody who are meant for you stand on the map as Gaia units, in every mission, and join you by the game's own way or by the trigger of their camp, with one line. A building stands as Gaia's and is made anew as yours when you come. For a short time on 2026-12-29 a white flag stood for each of them where an enemy throws stones (#4321); that is gone. What we lose: a stone or a shot can hit them before you come. In Raid on Babylon the four captives are gone early then. The owner: "you need to grab them early, you can't survive without them so that's fine". Its hint says where they are and to fetch them early.

In Return of Rome single soldiers of Gaia also join a player who finds them, as far as we know. Buildings may not: in the owner's old version a trigger had to hand over the town in [Caesar's Revenge](ave-caesar/1-caesars-revenge.md). Such a trigger is the substitute where the game does not do it. Every build has it for each camp of nobody with a building, as one whole: when a villager, a soldier or a Priest of yours comes within 4 tiles of the camp, what still belongs to nobody there is yours ([handover.py](../src/ror_missions/handover.py)). [The third look](../tries.md#the-third-look) saw it work in The Conquest of Crete and Raid on Babylon, before the trigger looked at several areas. **It says so.** The owner, 2026-12-28, of "A village has joined you": "Never in normal chat, make it a notification - a message in the middle of the screen." A line stands there for 10 seconds, on a panel of its own so that it replaces no objective, demand or version ([joined.py](../src/ror_missions/joined.py)). A camp with a building says it when its trigger hands it over: a town with a Town Center, a village with three Houses or more, one kind of building by its name, two or three different things one by one, and else a camp. All other men and ships of nobody are named when they become yours, also by the game's own way: by their kind, or as soldiers or ships when they are of several. Those who stand within 10 tiles of each other are one group, and a group says one line, once, so those who join it later are not named again. No line names a number, and it says more than one only when you have two of them. Nothing is said when nothing comes. Two lines never stand at once: the second waits the 10 seconds of the first. A condition that asks who has a dead thing spoils its whole trigger, so each thing that is counted has a trigger of its own ([F-0051](../../../research/findings/F-0051-a-condition-on-a-dead-object-spoils-its-trigger.md)). What is yours in the first seconds is not news and gets no line.

**They look like your own.** A building that changes hands keeps the flat look of nobody for ever, whatever architecture, age or research nobody has. So each building of the camp is removed and made anew for you: it has the look of your people, changes with your ages, and has full hit points. That happens only while it stands and no opponent has it: what was destroyed from afar stays destroyed, and what an enemy took stays his. One that the game had already given you is made anew too, and loses what it was training, because it would keep the look of nobody for ever. The owner, 2026-12-27, on Crete: "it has the wrong architecture - it's egyptian, should be greek, the buildings are also in the wrong age". Measured in the game the same day: a Town Center and Houses come on the same tiles and count for the room of your people, and a building that the game had already given you is there once afterwards. The chat says "House Built" for each. A Dock comes anew only with a beach under it, as every Dock of these camps has: on water alone one was removed and none came. Farms, walls and all people change hands as before, and a Farm looks the same for everybody. A new building comes also where a soldier stands, and shuts him in, so it matters that nothing of the file stands on the ground of one. Whether the game also gives the buildings to a computer player who comes by first must be tried, and then prevented.

### Colours

The files hold no colour: the game gives it by the number of the player, and its texts name it. So player 1 is blue, 2 red, 3 yellow, 4 brown, 5 orange, 6 green, 7 purple and 8 cyan. Return of Rome has no brown, and its grey is known as the colour of Gaia and of neutral players. So player 4 gets the first colour that nobody else in the mission has, always tried in this order: purple, cyan, green, orange, yellow, red, blue. That is purple in every mission but [The Birth of Rome](the-rise-of-rome/1-the-birth-of-rome.md), where player 7 is purple and player 4 becomes cyan. There is no mission in which none is free.

### Technology

Every civilization, age and building that the original can switch off exists in Return of Rome.

**A limit stands at the trunk:** the building or the age that the original switches off, never a list of single units. What hangs on it goes with it. A document names only the limits that change something. What the file switches off although the player could not have it anyway stands in one line below the table of the mission. The table here shows this for a people that lacks nothing. `ror-missions tree` reads the tree from the data file of the original, and nothing in the table is written by hand. Part 2 of a document says what follows for each player, with what the player's own people lack.

The last column counts from the Stone Age: the Bronze Age needs two buildings of the Tool Age, and so on.

<!-- The tree, made by `ror-missions rules`. Do not edit it. -->

| Switched off | Buildings that go with it | People, ships, walls and towers | Technologies | From the Stone Age |
|---|---|---|---|---|
| Granary | Farm, Government Center, Market, Temple, Town Center | Ballista Tower, Small Wall, Sentry Tower, Medium Wall, Fortified Wall, Guard Tower, Watch Tower, Priest, Juggernaught, Helepolis, Heavy Catapult, Chariot Archer, Chariot, Legion, Centurion, Scythe Chariot | Afterlife, Monotheism, Fanaticism, Mysticism, Astrology, Zealotry, Polytheism, Wheel, Coinage, Plow, Artisanship, Nobility, Engineering, Alchemy, Irrigation, Domestication, Ballistics, Woodworking, Gold Mining, Stone Mining, Craftsmanship, Siegecraft, Architecture, Aristocracy, Writing, Medicine, Sacrifice, Logistics | all ages |
| Storage Pit | nothing | Heavy Horse Archer, Cataphract, Armored Elephant | Leather Armor for Infantry, Leather Armor for Archers, Leather Armor for Cavalry, Scale Armor for Infantry, Scale Armor for Archers, Scale Armor for Cavalry, Toolworking, Bronze Shield, Chain Mail for Infantry, Chain Mail for Archers, Chain Mail for Cavalry, Metalworking, Metallurgy, Iron Shield, Tower Shield | all ages |
| Dock | nothing | Fishing Boat, Trade Boat, Light Transport, Scout Ship, Fishing Ship, War Galley, Merchant Ship, Trireme, Heavy Transport, Catapult Trireme, Juggernaught, Fire Galley | nothing | all ages |
| Barracks | Academy, Archery Range, Siege Workshop, Stable | Helepolis, Heavy Catapult, Heavy Horse Archer, Stone Thrower, Catapult, Bowman, Improved Bowman, Composite Bowman, Ballista, Chariot Archer, Horse Archer, Elephant Archer, Clubman, Axeman, Short Swordsman, Broad Swordsman, Long Swordsman, Scout, Chariot, Cavalry, War Elephant, Heavy Cavalry, Hoplite, Phalanx, Legion, Cataphract, Centurion, Slinger, Camel Rider, Armored Elephant, Scythe Chariot | nothing | not beyond the Tool Age |
| Market | Farm, Government Center, Temple, Town Center | Ballista Tower, Priest, Juggernaught, Helepolis, Heavy Catapult, Chariot Archer, Chariot, Legion, Centurion, Scythe Chariot | Afterlife, Monotheism, Fanaticism, Mysticism, Astrology, Zealotry, Polytheism, Wheel, Coinage, Plow, Artisanship, Nobility, Engineering, Alchemy, Irrigation, Domestication, Ballistics, Woodworking, Gold Mining, Stone Mining, Craftsmanship, Siegecraft, Architecture, Aristocracy, Writing, Medicine, Sacrifice, Logistics | all ages |
| Archery Range | Siege Workshop | Helepolis, Heavy Catapult, Heavy Horse Archer, Stone Thrower, Catapult, Bowman, Improved Bowman, Composite Bowman, Ballista, Chariot Archer, Horse Archer, Elephant Archer | nothing | all ages |
| Stable | Academy | Scout, Chariot, Cavalry, War Elephant, Heavy Cavalry, Hoplite, Phalanx, Cataphract, Centurion, Camel Rider, Armored Elephant, Scythe Chariot | nothing | all ages |
| Temple | nothing | Priest, Legion | Afterlife, Monotheism, Fanaticism, Mysticism, Astrology, Zealotry, Polytheism, Medicine, Sacrifice | all ages |
| Government Center | Town Center | Ballista Tower, Juggernaught, Centurion, Scythe Chariot | Nobility, Engineering, Alchemy, Ballistics, Architecture, Aristocracy, Writing, Logistics | all ages |
| Siege Workshop | nothing | Helepolis, Heavy Catapult, Stone Thrower, Catapult, Ballista | nothing | all ages |
| Academy | nothing | Hoplite, Phalanx, Centurion | nothing | all ages |
| Town Center | nothing | nothing | nothing | not beyond the Stone Age |
| Wonder | nothing | nothing | nothing | all ages |

<!-- End of the facts. The rest is written by hand. -->

A second Town Center needs a Government Center. The first one does not.

**Not known, and to be tried in both games:**

- Does a switched-off building that already stands go on working? We count that it does. It matters for the pirates in [Caesar's Revenge](ave-caesar/1-caesars-revenge.md) and for the Izumo in [The Mountain Temple](yamato/4-the-mountain-temple.md).
- Does Return of Rome cut the same things off when the building in front of them is off? In the old version the Archery Range and the Stable could be built without a Barracks. It matters in [The Dawn of a New Age](ascent-of-egypt/4-the-dawn-of-a-new-age.md), [Xenophon's March](glory-of-greece/7-xenophons-march.md), [The Mountain Temple](yamato/4-the-mountain-temple.md) for the Kibi, [Caesar's Revenge](ave-caesar/1-caesars-revenge.md) for all pirates, [The Invasion of Britain](ave-caesar/2-the-invasion-of-britain.md) for you and Cassivellaunus, and [Crossing the Alps](enemies-of-rome/1-crossing-the-alps.md).
- Who starts "after the Iron Age" has all technologies. Does that leave walls and towers when the Granary is off? By the tree they hang on the Granary, but their technologies are done. It matters for you in Xenophon's March and in The Invasion of Britain.

Return of Rome has things that the texts of AoE1 DE do not know, such as gates and the Trade Cart. The owner wants them on in every mission. They follow the trunk that they hang on, and stand in the list of comfort.

### Opponents that outrange your start

In [Raid on Babylon](reign-of-the-hittites/2-raid-on-babylon.md) the owner met chariot archers that shot further than anything he had, stepped back, and shot again. The table lists where that can happen: an enemy has mounted shooters, or can train them in his first age, and they reach 7 tiles while your soldiers at the start reach less. Shooters on foot and siege weapons are not in it, because you can catch them. Whether the opponent does it in the original is another question, for the [watch list](watch-list.md).

What follows for a build (proposed): on Moderate the first such group comes later and stays small, and it never comes before you could have trained shooters or cavalry of your own. Only Hard may break that.

<!-- The ranges, made by `ror-missions rules`. Do not edit them. -->

| Mission | Your longest range | On the map at the start | Can train them in his first age |
|---|---|---|---|
| [Siege in Canaan](ascent-of-egypt/12-siege-in-canaan.md) | 6 | nobody | Canaanites (2): Chariot Archer |
| [Alexander the Great](glory-of-greece/8-alexander-the-great.md) | 0 | nobody | Satrapy of Eber-Nari (3): Chariot Archer, Horse Archer; Persian Army (4): Horse Archer, Heavy Horse Archer |
| [The Tigiris Valley](voices-of-babylon/2-the-tigiris-valley.md) | 5 | nobody | Elam Raiders (4): Chariot Archer |
| [Lord of the Euphrates](voices-of-babylon/7-lord-of-the-euphrates.md) | 0 | nobody | Western Aramaeans (3): Chariot Archer |
| [The Conquest of Nineveh](voices-of-babylon/8-the-conquest-of-nineveh.md) | 0 | Nineveh (2): Chariot Archer, Horse Archer; Nimrud (3): Chariot Archer | nobody |
| [Jinshin War](yamato/7-jinshin-war.md) | 0 | Emperor Kobun (2): Horse Archer | nobody |
| [Fujiwara Revolts](yamato/8-fujiwara-revolts.md) | 6 | Fujiwara (2): Chariot Archer | Fujiwara (2): Horse Archer, Heavy Horse Archer |
| [Raid on Babylon](reign-of-the-hittites/2-raid-on-babylon.md) | 0 | nobody | Babylon (3): Chariot Archer; Yamhad (4): Chariot Archer |
| [Pyrrhus of Epirus](the-rise-of-rome/2-pyrrhus-of-epirus.md) | 6 | nobody | Army of Pyrrhus (2): Horse Archer, Heavy Horse Archer |
| [Caesar's Revenge](ave-caesar/1-caesars-revenge.md) | 0 | Cilician Pirates (4): Horse Archer | nobody |
| [The Siege of Alesia](ave-caesar/3-the-siege-of-alesia.md) | 6 | Vercingetorix (4): Heavy Horse Archer | nobody |
| [Zenobia, Queen of Palmyra](imperium-romanum/4-zenobia-queen-of-palmyra.md) | 0 | nobody | Queen Zenobia (2): Chariot Archer |
| [The Coming of the Huns](imperium-romanum/5-the-coming-of-the-huns.md) | 6 | Huns (2): Horse Archer | Huns (2): Heavy Horse Archer |
| [Odaenathus, Lord of Palmyra](enemies-of-rome/4-odaenathus-lord-of-palmyra.md) | 5 | Persia (2): Horse Archer | Persia (2): Heavy Horse Archer |

<!-- End of the facts. The rest is written by hand. -->

### Wonders

**No player may build a Wonder, unless the mission allows it.** This is the owner's rule, to prevent a cheap win. The files leave the Wonder switched on in most missions, also where nothing counts it. We allow it only where the file gives it a use: somebody must own one, somebody must lose one that does not stand yet, or the standard rules let everybody win by one. A document mentions the Wonder only then. A Wonder that stands on the map from the start is not touched by this.

The table shows who could build one by the file. The Fujiwara (2) never do, as the owner saw, and Nineveh (2) builds one and never a second.

<!-- The Wonders, made by `ror-missions rules`. Do not edit them. -->

| Mission | Who may build a Wonder |
|---|---|
| [A Wonder of the World](ascent-of-egypt/11-a-wonder-of-the-world.md) | you |
| [Alexander the Great](glory-of-greece/8-alexander-the-great.md) | you, Satrapy of Lydia (2), Satrapy of Eber-Nari (3), Persian Army (4) |
| [The Conquest of Nineveh](voices-of-babylon/8-the-conquest-of-nineveh.md) | Nineveh (2) |
| [Fujiwara Revolts](yamato/8-fujiwara-revolts.md) | you, Fujiwara (2) |
| [The Battle of the Metaurus](the-rise-of-rome/4-the-battle-of-the-metaurus.md) | you, Hannibal (2), Hasdrubal (3) |
| [The Year of the Four Emperors](imperium-romanum/2-the-year-of-the-four-emperors.md) | you |
| [The Coming of the Huns](imperium-romanum/5-the-coming-of-the-huns.md) | you, Huns (2), Visigoths (3), Alans (4), Ostrogoths (5) |
| [The Battle of Tunis](the-first-punic-war/3-the-battle-of-tunis.md) | you |

<!-- End of the facts. The rest is written by hand. -->

### Comfort

The original limits every player in every mission to a population of 50. The owner wants some comfort, such as a limit of 200. That is one list for all missions, [comfort.md](../comfort.md). A document names an item of it only where the item would break that mission.

**Who has to build something does not win by conquest.** The owner, 2026-12-27: "a mission that you are required to build something, or build something specifically somewhere shouldn't be winnable by conquest". So where a goal is a building of yours, only the goals win, also when the file counts the defeat of all enemies. Those missions stand in the table under [The form](#the-form). Soldiers whom you must have somewhere are no building.

**Who can never build wins only by the goals.** The owner, 2026-12-29, of The Caravan: "The caravan is a no build mission so defeating all enemies isn't an alternative". So where you have no villager and no Town Center, and find none that belongs to nobody, the defeat of all others does not win, also when the file counts it. A Priest who could convert a villager of an enemy does not count. A goal to defeat somebody stays, as in [Skirmish](ascent-of-egypt/5-skirmish.md).

**To defeat all enemies wins, where it makes sense.** The owner wants this as an item of comfort. Most files count it already, and part 3 of a document then says so. This table holds the missions where the file does not count it, or gives you no enemy at the start. The owner agreed to all of them. The players are named, because the bare condition "all enemies are defeated" would be true in the first second where you have no enemy.

| Mission | Does it win? | Why |
|---|---|---|
| [Discoveries](ascent-of-egypt/3-discoveries.md) | no | The Libyans are three units. Their early death would skip the search, which is the mission |
| [Farming](ascent-of-egypt/6-farming.md) | yes, Lower Egypt (2) | Nobody is left to take the Ruins |
| [Trade](ascent-of-egypt/7-trade.md) | no | Nobody is an enemy, and the others are there to trade with |
| [Naval Warfare](ascent-of-egypt/10-naval-warfare.md) | yes, Libyan Raiders (2) | Nobody can stop the Artifact any more |
| [A Wonder of the World](ascent-of-egypt/11-a-wonder-of-the-world.md) | no | The Wonder is the mission |
| [Siege in Canaan](ascent-of-egypt/12-siege-in-canaan.md) | yes, Canaanites (2) | It includes the goal |
| [The Conquest of Crete](glory-of-greece/3-the-conquest-of-crete.md) | yes, Pelasgians (2), Minoans (3), Minoan Scouts (4) | The Artifact is then only a walk away |
| [The Trojan War](glory-of-greece/4-the-trojan-war.md) | yes, Troy (2), Trojan Defenders (3) | It includes Hector and Paris. The file calls both neutral to you, so they must be named |
| [Xenophon's March](glory-of-greece/7-xenophons-march.md) | no | The march home is the mission |
| [The Caravan](voices-of-babylon/6-the-caravan.md) | no | You can never build. The owner, 2026-12-29 |
| [The Conquest of Nineveh](voices-of-babylon/8-the-conquest-of-nineveh.md) | yes, Nineveh (2), Nimrud (3), Assyrian Defenders (4) | Without Nineveh nobody builds the Wonder that you must destroy, so you could never win |
| [The Assassins](yamato/1-the-assassins.md) | no | You can never build. The chieftain is the goal |
| [The Canyon of Death](yamato/5-the-canyon-of-death.md) | no | You can never build. The owner, 2026-12-29 |
| [Coup](yamato/6-coup.md) | yes, Soga (2) | It includes the goal. All are allies at the start, so he must be named, and the Fujiwara (3) do not count |
| [Raid on Babylon](reign-of-the-hittites/2-raid-on-babylon.md) | yes, Babylon (2), Babylon (3), Yamhad (4), Gutians (5) | The chest is then only a walk away |
| [The Battle of Zama](the-rise-of-rome/5-the-battle-of-zama.md) | yes, Carthage (2), (3) | It includes the Docks, and nobody is left to stop Scipio |
| [The Invasion of Britain](ave-caesar/2-the-invasion-of-britain.md) | no | You can never build. The owner, 2026-12-29 |
| [The Battle of Actium](imperium-romanum/1-the-battle-of-actium.md) | yes, Marc Antony (2), Cleopatra (3), Egyptian Forces (4) | It includes all three goals |
| [The Year of the Four Emperors](imperium-romanum/2-the-year-of-the-four-emperors.md) | no | Your own Wonder in Rome is the mission |
| [The Battle of Tunis](the-first-punic-war/3-the-battle-of-tunis.md) | no | Your own Wonder is the mission |

### Losing something that you need

Some goals need one thing, such as a hero or a War Chest. The file names no defeat when it is lost, and the original may then go on without a way to win. We copy that, and say so under the doubts of a mission. The owner would accept a defeat there, as an item of comfort with low priority: one general rule for all missions, and only where it is certain that nothing can win any more.

**The last Transport** (#4343) is that case where nobody of yours can ever build a Dock: The Assassins, Island Hopping, Capture, The Canyon of Death and The Invasion of Britain. The mission is lost when your last Transport and every one of Gaia that could join you are gone, and what the goal needs cannot be reached on foot from where your people stand. A message says so, and the end comes 8 seconds later. A hint asks you to keep the Transports. Where the triggers cannot be sure, the message says only that you have no Transport left. Which thing must be reached in which mission stands in [stranded.json](../src/ror_missions/stranded.json). The game itself has not shown it ([try 95](../tries.md)). In the other missions with Transports somebody of yours can build a Dock.

### Players that never build

In [Colonization of Ionia](glory-of-greece/5-colonization-of-ionia.md) the Luwians and the Aegean Pirates have a Town Center and no villager. They train villagers, which is our choice after the owner played it.

Some computer players start with no villager and no Town Center. They stay in the game as long as a unit lives (see [above](#answered-by-the-owner)). Whether they fight on our orders in Return of Rome is [try 2](../tries.md). The owner expects that this works only when such a player gets no AI script at all.

## The missions

<!-- The missions, made by `ror-missions rules`. Do not edit them. -->

### Ascent of Egypt

| | Mission | Facts | Behaviour |
|---|---|---|---|
| 1 | [Hunting](ascent-of-egypt/1-hunting.md) | done | approved |
| 2 | [Foraging](ascent-of-egypt/2-foraging.md) | done | approved |
| 3 | [Discoveries](ascent-of-egypt/3-discoveries.md) | done | approved |
| 4 | [The Dawn of a New Age](ascent-of-egypt/4-the-dawn-of-a-new-age.md) | done | approved |
| 5 | [Skirmish](ascent-of-egypt/5-skirmish.md) | done | approved |
| 6 | [Farming](ascent-of-egypt/6-farming.md) | done | approved |
| 7 | [Trade](ascent-of-egypt/7-trade.md) | done | approved |
| 8 | [Religion](ascent-of-egypt/8-religion.md) | done | approved |
| 9 | [The River Outpost](ascent-of-egypt/9-the-river-outpost.md) | done | approved |
| 10 | [Naval Warfare](ascent-of-egypt/10-naval-warfare.md) | done | approved |
| 11 | [A Wonder of the World](ascent-of-egypt/11-a-wonder-of-the-world.md) | done | approved |
| 12 | [Siege in Canaan](ascent-of-egypt/12-siege-in-canaan.md) | done | approved |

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
| 1 | [Opening Moves](reign-of-the-hittites/1-opening-moves.md) | done | approved |
| 2 | [Raid on Babylon](reign-of-the-hittites/2-raid-on-babylon.md) | done | approved |
| 3 | [The Battle of Kadesh](reign-of-the-hittites/3-the-battle-of-kadesh.md) | done | approved |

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
