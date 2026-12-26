# scenarios

Reads scenario files with [AoE2ScenarioParser](https://github.com/KSneijders/AoE2ScenarioParser), compares them, and lists what Python can set in them.

- **Supports:** AoE2 DE. `scenarios.rome` starts scenarios for Return of Rome, with the marks that its editor writes. Its `set_up` and `place` also serve scenarios of AoE2 DE. The commands were not tested on files of Return of Rome.
- **Belongs here:** what more than one part needs to read, compare or change scenario files.
- **Does not belong here:** scenarios of the game, and anything about one mission.

## Use

| Command | What it does |
|---|---|
| `uv run scenarios compare FIRST SECOND` | Lists every stored field that differs, in its value or only in its bytes, and compares the whole content at the end. How it is packed does not count. It never shows the text of an AI, or its bytes. `--limit 100000` shows all of a long list |
| `uv run scenarios switch BASE TARGET --technology 22 --seconds 30` | Saves a copy in which player 1 loses the technology at the start and gets it back after 30 seconds. It never writes over a file |
| `uv run scenarios limits FILE TREE` | Checks what each player has switched off in the options, with a file that [`techtree make`](../techtree/README.md) wrote. It refuses single units where their building is meant, and names limits that change nothing. For a random civilization it looks at each one, which can take half a minute |
| `uv run scenarios records tools/scenarios/records.json` | Measures the library again, and keeps the notes. It takes about 40 seconds |

The exit code is 0 when all went well, 1 when `compare` finds a difference or `limits` refuses something, and 2 when a file cannot be read or something would be lost.

## The records

[records.json](records.json) has one record for each condition, effect and setting. Its `id`, such as `effect-39`, never changes. `known` at the top counts what is filled in.

| Place | What is in it | Who fills it |
|---|---|---|
| `python` | The call, its fields, their defaults, and what stands in the file when a field is left out | The command. For settings, only the type and the value in an empty scenario. `given` marks a value that has no default |
| `makers` | How often the makers of the game use it in their scenarios. 0 is an answer too. `never_there` lists what the library writes by itself and they never have | Counted once, on 2026-12-25. The script is not here |
| `editor` | What the scenario editor offers | By hand |
| `game` | What the game does | By hand, from findings |
| `findings` | Numbers of [findings](../../research/findings/README.md), also about Return of Rome | By hand |

An empty place means that we do not know it yet, and `false` is an answer. The command changes only what it measures, and keeps everything else, also places that you add. It stops when a record with notes would disappear, or when its number now belongs to another name.

After an update of the library, `never_there` may be out of date.
