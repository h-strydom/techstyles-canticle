# techtree

The technology tree as data, and answers about it: what a player can still reach, which trunk to switch off, what is wrong with a list of limits, and the way to a unit with its cost and time.

- **Supports:** AoE2 DE and Return of Rome, as two data sets of one model. Another reader can write the same form.
- **Belongs here:** what the game's data says about who can have what, and what follows from it.
- **Does not belong here:** the game's data itself, how strong a unit is, and what an AI should want.

Why it works like this: [decision 0017](../../standards/decisions/0017-one-technology-tree.md).

## Use

First read both games from an installation of AoE2 DE. It takes half a minute, changes nothing there, and writes two files into `~/.local/share/canticle/techtree/`. Do not commit them.

```
uv run techtree make "C:/Program Files (x86)/Steam/steamapps/common/AoE2DE"
```

| Command | What it says |
|---|---|
| `uv run techtree reach Britons --off Barracks` | All that he can still have |
| `uv run techtree forbid Sicilians Serjeant` | What to switch off, with the numbers for the game, and what else falls. With the first one the least falls. A unit comes with its later forms, and nothing stands here that `check` refuses |
| `uv run techtree check Britons --off Archer --off Skirmisher` | What is wrong with these limits |
| `uv run techtree way Franks Paladin` | The steps, with cost and time |
| `uv run techtree trunks Goths` | For each building, what falls with it |
| `uv run techtree compare INSTALLATION --public data.json` | Where the data and other lists disagree: the tree pages of the game, and [aoe2techtree](https://github.com/SiegeEngineers/aoe2techtree) |

`--game return-of-rome` stands before the command. After a civilization, or `nobody` for one without bonuses that lacks nothing, all commands take:

| Option | Meaning |
|---|---|
| `--off NAME` | A name covers a building in the form of every age, and a unit with the technology of the same name. `thing:87` and `technology:100` are single numbers |
| `--age 1` | The age at the start, from 0 |
| `--standing NAME` | What stands at the start beside a town center and a villager |
| `--nomad` | No town center. The villagers can found the first one |
| `--finished` | All technologies are done |
| `--ally NAME` | A civilization whose team bonus he gets |

The exit code is 0 when all went well, 1 when `check` refuses something or there is no answer, and 2 for a wrong name or file.

`uv run scenarios limits SCENARIO TREE` checks what a scenario file switches off in its options. It does not look at triggers.

## In code

```python
player = Player(load(path), Game("Britons"), Start(age=1))
player.reach(switch(player.tree, "Archery Range").off).names()
check(player, off, forbidden, meant)
```

`check` gives five kinds of problems. `twigs` and `open` are refused, and the others are only named:

| Kind | Meaning |
|---|---|
| `twigs` | At least two kinds of units of one building are off from their first form on, at least as many as are left, and the building is not. `meant` names a building where the author wants that |
| `open` | He can still have something that is off or forbidden: in another building, as a gift, or in a later form |
| `nothing` | It changes nothing. He never has it, or it falls with something else that is off |
| `stands` | It is off, and he starts with it. Or it is not off, and no menu has a button for it |
| `unknown` | Something in his reach does what the tool does not understand, so the answer may miss a way |

## What the game stops

What a scenario can switch off, in its options or by trigger, are things and technologies by their numbers. "Known" has a finding. For all others the tool takes the careful side, and [EXP-20261225-10](../../research/experiments/EXP-20261225-10-the-tree-in-the-game/plan.md) tries them in AoE2 DE.

| When this is off | What the tool takes for true | |
|---|---|---|
| A building in all its forms | He cannot build it, and all that only it makes falls | to be tried |
| Only the first form of a building | He can build the later form after the next age | to be tried |
| A building that stands | It goes on working | to be tried |
| A unit | He cannot train it. Its later forms can still come | to be tried. In Return of Rome a later form that is off itself stays hidden: [F-0009](../../research/findings/F-0009-disabled-units-stay-hidden.md) |
| A unit that is given, or that an upgrade makes of others | It still comes | to be tried |
| A technology, also an age | He cannot research it, and what needs it falls | to be tried |
| A technology that happens by itself | It does not happen | to be tried |
| A technology that a trigger switches on again | Not in the tool | known for Return of Rome: [its requirements do not count](../../research/findings/F-0007-enabling-a-technology-skips-requirements.md) |

## Where a building is not the whole trunk

In all other cases, one building in all its forms covers its units. In Return of Rome there is no exception. Huskarls and Tarkans are none either: another building makes them only after a technology of the Castle.

The Castle Age is not the whole trunk of the Town Center: the Cumans can build a second one in the Feudal Age.

| Civilization | Unit | Made or given at |
|---|---|---|
| Bulgarians | Konnik, Petard | Castle and Krepost |
| Sicilians | Serjeant | Castle, Donjon, and as a gift for First Crusade |
| Sicilians | Spearman and later forms | Barracks and Donjon |
| Sicilians | Donjon | Villagers and Serjeants build it |
| Burgundians | Flemish Militia | Barracks, and Flemish Revolution turns Villagers into it |
| Mapuche | Skirmisher and later forms | Archery Range and Settlement |
| Mapuche | Spearman and later forms | Barracks and Settlement |
| Spartans | Polemarch | Town Center, and as a gift |
| Armenians, Georgians | Monk, and the Warrior Priest of the Armenians | Monastery, and its other form Fortified Church, which has a name of its own |
| Muisca | Temple Guard | Barracks and Monastery |
| Malay | All ships | Dock, and its later form Harbor, which has a name of its own |

## Ways in that the data does not show

- Monks convert units and buildings. Relics, trade and gifts bring resources, and no things.
- Triggers can create things, research technologies, and change who owns something.
- `--ally` counts the team bonus of an ally, and not what he researches. Cuman Mercenaries, for example, gives Kipchaks to all allies of the Cumans.
- The mode "all technologies" is not in the model.
- The first town center of a nomad start: the data says that it needs the Castle Age. The owner remembers that villagers can found it at once, and the tool takes that for true. `Start(first_center=False)` does not.

## What to know about the data

- Most commands of an effect only change how strong, fast or cheap something is. `unread.py` has the numbers that we have looked at, and the tool names each other one that a player can meet. In this version of the game these are two: the first Llama of the Inca, and Cuman Mercenaries.
- Some bonuses run a function in the game's file `Effects.xs`. We have read which ones bring things. Some change prices, such as the Fyrd of the Saxons and Butalmapu of the Mapuche, and `way` does not count those.
- The Cumans' second Town Center stands in no command that brings a thing. A resource (218) counts how many they may build, and the game does the rest. The tool does not know the number.
- The data lets nearly everybody build a Rice Farm wherever he can build a Farm, but gives it no button in any menu. We take it that nobody can make it, and `check` says so when only the Farm is off.

- A technology without a place happens by itself, but not when it has a price. A bonus that takes the price away switches it on.
- Bonuses change what things cost, and `way` counts them. It does not know that a bonus makes a building work faster, how long gathering takes, or that several villagers build faster.
- Some technologies exclude each other. `reach` shows all of them, and says "only one of".
- Some belong to one mode of the game, by a number. We know what most of these numbers mean only from the names that the makers use. `Game(mode=13)` brings the ones named `[SCEN]`. Whether a scenario uses them is not known, and without it the tool leaves them out.
