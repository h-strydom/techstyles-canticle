# Pieces of civilizations

A piece is one part of a civilization that another one can get: a unique unit, a bonus, a team bonus or a unique technology. Most have three versions: Normal, Improved and Perfect. The data is in `data/`, one file for each civilization.

## The form

```json
{"id": "cheap_town_centers", "slot": "bonus",
 "versions": {
  "normal": [{"do": "times", "stat": "wood_cost", "on": ["Town Center"], "value": 0.5, "from_age": "castle"}],
  "improved": [{"do": "times", "stat": "wood_cost", "on": ["Town Center"], "value": 0.5}]
 }}
```

- **do** is the verb. `times`, `add`, `faster`, `give` and `player_times` change a number. The others name one thing that the game can do, such as `trample`.
- **on** names units and buildings as [the technology tree](../../../../../tools/techtree/README.md) names them, from `things.json`. `@name` is a list of ours from `groups.json`, and `class:name` is a class of the game.
- **The card** is made from these fields by `words.py`. No text of the game or of a wiki is kept, so a card cannot say something else than the effect does.
- **sets** and **times** replace **value** where the game sets a number or multiplies one.
- **team** says that the whole team gets the effect. A piece in the `team` slot says it on its card without that.
- **age** of a unique technology is printed on its card.
- **proofs** names, for each version, a result file, the match in it and the digest of the effects that the match showed. A version is offered only if the file is there, names the match and the effects are still the same (`offer.py`). For a piece, the script that gives it, the numbers of its targets and the game version in `data/game.json` must be the same too. The test bench writes its proofs into `data/proofs/`, apart from the pieces, with the version of the game and the date ([the bench](../../../README.md#the-test-bench)). Today no version has a proof.

`data/elites.json` holds, for each unit with an Elite form, the numbers of its research, of what switches it on and of what the research does. It is taken from the data of the game: `uv run python -m crucible.civs.elites TREE`, where `TREE` is the file that [the technology tree](../../../../../tools/techtree/README.md) writes. Take it anew with every version in `data/game.json`; the bench refuses to work otherwise.

A higher version is at least as strong as the one below it, takes nothing away and has another card. `ladder.py` checks this for all pieces.

## The words on a card

They are made from the effects, never written by hand, so that they are true. The one exception is `as_game` (see [the game's own commands](#the-games-own-commands)). Each part is `number word: who, from the age`, such as `+1/+2 range: Foot Archers except Skirmisher-line, from the Castle/Imperial Age`. Parts are separated by `;`, in the order of the effects, so the most important effect stands first in the data. Nothing is explained or justified.

- A slash between two signed numbers of one age is melee and pierce armour; with ages it is one value per age.
- One word for one thing: gather rate, training speed, research speed, attack speed, build time, hit points, armour, starting food.
- A list in `data/groups.json` has a name only where one name says what is in it. Where it would not, its `name` is the list of the words that make it up.
- A team effect, and only that, carries `(you and your allies)`: once at the end where all of a card is for the team, else on each team part, after the own parts.
- A technology is written as research (`-50% food research cost: Bloodlines and Light Cavalry upgrade`) and is never put in the plural.
- Which word fits (build time or training speed, gather rate or research speed) is chosen by the targets of the effect (`kinds.py`), not by their names.

## Proposals

The 31 civilizations of the second round were written from the game's data by us. Their files say `"proposed": true`. A proposal is never offered, proof or not, until the owner has looked through it and the line is taken out.

The higher versions follow the pattern of the first 25:

1. **Unique units** have only Normal.
2. A bonus that starts in an age or grows with the ages: **Improved** gives its last value from the start. **Perfect** widens who gets it, or doubles it.
3. Any other bonus: **Improved** widens who gets it to the next larger group (foragers, then all who bring food). If there is no larger group, it doubles the number.
4. **Perfect** is Improved and one step more: a wider group, double the number, or a small second effect.
5. Research that is cheaper or free: the list grows, or cheaper becomes free.

Where no step fits without being absurd, there is no higher version.

The Flemish Revolution's higher versions are those of the owner's older Crucible: **Improved** opens the research at the Town Centers once you have 50 Villagers, and **Perfect**, which keeps that, lets it be researched again at full price. Every version turns Villagers into Flemish Militia: a Villager can become one kind of unit only.

## What was decided

- A hero (Liu Bei, Cao Cao, Sun Jian) is not a piece: it is one unit for a whole match.
- A piece that upgrades an ordinary line (Savar, Legionary, Winged Hussar) is offered only to a civilization that has the line. The piece says so in `needs`.
- A card says to whom it is of use when fewer than half of the civilizations would get anything from it. `rare.json` holds who has what, taken from the game's data.
- Slav farmers keep the data's 23% until a match has measured what a Farmer brings in.
- Where no higher step fits, a piece has only Normal.
- What we are not sure that the game can do is tested early.

## Commands

```
uv run python -m crucible.civs cards britons
uv run python -m crucible.civs ways
uv run python -m crucible.civs compare
uv run python -m crucible.civs page --out pieces.html
uv run python -m crucible.civs costs
```

`costs` writes `data/costs.json` from the technology tree: which names cost which resource. It writes `data/prices.json` too: the prices that a fixed discount counting twice stops at, at 80%. A test refuses an effect that makes cheaper what costs nothing. No other number that an effect multiplies was nought in the game's data of version 101.103.57257, looked at once by hand.

`page` writes one file with every card, for reading. `compare` needs the file that `techtree make` writes. It compares the Normal versions with that data: values and targets, not ages. Each line has one label:

| Label | Meaning |
|---|---|
| same | For each target that we name, the data has a command of this kind with our value |
| other value | The data has such a command for a target, with another value |
| no such command found | There is no command of the kind that we look for. The game may do it another way |
| also in the game | The data gives the same change to a thing that we do not name |
| not compared | We have no reading for the verb, or there is nothing to compare |
| in the game only | A command of the civilization or of its technology that none of our effects speaks of |

"same" covers only the effects that we list. It does not say that the game's bonus has no other part.

## The game's own commands

`{"do": "as_game", "stat": NAME}` is a list of commands of the game's data, sent as they are. [`borrowed_list.py`](borrowed_list.py) says for each name which technology or team bonus of the data the commands are, by its number, and what the card says. It is also where the player numbers without a name come from. A few things the data does with no command of its own, such as switching a technology off, are written there by hand. A borrower gets what the owner of the bonus gets, drawbacks included.

```
uv run python -m crucible.civs.borrowed TREE
```

writes `data/borrowed.json`. Take it anew with every version of the game.

## Where the data came from

The owner's older Crucible had effects for 25 of the 56 civilizations. All its parts were moved by a script, once. We wrote the other 31 from the game's data, as proposals. Which technologies and units a civilization lacks is not kept here, because `techtree reach` reads it from the game.

## How a piece can reach another civilization

`delivery.py` says it for each effect. **Nothing was seen in AoE2 DE.**

| Way | Meaning |
|---|---|
| SCRIPT | A script sets it once, when the match starts |
| TRIGGER | A trigger or a script rule has to watch: a start, a new age, a research |
| UNSURE | We know no route. A test has to say, and it may end in a data mod or in nothing |
| DATA_MOD | Only a data mod can do it. No effect is known to be here |
| NOT_AT_ALL | Nothing can do it. No effect is known to be here |

"read" rests on these:

- [Functions](https://ugc.aoe2.rocks/general/xs/functions/functions/) and [constants](https://ugc.aoe2.rocks/general/xs/constants/constants/) of the UGC guide: `xsEffectAmount` with `cSetAttribute`, `cAddAttribute`, `cMulAttribute`, `cModResource`, `cEnableObject`, `cUpgradeUnit` and `cModifyTech`, and `xsResearchTechnology`.
- [Known faults](https://ugc.aoe2.rocks/general/xs/bugs/Important/): the older commands for the price and time of a technology do nothing, and `cModifyTech` is the one to use. Researching a technology twice by script crashes the game.
- The game's own data, which gives most bonuses as the same kind of command.

Limits that the first test matches should look at:

- For the population that something takes, only setting a negative value is known to work ([F-0012](../../../../../research/findings/F-0012-triggers-cannot-halve-population.md)). Our pieces multiply, so they are UNSURE.
- A unit without an attack class cannot be given attack against it until attribute 161 adds the class ([F-0011](../../../../../research/findings/F-0011-attack-class-needs-attribute-161.md)). Manipur Cavalry needs that, so such pieces are TRIGGER.
- A script changes the unit that it names. After an upgrade a unit can keep its old number, so every number of a line is needed ([F-0010](../../../../../research/findings/F-0010-upgraded-units-keep-their-id.md), seen in Return of Rome only).
- A technology that a script switches on skips what it requires ([F-0007](../../../../../research/findings/F-0007-enabling-a-technology-skips-requirements.md), Return of Rome only).
- A unique technology of another civilization has no button. Its effects can be given at its age. Whether `cModifyTech` can put the real button into the Castle is not tried.
- Whether `xsResearchTechnology` can research a bonus technology of another civilization is not tried. If it can, a Normal version is the game's own bonus.

## First pieces to try

They are fun, their route is the best known one and one short match shows each. "Trigger" marks those that a trigger or a script rule has to give.

| Piece | Why |
|---|---|
| `britons/longbowman` | The best known unit swap. One enable command, and the unit and its range show at once. |
| `franks/throwing_axeman` | Gives a civilization without ranged infantry one. Same single command to test. |
| `goths/huskarl` | Turns a weak matchup against archers around. Same single command to test. |
| `japanese/samurai` | A duelist against other unique units. Same single command to test. |
| `inca/kamayuk` | Pikes with reach, which looks different in a fight. Same single command to test. |
| `celts/woad_raider` | Very fast infantry, plain to see. Same single command to test. |
| `italians/genoese_crossbowman` | Archers against horses. Same single command to test. |
| `britons/shepherds` | A plain opening choice. A script reads the work rate back. |
| `franks/foragers` | Changes how a player opens. A script reads the work rate back. |
| `celts/lumberjacks` | Wood pays for everything, so it mixes with anything. A script reads it back. |
| `aztecs/villager_carry` | Helps every economy. One number on a Villager that shows in his panel. |
| `inca/cheap_stone` | More Castles is a wild change. The price shows on every button. |
| `italians/cheap_age_up` | Everybody feels it, three times a match. The price shows on the button. |
| `huns/no_houses` | Changes how a whole match is built. Seen in the first second. |
| `chinese/extra_villagers` | Trigger. The wildest opening. A trigger creates Villagers, and our missions create units already. |
| `huns/scouting_horse` | Trigger. A second scout from the first second. A trigger creates it, and it is seen at once. |
| `gurjaras/start_bushes` | Trigger. A small gift on the map that is seen at once. A trigger places the bushes. |
| `byzantines/cheap_trash` | Cheap counter units for any army. The prices show on the buttons. |
| `celts/furor_celtica` | Siege that does not die easily. The hit points show in the panel. |
| `aztecs/garland_wars` | Plain extra attack on all melee infantry. It shows in the panel. |
| `hindustanis/shatagni` | Range that nobody expects on gunpowder. It shows in the panel. |
| `japanese/yasama` | Towers that shoot several arrows. Seen at once when a tower shoots. |
| `burmese/manipur_cavalry` | Trigger. Makes Knights eat archers. The attack shows in the panel. |
| `byzantines/logistica` | Trample on a cavalry unit changes every fight. Seen when a group is hit. |
| `cumans/steppe_husbandry` | A flood of light cavalry. The training time is seen at the Stable. |
| `gurjaras/camel_elephant_train` | Makes the slow expensive units practical. Seen at the training bar. |
| `bulgarians/stirrups` | Cavalry that hits faster goes with every cavalry piece. It shows in the panel. |
| `franks/chivalry` | Faster Stables, one number on one building. Seen at the training bar. |
| `japanese/kataparuto` | Trebuchets that move and shoot quickly. Seen with one Trebuchet. |
| `dravidians/medical_corps` | Elephants that heal themselves. Seen on one hurt elephant. |
| `ethiopians/torsion_engines` | Mangonels and rams that hit a wider area. Seen with one shot. |
