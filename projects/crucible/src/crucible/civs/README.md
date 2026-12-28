# Pieces of civilizations

A piece is one part of a civilization that another one can get: a unique unit, a bonus, a team bonus or a unique technology. Most have three versions: Normal, Improved and Perfect. The data is in `data/`, one file for each civilization.

## The form

```json
{"id": "cheap_town_centers", "slot": "bonus", "kind": "economy",
 "versions": {
  "normal": [{"do": "times", "stat": "wood_cost", "on": ["Town Center"], "value": 0.5, "from_age": "castle"}],
  "improved": [{"do": "times", "stat": "wood_cost", "on": ["Town Center"], "value": 0.5}]
 }}
```

- **do** is the verb. `times`, `add`, `faster`, `give` and `player_times` change a number. The others name one thing that the game can do, such as `trample`.
- **on** names units and buildings as [the technology tree](../../../../../tools/techtree/README.md) names them, from `things.json`. `@name` is a list of ours from `groups.json`, and `class:name` is a class of the game.
- **The card** is made from these fields by `words.py`. No text of the game or of a wiki is kept, so a card cannot say something else than the effect does.
- **proofs** names, for each version, a written result and the match in it. A version without one is never offered (`offer.py`). Today no version has one.

## Commands

```
uv run python -m crucible.civs cards britons
uv run python -m crucible.civs ways
uv run python -m crucible.civs compare
```

`compare` needs the file that `techtree make` writes. It compares the Normal versions with that data: values and targets, not ages. A verb that the game does in another way than by a plain command is listed as not compared.

## Where the data came from

The owner's older Crucible had effects for 25 of the 56 civilizations. All its parts were moved by a script, once. The other 31 are named in `without_pieces.json`: nobody has written their pieces or chosen their better versions. Which technologies and units a civilization lacks is not kept here, because `techtree reach` reads it from the game.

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
- [Known faults](https://ugc.aoe2.rocks/general/xs/bugs/Task/): the older commands for the price and time of a technology do nothing, and `cModifyTech` is the one to use. Researching a technology twice by script crashes the game.
- The game's own data, which gives most bonuses as the same kind of command.

Limits that the first test matches should look at:

- A script changes the unit that it names. After an upgrade a unit can keep its old number, so every number of a line is needed ([F-0010](../../../../../research/findings/F-0010-upgraded-units-keep-their-id.md), seen in Return of Rome only).
- A technology that a script switches on skips what it requires ([F-0007](../../../../../research/findings/F-0007-enabling-a-technology-skips-requirements.md), Return of Rome only).
- A unique technology of another civilization has no button. Its effects can be given at its age. Whether `cModifyTech` can put the real button into the Castle is not tried.
- Whether `xsResearchTechnology` can research a bonus technology of another civilization is not tried. If it can, a Normal version is the game's own bonus.
