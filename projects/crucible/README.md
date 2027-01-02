# Crucible

A game mode for Age of Empires II: Definitive Edition: an app makes a battle, the game plays it, and the app reads who won.

**Status:** the Grand Melee can be played: two to eight players on three kinds of map, with their sides, the goals Conquer, Regicide and Raze, and 22 modifiers. Long matches between computer players have shown the enemies that a real save rolls (`melee/data/pool.json`). No battle that the program rolled was yet played to its end by a person.

- **Supports:** AoE2 DE ([LAY-8](../../standards/layout.md#lay-8)).
- **Belongs here:** the rules of Crucible, its maps and its screens. Rules of the game stand in the core, never in a screen: `src/crucible/screen/` says what the screens show.
- **May use:** `tools/`. Not another project.

The screens, in React, are in [screens/](screens/README.md). How they reach the core: [decision 0031](../../standards/decisions/0031-crucible-screens-and-their-door.md).

Why it is built this way: [decision 0024](../../standards/decisions/0024-crucible-window-packing-and-results.md). When a battle counts: [decision 0037](../../standards/decisions/0037-crucible-never-lost-by-leaving.md), with [0038](../../standards/decisions/0038-crucible-a-destroyed-duel-is-lost.md). What it pays: [decision 0048](../../standards/decisions/0048-crucible-each-fallen-enemy-pays.md).

## The rules of the Grand Melee

They are in `src/crucible/melee/`. The map of a battle follows from its seed (`field_map.py`).

| What | How |
|---|---|
| Roll | Free, as often as wanted. The roll before can be brought back. From two to eight players, with one of three ways to take sides. The player may say how many play |
| Modifiers | A Global is for everyone, a Boon for you, a Curse for one enemy. Each computer player has points for what it gets, more with each step of Potential and without a limit: an enemy for Curses, the ally for the same as help, at half as much again. Each step of Chaos lets one more Global and one more Boon come, and moves the points of each computer player further up or down |
| Worth | The difficulty's factor, times the points of the enemies and of hard Globals, made smaller by Boons, easy Globals and an ally. The strongest enemy counts in full, each further one more if they hold together and less if they also fight each other |
| Before the battle | What a fallen enemy can pay, and how often each comes as a bar. No figure, and no size of the pay |
| Fallen enemy | Pays one draw: Glory, shards of his civilization or an item, at 50, 40 and 10 in weight, and 2 more for an item with each step of Potential. The amount is his share of the worth of the battle. No time goes into it |
| Win | Every enemy fell, and two draws come on top, one of them surely shards or an item, at 85 and 15 in weight. They are as large as if the strongest enemy had been alone. After 3 wins in a row without an item, the next brings one. Crowns come from finished runs only |
| Loss | What the enemies paid who fell while you still stood, whoever brought them down. Nothing where none fell, so giving up at once pays nothing |
| Potential and Chaos | A win at the highest Potential that is open opens more: 1 on Moderate, 2 on Hard, 3 on Hardest, 4 on Extreme. Every 5 open one step of Chaos. The player chooses both at the table, up to what is open; another choice keeps the map and the players ([decision 0080](../../standards/decisions/0080-crucible-the-player-chooses-potential-and-chaos.md)) |
| Recalculate | Asked once for each new version, for now. All that was bought is given back, feats and achievements wait to be claimed again, and battles, items and Potential stay (`recalculate.py`) |
| Save | One file, put in place as a whole, and only one Crucible runs at a time. A result counts once, for the last load into the game and the battle as it was started. There can be any number of saves ([Saves](#saves)) |

The numbers are in `melee/data/prices.json` and are guesses. `melee/data/pool.json` holds what a player is offered: each enemy, goal and modifier with the match that has shown it. To see what the rules do with made-up data:

```
uv run python -m crucible.melee projects/crucible/tests/data/melee_pool.json
```

`--potential 5` shows a higher step of the ladder.

To settle from played matches: many weak enemies on Easiest pay a lot. One against seven there pays about as much as one against two on Hard.

### Goals and modifiers

| Goal | In the game | Pay |
|---|---|---|
| Conquer | The game's own conquest | As weighed |
| Regicide | Each enemy has a King. When it dies, he is out, and a moment later everything of his is taken away, again and again | 80% |
| Raze | An enemy whose first Town Center fell, and who has no other, loses everything | 80% |

Relics and Wonders do not win, and no computer player can build a Wonder. A goal other than Conquer is offered only with a match that showed it, as is a modifier, and is rolled only when every computer player was seen with it. The modifiers in `melee/data/pool.json` are those that the script can give; a test refuses any other.

### The King of a free for all

What wins a battle is rolled by weight: Conquest 45, Regicide 20 and Raze 15 (`goal_weights` in `melee/data/prices.json`), which are the weights of the old Crucible with Standard counted as Conquest. Lightning is a Global in three steps, shown as bronze, silver and gold ([decision 0082](../../standards/decisions/0082-crucible-lightning-is-offered-before-a-match-showed-it.md)).

Who killed each King is told by the report: the player who killed and razed the most of his in the last minute of fighting, or in the whole match when nobody did of late, and nobody at a tie ([decision 0081](../../standards/decisions/0081-crucible-the-killer-of-a-king-killed-the-most-of-his.md)). A player who is out takes no King. In a free for all with that goal the killer is rewarded: the numbers are `king_bonus` in `melee/data/pool.json`, and are guesses. No battle gets the bonus, and no text promises it, without a match that showed it paid: `king_bonus` names that match as its `proof`, and the match of 2026-12-31 did (`proofs/king-4411.json`, which proves the killer as a number too). A later match the same day showed that a player who is out takes no King (`proofs/king-4411-third.json`). What a killer takes is not counted by the game as gathered, so no feat of gathering counts it. The match is made and read with:

```
uv run python -m crucible.king_match write
uv run python -m crucible.king_match read
```

`king_match crowd` writes a match to watch instead: eight players with 200 Champions each, to see whether the game stutters.

It is a free for all of eight. The enemy Kings cannot hide: their Town Centers are taken away and they cannot walk. Five fall, each in another way, and the report says whom it names, what stock he took, what the trickle gave him and what his limit of population is, and for each King how many the killer and the next player had on him:

| King | How he falls | Who has to be named |
|---|---|---|
| Franks | you order the Champions that wait near him | you |
| Goths | Arbalesters of the Persians arrive after half a minute | the Persians |
| Mongols | a Keep of the Chinese stands by him after a minute | the Chinese |
| Celts | 12 Champions of yours and 4 of the Turks, your ally, arrive at once after a minute and a half | you |
| Persians | 10 Champions of the Turks, who are put out in that moment, and 3 of yours arrive after two minutes | you |

The chat also says which players' fighters aimed at each King last (`king_aim.py`), as a check on the report. After a change of how the killer is read or what he gets, the match is played again before the proof stays.

### Proofs in the packed file

The packed program has no result files. `crucible-pack` checks every proof against them, of the pool and of the pieces, and writes each result file and match that they name into one list that the program carries. Where the repository opens the result file, the program looks the proof up there; effects, targets and the version of the game are checked as always. Packing fails, and names each, when a proof does not hold.

## Feats and achievements

The feats are in `src/crucible/feats/`, the page in `screens/src/feats/` (`screen/feats.py` says what it shows). Why they are built this way: [decision 0053](../../standards/decisions/0053-crucible-each-step-of-a-feat-pays-once.md), and why the pay waits for a click: [0077](../../standards/decisions/0077-crucible-a-feat-pays-when-it-is-claimed.md).

| What | How |
|---|---|
| Feat | Steps of one number of all kept battles, and one feat for each civilisation: its wins. A step pays Glory, or for a civilisation its Shards |
| Paid | With a click on its card, once (`pay.claim`). Until then the card is lit, and the menu counts it. The save keeps the steps that were paid, so one put into the list later can be claimed too. `pay.earned` names what one result reached, for the dialog at its end, and `pay.standing` how each feat stands |
| The list | `data/feats.json`. The numbers are guesses. No step pays under 5 Glory, and a first is a step only where it is an event. A feat added later counts what was done before, and can be claimed at once |
| Page | In the menu once a battle has a result: the feats, a tab by civilisation, and the achievements in four tiers. A feat of runs comes with the first run, one of items with the first item. Pictures are in `borrowed/game-art/feats/`, `modes/`, `signs/`, `store/` and `boons/` |
| Achievement | A goal on the kept battles, run battles included, met once and then accepted with a click, as a feat is: `src/crucible/achievements/`, the list in its `data/achievements.json`. Only battles of its row's difficulty or a harder one count: any, Moderate, Hard, Extreme (`conditions.LEAST`, [decision 0078](../../standards/decisions/0078-crucible-every-upgrade-is-sold-and-achievements-are-accepted.md)). One that asks for a number or a run that cannot be had yet is not shown |
| Its buff | From the click on. In a battle only once a match has shown it (`seen`, or that of the store upgrade it goes into). The store shows the value with it. A boon more, a Crown more and a piece swap more act in the menus alone |
| Monk with a Relic | `relic_monk.py`: the script creates him beside your first finished Monastery (F-0064). A trigger that puts a Relic inside closed the game (F-0060) |
| Short matches | `python -m crucible.number_match` shows numbers that achievements count, `python -m crucible.buff_match` measures the buffs that wait, both without a move of the player. What they showed: `proofs/numbers-20261231.json`, `proofs/buffs-20261231.json` |

The feats count no battle of a Crucible run; the achievements do, from `run_battles` in the save. Of the numbers that the game is asked for, some were seen in a match (`proofs/relic-20261231.json`, `proofs/numbers-20261231.json`).

## Saves

Each save is a game of its own, in a file of its own under `saves/` in the player's data folder. The rules are in `src/crucible/saves/` and `src/crucible/screen/desk.py`.

| What | How |
|---|---|
| New game | Every civilization of the data can be the one that is played, unchanged, and its card shows its region and kind (`civs/data/origins.json`) and its own pieces in Normal. The save starts with it |
| Name | Starts as the civilization, with a number when another save has it, and is changed where it stands |
| Continue | Opens the save that was opened last |
| Battle out | A result is read by the save that started the battle, by the mark of the load. The game has one place for a battle: while one of another save runs, or ended without a winner, no other is started. One that the game never reported gives its place up to the new one |
| Export | A file that ends in `.crucible`, and the same text on the clipboard: `CRUCIBLE2:` and the save as compressed base64 |
| Import | A text, or a chosen or dropped file. It always adds a save. A battle that was out is not taken along. The text is checked as a whole, also for its size once unpacked. An export of the old Crucible is refused |
| Delete | Asks once, and moves the file to `recycle/`. What is there for more than 30 days goes at the next start |
| A file that cannot be read | Stays as it is. Its row says why, and it can only be deleted |

The one `save.json` of before becomes the first of these files at the next start.

A save of every version before is read, and what it holds that the program does not know is kept. An item that 1214 paid as "An item", before there was a list, is owed (`melee/owed.py`): it stays as it is, History calls it an item to come, and once 20 items are offered (`owed_from` in `melee/data/items.json`, with the reason) it is drawn once from its own seed, difficulty and Potential, as a sure item and never as Shards. This happens as the save is opened, and the player is told once which items came. While a run is open a save is written as version 5, which an older build leaves alone and calls newer ([decision 0065](../../standards/decisions/0065-crucible-a-save-with-an-open-run-is-version-5.md)).

## Logs

Each start writes what happened into a file of its own: every roll, what the save paid and bought, each call of the window, and beside it the files of each battle. Where they are and how to read one: [logbook](../../tools/logbook/README.md).

## The menus

An entry is there once there is something to do in it, and then stays (`melee/entries.py`): the table and the saves from the start; Your Civs with a second civilisation; the Store once a page of it has something, Civilisations with the first Shards and the Glory Store with the first Glory while it sells anything. All of it follows from what the save has recorded, so an older save shows what it earned. An entry carries a small mark until it is opened. Feats and History come with the first finished battle, the Crucible with the first run that opens, and Items with the first item. The Crown Shop comes with the first Crown.

## The Store

Its pages are Civilisations, the Glory Store and the [Crown Shop](#the-crown-shop). A save has its main civilisation and those
that were unlocked since (`mixing/have.py`). One costs `unlock_cost` Shards: its own are paid first, then those of its
region, to which a share of the Shards of each win goes (`region_chance`). Both numbers stand with every other price
and yield in `melee/data/prices.json`, to be tuned while playing.

**Glory Store.** The owner's 40 upgrades, their values and prices are in `melee/data/glory_store.json`; rules in `melee/glory.py`. `values` says what each level gives in all, on top of `base`; an endless upgrade adds `then` for each level past them, and one with a mastery ends and can be mastered once. Prices are first guesses.

**For sale is all that a battle can give**, seen in the game or not ([decision 0078](../../standards/decisions/0078-crucible-every-upgrade-is-sold-and-achievements-are-accepted.md)). `seen` on an upgrade, and on its mastery, names the finding that proves it. Set `seen` to the finding's number once a match below has shown it; the packing refuses a number that names no finding.

Each kind of effect has its end over everything that gives it, modifiers and pieces too (`give/data/caps.json`): population 100 to 500 (the 100 is the player's alone: computer players start with 200, as in the original), a discount to 80% for a player and 90% for a computer (Outposts may be free), the time of a building to a quarter, and faster traders to half again (a placeholder), who works faster counted in. Ages, training and research may reach instant. The script of a battle is cut to these (`give/caps.py`); what the game itself gives a civilisation is not counted.

**What the script of a battle cannot say by itself** has a module of its own: Tithes and Plunder with their masteries (`income.py`, rules that the scenario runs), Known Lands (`explored.py`, map revealers for three seconds) and Shared Lore (`lore.py`, team bonuses drawn from the seed). An upgrade with `allies` goes to the allies and not to you. The buildings of First Foundations and Village Smithy, and the boar of Wild Game, are put on the map, not given by the script.

### Proving the Glory Store

Four matches, written from the repository; `FOLDER` is the game's scenario folder. Each command names the levels, and the right side is what has to be seen. Play the first one, without any upgrade, to have what the others are compared with: count its sheep and boar, and see that the population limit stops at 100.

```
uv run crucible-look FOLDER --seed 5 --enemy Franks --name crucible-glory-plain
```

```
uv run crucible-look FOLDER --seed 5 --enemy Franks --name crucible-glory-start --upgrade granary:8 --mastered granary --upgrade lumber:8 --mastered lumber --upgrade war_chest:6 --mastered war_chest --upgrade quarry:8 --mastered quarry --upgrade flock:5 --mastered flock --upgrade settlers:4 --mastered settlers --upgrade growing_realm:1 --upgrade foundations:6 --mastered foundations --upgrade guard:4 --mastered guard
```

| Upgrade | In the match |
|---|---|
| Granary, Lumber Pile, War Chest, Cut Stone | 500 food, 500 wood, 250 gold, 650 stone at the start |
| Settlers, Growing Realm | 8 Villagers; population limit 150 |
| Flock, House Guard | 8 sheep more than in the plain match, on the same seed; 5 Militia |
| First Foundations | two Houses and a Barracks stand, a Lumber Camp at the wood, a Mill at the bushes and a Mining Camp at the gold, all yours |
| Masteries | Villagers have 35 health, carry 15 and walk a tenth faster; a second Scout; Outposts cost nothing; a Knight; a Blacksmith stands; one boar more than in the plain match |

The game shows the room for people, not the limit: build Houses until the second number stops growing.

```
uv run crucible-look FOLDER --seed 5 --enemy Franks --name crucible-glory-training --upgrade granary:8 --upgrade lumber:8 --upgrade war_chest:6 --upgrade quarry:8 --upgrade cradles:16 --upgrade barracks_drill:16 --upgrade archery_drill:16 --upgrade stable_hands:16 --upgrade siege_crews:16 --upgrade castle_levy:16 --upgrade novices:16 --upgrade shipwrights:16 --upgrade golden_age:16 --upgrade hot_forge:16 --upgrade scholars:16 --upgrade scriptorium:16 --upgrade guilds:16
```

At these levels everything here is twice as fast, so takes half the normal time. Seconds are those of the game's clock, normal and then as expected:

| What | Normal | Here |
|---|---|---|
| Villager, Militia, Longbowman (from the Castle: Castle Levy) | 25, 21, 18 | 12.5, 10.5, 9 |
| Archer, Scout Cavalry, Battering Ram, Monk | 35, 30, 36, 51 | 17.5, 15, 18, 25.5 |
| Feudal Age, Loom, Wheelbarrow | 130, 25, 75 | 65, 12.5, 37.5 |
| Fletching (Blacksmith), Ballistics (University), Redemption (Monastery) | 30, 60, 50 | 15, 30, 25 |

Docks need water, which this map has not.

```
uv run crucible-look FOLDER --seed 5 --enemy Franks --name crucible-glory-work --upgrade masons:6 --mastered masons --upgrade camp_builders:6 --mastered camp_builders --upgrade town_builders:6 --mastered town_builders --upgrade harvesters:91 --upgrade woodcutters:91 --upgrade miners:91 --upgrade repair_crews:16 --upgrade trade_winds:3
```

With one Villager, a House (25 seconds), a Barracks (50) and a Castle (200) go up in a quarter of the time and have a tenth more health; Villagers gather food, wood, gold and stone and repair twice as fast; a Trade Cart is 15% faster.

## The Crown Shop

The owner's 27 upgrades, their levels and prices are in `melee/data/crown_shop.json`; rules in `melee/crown.py`, the page in `screens/src/store/crowns.tsx`. Crowns come from finished runs only. An upgrade that works outside the battle is sold as soon as there is something for it to work on. Every other one is sold too, seen or not, but Old Soldiers, which cannot be given (`why_not`): only the script of a computer player could make an ally stronger. Unique Techs has five levels, and the last two cost as much as the third.

To look at one in the game, `crucible-look` takes `--crown ID:LEVEL`, `--civ`, `--swap OWN=PIECE`, `--add PIECE`, `--twice OWN` and `--lost TECH`.

## The Crucible

The rules are in `src/crucible/run/`, and the page of a run in `screen/run.py` and `screens/src/run/`; The Crucible is in the menu from the time that the first run opened. While no theme is whole, neither the menu entry nor the count of wins toward a run is shown; wins are counted all the same. A run uses the rolls, the worth, the pay, the modifiers, the pieces and the save of the rest. Why it is built this way: [decision 0039](../../standards/decisions/0039-crucible-run.md).

| What | How |
|---|---|
| Due | Every 3 wins in the Grand Melee. It stays due until the run has ended, whatever happens to the program |
| Theme | One for the whole run, shown before anything is locked in: The Horde, Iron Riders, Rain of Arrows, Walls of Stone or Lean Years. It names the enemy civilizations, what holds in all five, what each battle adds, the boss and the answers. All of it is in [`run/data/themes.json`](src/crucible/run/data/themes.json); see [decision 0051](../../standards/decisions/0051-crucible-a-run-has-one-theme.md) |
| Open | Five battles are built from one seed and the theme, and stay as they are, so all of them can be seen. The difficulty can be set until the first battle is started. From then on your civilisation and your items are fixed; Prepare on the page leads to them before that |
| Battles | Each weighs at least a tenth more than the one before. From a duel to four players, all enemies on one side. Nothing of an earlier battle is gone or weaker in a later one. A map comes at most three times, and not twice in a row where another is possible |
| Boss | Of the theme, in the last battle, with a goal and curses of his own |
| Pick | After each won battle but the last, 1 of 3 boons, for this run only. A boon is common or wild; a wild one takes something for what it gives, is in about every second pick, never two: [decision 0058](../../standards/decisions/0058-crucible-wild-boons.md). All you get from boons, pieces and rules lowers a price by 80% at most |
| Loss | One lost battle ends a run that has no life left. It pays as a lost battle does, and what was won stays. Without a result nothing changes |
| Lapsed | A modifier that lost its proof is left out of a stored run, and a lapsed civilization gets a stand-in. The shown pay stays |
| One at a time | While the game reports a battle of the run, or it ended without a winner, none of the Grand Melee can be started, and the other way round. A battle that the game never reported gives its place up to the new one, and can be given up at no cost |
| Pay | Half of what the Grand Melee pays for the battle as it was shown, so picks never lower it. A cleared run adds an item of the lowest difficulty that was played (drawn from the items that are offered, else Shards), and Crowns by that difficulty: 1, 1, 2, 3, 4, 5 |

The Crown upgrades of a run are in `run/crown.py` and what each level allows in `run/data/run.json`: lives, swapped maps, another theme, struck curses, more boons to pick from, a boon before the first battle, banned boons, several items at the end, and All In, which doubles the pay of one battle that is played one difficulty higher. A run keeps the levels that it was opened with, and its page has one button for those that are used by hand.

The numbers are in `run/data/run.json` and are guesses. A theme is offered when its curses, its boss and enough of its civilizations were seen; `run.rules.missing` says what each still lacks.

**Not built:** rules that the game cannot be given today (no gold or stone, only Monks, faster building), what only the Crucible pays, and lasting upgrades for the picks.

## Your Civs

The screen "Your Civs" of the owner's older Crucible, built again in today's. Its rules are in `src/crucible/mixing/`, what the screen is told in `src/crucible/screen/civs.py`. Why a base piece is taken away as it is: [decision 0033](../../standards/decisions/0033-crucible-taking-a-piece-away-and-what-stays-open.md).

| What | How |
|---|---|
| Version | Each civilization has one version of the player's. The save's main one, chosen at New game, is the one that goes into battle. Your Civs changes the version of any that the player has |
| Places | The Castle's unique unit, both unique technologies, each civilization bonus and the team bonus. A piece of the same kind of another civilization can stand there. With the upgrades one unit and one team bonus stand beside the own ones, one bonus counts twice, and a Lost Art is added ([decision 0066](../../standards/decisions/0066-crucible-the-crown-shop.md)) |
| What the player has | `mixing/have.py` alone says it, from the levels of the save. Without any, only the unique unit can be swapped. The player has the save's main civilization and those unlocked in the Store. `--sample` gives all civilizations |
| Complexity | A change has to fit the room of the civilization ([Complexity](#complexity)) |
| Swapping | Free, and the own piece can always go back |
| Improving | One version at a time, for shards, after an enemy with that version was beaten. It stands in the civilization at once if its room takes it. No enemy has a higher version yet |
| Versions | The player chooses for each place which of the versions that he has stands there. What comes into a place comes in Normal |
| Refused | What stops a piece is said on the button, never hidden |
| Battle | `gifts.gifts` gives what `give.scenario.add` takes: first the taking away, then the new pieces |

Only what a match has shown can be locked in, and two things stand in the way today:

- No unique unit has a proof yet ([Castle matches](#castle-matches)), so nothing can be swapped outside `--sample`.
- No piece has a proof that it can be taken away ([The test bench](#the-test-bench)).

With `--sample`, everything that the script can give counts as seen. The prices in shards and the kind of each piece are in `mixing/data/pieces.json`, taken from the older Crucible.

**Not handled:**

- Who lacks a thing that most civilizations have, such as Knights, is not in our data. A bonus for it is not refused.
- Portuguese and Romans have no team bonus in our data.
- Unique technologies that are missing in our data: both of the Khitans; the Castle one of the Mongols and Saracens; the Imperial one of the Jurchens, Saxons and Varangians. Some levels of Unique Techs open nothing for them.
- Khmer and Lithuanians have two bonuses in our data, so the third level of Civ Bonuses opens nothing for them.
- Discounts of several pieces multiply. With all that the script can give, a unit can cost a sixth of its price.

## Complexity

Every piece of another civilization takes some of the room that a civilization has for its changes. The rules are in `src/crucible/complexity/`; why they are so: [decision 0059](../../standards/decisions/0059-crucible-a-native-piece-is-free.md).

A piece in its own civilization is free in every version.

| What | How |
|---|---|
| Cost | `data/costs.json`, one for each piece: bonus and technology 10 to 40, team bonus 10 to 30, unique unit 20 to 40. The rule is in `work_out.py`, what was set by hand, with a reason, in `data/corrections.json` |
| Higher versions | Only of a borrowed piece. `data/extras.json`: by how much the numbers of the piece and their reach grow beyond Normal, times its cost (`growth.py`), at least 10 for Improved and 20 for Perfect. Where that is no measure, `data/extra_corrections.json` sets it with a reason |
| Finer Pieces | "-25% extra complexity: Improved and Perfect pieces", then "-50% extra complexity: Improved and Perfect pieces". Rounded up, never below 5 |
| Room | `data/rooms.json`, 40 to 70 by how thin the tree is. Grand Design adds 20 a level |
| Upgrades | `levels.py` names them, `allowed.py` alone says what each level opens |
| Over | A change that goes further over the room is refused with the numbers. A kept civilization that is over, or has more swaps than the upgrades open, stays playable and says so |

After a change of a rule, a piece, its effects or a correction: `uv run python -m crucible.complexity costs`. With a new version of the game: `uv run python -m crucible.complexity rooms TREE`, where `TREE` is the file that [`techtree make`](../../tools/techtree/README.md) writes.

## Maps

Crucible writes its own maps, in `src/crucible/maps/`. There are three kinds for 2 to 8 players: Arabia, Golden Pit and Black Forest. A roll takes one of them with dials of its own. In Black Forest allies share one large opening (`maps/sides.py`), and tunnels lead only from side to side: between two teams the dial counts all of them.

The table's map card shows an icon for each thing that rolled, with a medal for its level and the words on hover. Which picture, medal and words each dial has is in [`map_signs.json`](src/crucible/screen/data/map_signs.json); a value that it does not name shows under the words of its dial.

An archetype is data ([`archetypes.py`](src/crucible/maps/archetypes.py)):

```python
GOLDEN_PIT = Archetype(
    "Golden Pit",
    (MIDDLE, START, MINES, FOOD, PREY, PONDS),
    woodlines=3,
    forests=3,
    rim=5,
    pit=0.15,
)
```

A map is asked for with `make(Spec(seed, "golden-pit", teams=(1, 1, 2, 2), dials={"middle": "wood"}))`. The same request gives the same map. The dials and the words on the card are in [`dials.py`](src/crucible/maps/dials.py); what stands around a start, with the sources of the numbers, is in [`start.py`](src/crucible/maps/start.py).

Every map passes [`check.py`](src/crucible/maps/check.py) before it is offered. A try that fails is followed by another one from the same seed, up to 20; after that the seed gives no map, and another seed has to be rolled.

To look at many maps at once, seen from above: `uv run python -m crucible.maps maps.png`. `--kind`, `--players`, `--count`, `--seed` and `--dial name=value` choose what is drawn.

### Maps with levels

`LAND` in [`archetypes.py`](src/crucible/maps/archetypes.py) holds four more kinds, `arabia-2`, `divide`, `pit` and `black-forest-2`. **A roll takes none of them yet**: each waits for a match that showed it. Why the old three stay beside them: [decision 0057](../../standards/decisions/0057-crucible-maps-with-levels.md).

| Dial | Values |
|---|---|
| `wood`, `food`, `gold`, `stone` | `low`, `normal`, `high`. Black Forest has no wood level |
| `relics` | `low`, `normal`, `high` |
| `band` (Divide) | `forest`, `gold`, `stone`, `cliffs` (Hills), `everything` (Passes), with `passages` `1`, `2` or `3` |
| `centre` (Pit) | `gold`, `stone`, `wood`, `animals`, `mountain`, `everything` (Treasure pit) |

Normal is what the Arabia of the game holds. All amounts stand in [`land/amounts.py`](src/crucible/maps/land/amounts.py). The resource that a feature holds is very low at the starts, and most of it lies in the feature.

A band runs from the middle to the edge between each two neighbours of different teams. So it can be had for every number of players: two teams get one line, and without teams each player gets a slice. A passage lies where the dial says on the one line, and on each arm of a star. A band of gold or stone is a cliff with patches of mines in its gaps, so that it closes too. A mine patch that joins a cliff was not yet seen in the game.

Three features are after maps of the first game, their shapes built by our own rules. **Hills** is a row of hills ringed by cliffs, with the passages between them. **Passes** is a strip between two lines of cliffs with gaps, forest along their outer side. **Treasure pit** is a round middle ringed by cliffs, with arms of cliff between the lands of different teams and one or two openings for each land, so every way to an enemy leads through the middle. Passes and the Treasure pit hold most of all four resources: the starts have each very low, and the total is that of the rolled levels. What a map cannot hold for some players is in `maps/fitted.py`.

Loose cliffs stand each by itself, a few on a map, away from a band and from the rim of a pit. Where forests would shut a pile or a herd in by chance, a few trees go (`land/pockets.py`).

Six biomes change the look only (`maps/biomes.py`): grounds, trees, and animals with the same food. Nothing moves. Only the meadow was seen in the game.

A map with levels can be walled with palisade, fortified palisade or stone. Two more dials give every player the same head start (`land/holdings.py`), each level on the one below: Outposts, Towers, Castle; and drop-off sites at their resources, military buildings, a second Town Center. A building has a free tile all around, so it shuts nothing in. None of this was seen in the game.

The way out of a walled start is at least three tiles wide, and the check asks for it. `tests/test_mixed.py` holds a fixed set of mixed maps to being drawn in few tries. `uv run python -m crucible.maps.soak --count 200` draws that many of each kind with all dials mixed and prints what was refused or slow.

```
uv run python -m crucible.maps maps.png --kind divide --players 4 --dial band=gold --dial passages=1
uv run crucible-look FOLDER --map pit --dial centre=animals --enemy Franks --difficulty hard
```

**Not yet seen in the game:** which gate object lies along which axis, how walls placed by a scenario are drawn, the heights, the ponds and the small things lying about. Of the maps with levels also the cliffs (which frame joins which pieces), the wolves, the Relics and the rocks.

## Sites

A monument and ruins change hands (`sites/`, decision 0061). A player takes one with a soldier at it while no enemy has one there, and keeps it when he walks away. A player who is defeated or gone loses it. A monument gives 60 of a resource a minute and 50 population room. A ruin gives one small bonus (`sites/data.py`). The ruin for +1 range and the one for +5% hit points each roll the group of units that they are for, which the words over the ruin name. No group of ships is among them yet, as no map has water. The dial `sites` of a map with levels puts a monument near the middle and a ruin between each two neighbours, one or two between two sides; `maps/fitted.py` holds which maps have no place for a monument. `--lure` sends computer players to the sites, which no match has shown. The bonus is written over the site, a line in the middle of the screen says who holds it, and the chat says nothing. No roll offers them yet. To look at them:

```bash
uv run crucible-look FOLDER --map arabia-2 --monument gold --ruin villagers --enemy Franks --difficulty hard
```

## The test bench

Only a piece that a match has shown is offered (rule 6 of the plan). The bench writes small matches, reads what the game reported, and writes the proofs. Why it is built this way: [decision 0030](../../standards/decisions/0030-crucible-test-bench-and-proofs.md). Five records of matches in the game, with version 101.103.57257, hold 76 proofs.

```
uv run python -m crucible.bench make --out FOLDER [britons/shepherds:normal ...]
uv run python -m crucible.bench read FOLDER/canticle-bench-1.plan.json PROFILE/canticle-bench-1.xsdat --game 101.103.57257
```

`make` without pieces takes every version. It names what it cannot try, also in `not-measurable.txt`. `--expect-wrong KEY:VERSION` expects a wrong value on purpose, to see that the bench can say no.

To play a match: copy the scenario into `resources/_common/scenario` of the player's folder, start it in Single Player, wait until the chat says that the bench is done (about half a minute of game time, a watching match about a minute and a half), and leave. The result is `profile/<name of the scenario>.xsdat`. `--game` is the version of the program that played it, and has to be the one in `src/crucible/civs/data/game.json`. A proof offers nothing once that version, the effects, their targets or the script that gives them change. The version is raised by hand and is never read from a player's machine while he plays. A player whose game is newer is not looked at yet. `--probe UNIT:ATTRIBUTE:CLASS` reads a number in match 1 without any piece.

| Verdict | Meaning |
|---|---|
| proven | Every number was read, before and after and in each age, and is what the effect says |
| wrong | A number was read and is another one. No proof, and an older one is taken away |
| not measurable | Nothing gives the effect yet, a reading is missing, nothing would change, or the data and the game disagree on whether a unit has an attack or armour class |

Hit points, train times and prices are whole numbers in the game, rounded half up after each multiplication, also when the game later makes the number grow with an age (`bench/expected.py`). In a watching match all players are friends, and units are counted before hurt ones are made. Healing of ships is not measurable: the map has no water.

Each reading is compared with a second player of the same civilization who gets nothing. A match can hold several civilizations, each with such a control of its own.

The game reads -1 for attack or armour of a class that a unit does not have, and some units have a real -1 or less. `civs/data/lacks.json` holds which unit lacks which class, from the data of the game. It names that version, and the bench refuses to work when `game.json` names another. Such a unit is expected to stay as it was.

```
uv run python -m crucible.bench make --todo --trap --first britons/shepherds:normal --out FOLDER
```

`--todo` takes every version and every taking away without a holding proof. `--first` puts a version into the first matches, and what can be offered comes before what waits for the owner. `--trap` adds two traps to each match: a version that is given and expected wrongly, and one that is planned and read but not given. Unless both come out wrong, `read` writes nothing of that match.

`KEY:removed` takes a piece from the civilization that has it by itself, in a match of that civilization, and `--removals` does so for all. To learn first whether the three ways work:

```
uv run python -m crucible.bench make --out FOLDER britons/shepherds:removed britons/longbowman:removed britons/yeomen:removed
```

`read` writes what it saw to `proofs/` and each proof to `src/crucible/civs/data/proofs/`. Commit both. A test refuses a proof that its record does not bear out.

### Castle matches

A unit with an Elite form is tried by another kind of match, in which the script also gives the orders: it trains the unit at the Castle and researches the Elite form, as a player would ([decision 0046](../../standards/decisions/0046-crucible-a-castle-unit-judged-by-the-players-own-elite.md)). One match tries two units. A borrowed unit and its Elite form stand on button 9 of the Castle, which nothing else of the game uses: one on a button where another stands, dark ones too, is not shown and cannot be trained. Only a unit that a Castle trains can be brought. For every civilization but their own, the game's data takes the Huskarl and the Tarkan out of the Castle, so the script writes the Castle back into their first place ([decision 0074](../../standards/decisions/0074-crucible-the-castle-is-written-back-for-the-huskarl-and-the-tarkan.md)). A borrower gets the Castle kind alone, not the one of the Barracks or the Stable. The unit is compared with what the same player's own Elite unit has at the same moment, so the bonuses of a civilization do not count against it.

```
uv run python -m crucible.bench castle --out FOLDER [franks/throwing_axeman japanese/samurai ...]   # named after the units
uv run python -m crucible.bench read FOLDER/canticle-bench-castle-1.plan.json PROFILE/canticle-bench-castle-1.xsdat --game 101.103.57257
```

Without units it writes two matches: Longbowman and Throwing Axeman, then Ratha and Konnik. `castle --todo` takes every unit without a holding proof.

A unit without an Elite form (such as the Condottiero or the Warrior Priest) is offered only after such a match too: that it is available says nothing about whether it can be trained. It stands on button 10 of its building (9 of the Castle). It comes no sooner than its own civilization has it (`age` in `civs/data/trained.json`), and the match judges that too. A player never gets two units on one button: the screen and the cards of a run say why, and a save that holds both puts only the later one into a battle. `castle --todo` writes these as `canticle-bench-castle-plain-N`, six in a match: a borrower for each and one player with nothing, and no control. The two ships have no match, as a match has no water, so they are not offered. A match takes about four and a half minutes of game time, until the chat says that the bench is done.

| Player | Has | What the match shows |
|---|---|---|
| Control, one for each unit | the unit's own civilization, nothing given | the orders work, and what the Elite form changes |
| Taken, one for each unit | the same civilization without the unit | it cannot be trained, and its Elite research is off |
| Borrowed, one for each unit | another civilization, the unit with its research | it trains it, researches the Elite form, and the unit is what its own Elite one is |
| Nothing | another civilization with nothing | it cannot train them. If it can, the whole match proves nothing |

The matches are made for the way of the Elite form that battles use (`WAY` in [`give/elite.py`](src/crucible/give/elite.py)); after a change of it they are written and played anew. A proof of the unit is `KEY:normal`, one of the taking away `KEY:removed`.

`uv run python -m crucible.bench arrival --out FOLDER [franks/throwing_axeman]` writes a battle of the Grand Melee in which Britons have this unit in the place of the Longbowman, with a Castle beside the start. It is read by the same `read`, which says whether the unit arrived and writes no proof.

What a proof does not show: any price, neither of training a unit nor of its Elite research, that villagers gather faster when a work rate is higher, that allies get a team effect, or what a unit does in a fight.

### Planned: the game's own commands

**None of this has been played.** Nothing below is offered before it has a proof.

What the bench expects of the game's own commands is the data's list, also what we leave out of it ([`civs/covered.py`](src/crucible/civs/covered.py)). The gold that the data takes back at an Age advance is not judged, as the bench forces the Ages.

One reading match tries what the bench can read (each as `KEY:normal` unless said):

```
uv run python -m crucible.bench make --trap --out FOLDER jurchens/no_decay jurchens/thunderclap_bombs khitans/lamellar_armor muisca/faith_regen portuguese/circumnavigation romans/comitatenses spanish/inquisition spanish/tech_gold tatars/high_ground teutons/crenellations portuguese/fast_research romans/scorpion_min_range varangians/gothikon bulgarians/free_militia berbers/kasbah mapuche/butalmapu burmese/free_lumber:improved romans/comitatenses:improved
```

One match is for a person:

```
uv run python -m crucible.bench look --out FOLDER
```

You play Britons with every borrowed effect that no script can read, and with the Berbers' Kasbah and the Mapuche's Butalmapu, which the ally gets too. The chat says numbers of you, the ally and the enemy at 5 and at 30 seconds and in the Castle Age, which also shows whether the game shares a team bonus among the allies of a scenario. It writes no proof. A match of the bench has no ally, so a version with a part for the allies is offered only with its proof and a record of a yes for the ally. After a yes here, write it with the command below and commit `src/crucible/civs/data/allies.json`. A reading of the bench does not touch it; it lapses when what the ally is given or the version of the game changes, so write it before the code changes.

```
uv run python -m crucible.bench ally berbers/kasbah --match canticle-bench-look --saw "ally Castle work rate 1.25 in the Castle Age"
``` `sicilians/first_crusade` is not in it: its limit of five shows only beside the free Serjeants, which nothing gives yet.

## Team parts

A team bonus stays with its civilization, and the game hands it to the allies itself. What the script gives for the whole team, the team part of a unique technology, is given to every ally in the battle too ([`give/team.py`](src/crucible/give/team.py)), once the one who has it reaches its age. As the game does it with these three technologies, two allies who both have one both count; team bonuses of one civilization do not add up ([the wiki](https://ageofempires.fandom.com/wiki/Team_bonus)). Teams are locked, so nobody changes sides. Neither was seen in the game.

## Test matches of the Grand Melee

A battle can only be rolled from enemies, goals and modifiers that a match has shown. These matches show many at once. The rules that judge them are in [decision 0047](../../standards/decisions/0047-crucible-melee-seen-in-shared-matches.md).

```
uv run python -m crucible.melee.seen make --out FOLDER                  # fourteen civilizations, two matches
uv run python -m crucible.melee.seen make --rest --out FOLDER           # all others, six matches
uv run python -m crucible.melee.seen make Franks Goths --out FOLDER     # these, filled up to seven
uv run python -m crucible.melee.seen read FOLDER/canticle-melee-1.plan.json PROFILE/canticle-melee-1.xsdat --game 101.103.57257
```

Copy a scenario into `resources/_common/scenario` of the player's folder, start it in Single Player on Hard, and watch nothing: the chat says "Seen: the modifiers are read" after some seconds, the minute every five minutes, and "Seen: done" after 26 minutes of the game. Then leave, and keep `profile/canticle-melee-1.xsdat`. `make --boons` writes the matches that show the common boons, all but the three of the battle matches, and `make --wild` the one of the wild boons: nobody plays, and each is done after some seconds. `read` needs the plan that was written with the scenario. When a trap passed or the match was left early, it keeps the numbers as `proofs/melee-NUMBER-not-judged.json` and writes no proof. It writes the record to `proofs/` and the proofs into `melee/data/pool.json`. Commit both.

## Start it

```
uv run crucible                                                     # your save, and only what a match has shown
uv run crucible --sample projects/crucible/tests/data/melee_pool.json   # made-up data, to try the screens
uv run crucible --trial                                             # one small battle to the game, without pay
```

With `--sample` nothing goes to the game: after Play you say what the game would have said. Its saves are under `sample-saves/`, so nothing made up reaches the real ones.

## Play a battle

1. `uv run crucible`, or `--trial` for one small duel without pay.
2. Press Play. The scenario `canticle-crucible` is now in the folder of the player who played last. Another folder: `--profile FOLDER`.
3. In the game: Single Player, Scenario, choose `canticle-crucible`, set the difficulty of the card, start.
4. Keep the window open. It shows the result.

**Short test battle** is for trying the way there and back: you get ten Militia, and the enemy does nothing and owns a Barracks and a Villager close to you. A player with only Houses would be defeated at once ([F-0016](../../research/findings/F-0016-houses-and-walls-do-not-keep-a-player.md)).

## Look at a chosen battle

```
uv run crucible-look FOLDER --seed 5 --map black-forest --enemy Franks --enemy Goths --goal king --curse 1:war_drums:2
```

It writes `FOLDER/canticle-crucible.aoe2scenario` without the app and without pay, also with what no match has shown yet. `--ally`, `--apart`, `--dial`, `--global`, `--boon` and `--difficulty` choose the rest, `--upgrade ID:LEVEL` and `--mastered ID` give the player what the Glory Store sells, and `--name` the name of the file. `crucible-look --read FILE --mark N` says what the report of that battle holds.

## What counts

The script in the scenario writes `profile/canticle-crucible.xsdat` in each game second: the number of the battle, the difficulty, the winner as the game names it, and for each player his team, whether he is in the game, whether the game's condition "player defeated" holds, the second at which he fell or left, and his numbers. The winner that the game names never wins a battle for you: it may be who leads by score.

**A battle is never lost by closing or restarting the game.** "Defeated" alone does not tell that from being destroyed, as a quit among players who fight on reads as defeated. So the report also says what you still had, units and buildings by their worth, when it was last seen while you were in the game.

| What the report shows | What the app says |
|---|---|
| Every enemy is defeated or out by the goal, your side is not, whoever the game names | Won |
| A duel that has ended, you are defeated and the enemy is not, whatever was left | Lost |
| You are defeated, you had nothing left, and no ally fights on | Lost |
| You are defeated, you had nothing left, and your ally fights on | **Your ally fights on**: a win of the ally still counts. Or load again, or take the loss |
| You are defeated or out of the match, and something of yours stood, or the report does not say. **A quit and a resignation end so** | **No result**: load it again, or take it as a loss |
| Ended in any other way, or over before it was seen running | No result, with the same two choices |
| Running, you in it, and then nothing more | Still "in battle". Nothing counts until the player gives it up |
| No file, a file of another battle, or a half written one | Waiting. Nothing counts. A file whose numbers stay short gives the result without them |

Outside a duel, a real defeat that leaves a house or a wall standing, or whose last thing fell after the last look, is not counted by itself either: the mistake offers the choice and never takes the battle away. It also means that such a battle can be loaded again.

**Who fell.** The report holds for each player the second at which he was first seen defeated, by the game or by a goal of the battle. An enemy pays when that second is not later than yours. Enemies who beat each other after you fell pay nothing, also when the report is read long after. A report of an older scenario holds no seconds, and every defeated enemy in it counts.

In the game a duel was loaded, won, lost by being destroyed, resigned and quit; a computer player gave up; a battle of eight was quit; and a battle with an ally was won, resigned and quit ([F-0053](../../research/findings/F-0053-resigning-a-duel-and-quitting-defeat-nobody.md)). A win is read right. A computer player who gives up is held as defeated. **What you still had and the seconds at which players fell were not yet seen in the game**, and neither was a defeat with an ally who plays on. Outside a duel, no loss is counted without the player's word until a report says that nothing was left.

The first win or loss of a battle stays, also after "Restart" in the game. The screens keep the battle that is out in the save, with the mark of its load: after a new start its result is read and paid, or it is waited for. A battle that runs is not replaced by another; if the game will never say how it ended, the player gives it up. The first window behind `--trial` keeps nothing.

## What a battle keeps

Every battle with a result stays in the save, in `battles`, the oldest first, and nothing removes one (`melee/fought.py`). **The History screen reads these records and nothing else.** A record holds the roll (enemies, ally, goal, curses, boons, and the difficulty and Potential that were played), your civilization and its swapped pieces, the map, whether it was won, which enemies fell, what it paid, the items that were on, its length and the date, and for each player, you first, then your ally, then the enemies, the numbers of the game by name. A name that is missing was not recorded, which does not say 0.

The report holds the numbers (`report_numbers.py` lists them, and the script gets its lines from that list) and, for up to 120 minutes, each player's population, military population and resources gathered. A battle that was taken as a loss keeps what was last told. One that was given up keeps nothing.

**None of these numbers was seen in a match yet.** See each once before a screen or a feat uses it. What the game does not give is not kept: buying and selling at the Market (only that a Market stood), units trained as a count (the worth of all that were trained is kept), and who killed a King (only when each player lost his last). A battle of a Crucible run is not recorded.

## Items

A draw of an item gives one of the list in `melee/data/items.json` in a rarity: more of the rare ones on a higher difficulty and with Potential. One that is owned as good already pays Shards instead, and so does every draw while there is no item to offer. An item can be improved with Shards of any civilization. One item is worn (`slots` in the file), and it goes into the battle with what the script does for you, and into the record of the battle. The page is in the menu once an item was found, and a tab once something in it was found.

**At the bench** each item is a piece `item/<id>` whose versions are its rarities. All rarities of an item stand in the same match where one match holds them, so that one played match offers whole items. The uniques have matches of their own, after the others:

```
uv run python -m crucible.bench make --items --trap --out FOLDER
uv run python -m crucible.bench read FOLDER/canticle-items-1.plan.json PROFILE/canticle-items-1.xsdat --game 101.103.57257
```

Play it as any match of the bench (see below), and commit what `read` writes: the record in `proofs/` and `civs/data/proofs/item.json`. A proof shows that the numbers are set. It does not show that Monks then heal faster or that a source then holds more.

**The list is that of the old Crucible**, worded anew, and its numbers and odds are guesses. Of the uniques the script gives those with `effects`. As everything else, an item is offered only with a `proof`, and only if the script can give all that it does (`items.missing`). **Today no item has a proof**, so a real save gets none. With `--sample` data the whole list is there to look at.

## History

The menu of an open save has History once a battle is finished. It lists the records of `battles`, eight to a page and the latest first, and has a second tab with what they add up to (`screen/history.py`, `screen/statistics.py`). A number that no battle recorded is left out, and a save from before the records has no History until its next battle. Crucible runs have no tab: nothing records their battles yet.

## Make the one file for Windows

GitHub makes it after each push, on Windows, and tries it: on the page of the run it is called Crucible. To start the program from this copy instead, double-click [crucible.cmd](../../crucible.cmd).

A Windows program is made on Windows. You need [uv](https://docs.astral.sh/uv/) and this repository on a local disk ([F-0001](../../research/findings/F-0001-checks-fail-on-a-windows-network-drive.md)). In its top folder:

```
uv run --package crucible --group build crucible-pack
```

It writes `projects\crucible\dist\Crucible.exe` with PyInstaller, starts it twice without a window to try it, and prints the time of each start, the size and the SHA-256. The window of the packed file needs the WebView2 runtime, which Windows 10 and 11 normally have.

On Linux the same command makes a file that passes the same self-test. Its window needs a web view of the system, so only Windows is meant.

## Libraries

| Library | For | Licence |
|---|---|---|
| [AoE2ScenarioParser](https://github.com/KSneijders/AoE2ScenarioParser) 0.9.9 | Writes the scenario | GPL-3.0 ([decision 0011](../../standards/decisions/0011-the-scenario-parser-is-gpl.md)) |
| [pywebview](https://pywebview.flowrl.com/) 6.2.1 | The window | BSD-3-Clause |
| [Pillow](https://python-pillow.org/) 13 | Draws the pictures of maps | MIT-CMU |
| pythonnet, clr_loader, bottle, proxy_tools | Come with pywebview | MIT |
| [PyInstaller](https://pyinstaller.org/) 6.22.3 | Packs the file. Only for building | GPL-2.0 or later, with an exception that lets the packed program have any licence. Its hooks are partly Apache-2.0 |
