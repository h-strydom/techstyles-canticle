# 0017: One technology tree for all tools, read from an installed game

Status: proposed
Date: 2026-12-25

## Context

Limits on technology went wrong again and again: single units were off, and not the building that makes them ([decision 0016](0016-limits-work-at-the-trunk.md)). The missions have two walks through two trees, and AoE2 DE has 62 civilizations with many more exceptions. The computer player needs the same tree to plan.

The game holds this three times: in its data file, in the pages that it shows to players, and in the program itself. Public data is made from the pages.

## Decision

`tools/techtree/` is a new package. It replaces the trees of the missions, when their project takes it over.

**The model.** Things (units and buildings), technologies and civilizations, with the numbers of the game. The effects stay as the game stores them, and one module says what they mean. A second module turns them into plain rules for one player: "he has this when he has those, and so many of these". Everything is such a rule: what makes what, an age that needs two of several buildings, an upgrade, a gift, a building that another one becomes. The civilization, its allies and all that happens in the first second are done before that.

**The answers.** All of them ask the same rules.

| Question | How |
|---|---|
| What can he still reach? | A walk through all rules that are open |
| Which trunk forbids X, and what falls with it? | A walk without each switch, then pairs, then three |
| Which limits are wrong? | Many single things of one building, ways that stay open, limits that change nothing |
| The way to X, its cost and time? | A search for the cheapest rules, which is good and not always the best |

**Careful.** When we do not know what the game stops, the walk leaves the way open. So a check can refuse too much, and never lets a known way pass. The [README](../../tools/techtree/README.md#what-the-game-stops) lists what is not known.

**The data stays out of the repository.** `techtree make` reads it from an installation. Tests use an invented game. [BOR-2](../borrowed.md#bor-2) asks for a licence that the game's data does not have, and [BOR-5](../borrowed.md#bor-5) keeps game data out of the only folder with an exception. The file has names, costs and effects of the whole game, so it is a copy of a large part of the data, and not a few facts. What may stand here: single facts in a finding, and numbers of things that our code names.

**The library.** genieutils-py 0.1.2 reads the data file. It is under the LGPL-3.0, which fits the GPL-3.0. A reader of our own would need the whole form of the file, because the technologies stand at its end. The version is fixed, since an update of the game can need a new one.

**Two games, one model.** AoE2 DE and Return of Rome are two files in the same form. The difference is in the data, and in the list of ages in `game_data.py`. Another reader, such as the one for AoE1 DE, can write the same form.

**The scenario tool uses it.** `scenarios limits` checks the options of a scenario file, so `tools/scenarios/` depends on `tools/techtree/`, and never the other way.

## Consequences

- A check or build that needs the real tree needs a file that `techtree make` wrote. `uv run check` does not.
- The missions keep small trees of Return of Rome and AoE1 DE in the repository. By the reasoning above they would leave it too. That is for the owner to decide, and until then both can stay: the tool reads its form from any path.
- After an update of the game, `techtree make` and `techtree compare` show what changed.
- The data file is not the last word. [F-0032](../../research/findings/F-0032-tree-pages-and-data-disagree.md) shows where the game disagrees with itself, and [a plan](../../research/experiments/EXP-20261225-10-the-tree-in-the-game/plan.md) tries a sample.
