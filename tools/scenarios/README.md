# scenarios

Reads scenario files with [AoE2ScenarioParser](https://github.com/KSneijders/AoE2ScenarioParser), compares them, and lists what Python can set in them.

- **Supports:** AoE2 DE. Files of Return of Rome open too, but nothing here was tested on them.
- **Belongs here:** all code that uses AoE2ScenarioParser, and only that.
- **Does not belong here:** scenarios of the game, and anything about one mission.
- **Licence:** [GPL-3.0](LICENSE), not MIT. Nothing else in the repository imports this package: [decision 0011](../../standards/decisions/0011-the-scenario-parser-is-gpl.md).

## Use

| Command | What it does |
|---|---|
| `uv run scenarios compare FIRST SECOND` | Lists every stored field that differs. The exit code is 1 when there is one. It never shows the text of an AI |
| `uv run scenarios switch BASE TARGET --technology 22 --seconds 30` | Saves a copy in which player 1 loses the technology at the start and gets it back after 30 seconds |
| `uv run scenarios records tools/scenarios/records.json` | Measures the library again, and keeps the notes. It takes about 40 seconds |

## The records

[records.json](records.json) has one record for each condition, effect and setting. Its `id`, such as `effect-39`, never changes. `known` at the top counts what is filled in.

| Place | What is in it | Who fills it |
|---|---|---|
| `python` | The call, its fields, their defaults, and what stands in the file when a field is left out | The command. For settings, only the type and the value in an empty scenario |
| `makers` | How often the makers of the game use it in their scenarios. `never_there` lists what the library writes by itself and they never have | Counted once, on 2026-12-25. The script is not here |
| `editor` | What the scenario editor offers | By hand |
| `game` | What the game does | By hand, from findings |
| `findings` | Numbers of [findings](../../research/findings/README.md), also about Return of Rome | By hand |

An empty place means that we do not know it yet. The command changes `python` and `known` only. It stops when a record with notes would disappear.

After an update of the library, `never_there` may be out of date.
