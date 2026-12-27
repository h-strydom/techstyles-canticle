# EXP-20261227-01: Which forms of objectives does the game tick, untick and count?

- Searched: objective, checkbox, tick, mark, header, counter, variable
- Found: [F-0042](../../findings/F-0042-the-makers-format-text-only-in-some-places.md) says that the makers start most objectives with `+ ` or `- `, not what the game shows. [EXP-20261226-01](../EXP-20261226-01-formatted-text-in-the-game/results.md) saw that a mark at the start becomes a sign and that a variable is replaced, but looked at no objective that is done. Fact 149 of the [old findings](../../old-findings.md) says that no variable shows in an objective, against that run.
- Attempt: 1
- Main measure: in Return of Rome, whether an objective that is done shows it, and shows it no more when it is undone
- Pass: in Return of Rome, `+ I` shows a sign that it is done with two Houses, and shows none after one of the two is deleted
- Fail: `+ I` shows no sign with two Houses, or keeps it after one is deleted
- Undecided: anything else, such as a scenario that does not load
- Stop: after the steps below, at most 10 minutes with the game on for each game
- Review: not yet

## Method

One person, on the current build, in English, at speed Normal. No cheats. `uv run ror-missions goals FOLDER` makes the two scenarios, with FOLDER outside every repository. Copy each into the scenario folder of its game and start it from the list of custom scenarios. The commit goes into the results.

The person has a Town Center, one House, three villagers, 900 wood, and a heap of rubble 20 tiles to the east.

| Step | Do | Pictures |
|---|---|---|
| 1 | Wait 20 seconds. Look at the screen, then open Objectives | the objectives on the screen and in the panel |
| 2 | Build a second House | both again, when it stands |
| 3 | Delete one House | both again, after 5 seconds |
| 4 | Build two Houses, so that three stand | both again |
| 5 | Gather or spend some wood | the line K |
| 6 | Walk a villager to the heap of rubble | the message, and the place where the heap stood |

## What we expect

Written before anybody looked. `+ ` and `- ` show a sign, and `C` none. `E` is ticked after 15 seconds. `F` does not show. `I` is ticked with two Houses and loses the tick when one is deleted. `J` counts 1, 2, 1, 3, and the lines `L` show the same number, one at a time. `K` follows the wood, which is the least sure. The message of step 6 names the number of Houses, and the heap vanishes.

## Results, to fill

| Form | Return of Rome | AoE2 DE |
|---|---|---|
| `+ A`: the sign | | |
| `- B`: the sign | | |
| `C`: without a mark | | |
| `H`: header | | |
| `D`: in the panel only | | |
| `E`: done | | |
| `F`: switched off | | |
| `G`: muted | | |
| `I`: done | | |
| `I`: undone | | |
| `J`: counts up and down | | |
| `K`: follows the stock | | |
| `L`: one line at a time | | |
| Message and vanishing heap | | |

## Deviations
