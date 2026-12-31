# logbook

One log file for each start of `canticle`, of the Crucible and of what `git take` runs, and a copy of it in a folder of the player's choice. It works with any game, as it knows nothing of one.

## Where

- From the repository: `logs/` at its top. Git ignores it.
- The packed Crucible: `logs/` beside the saves, in the player's `crucible` folder.
- A copy goes into a folder of its own for each computer and `logs/` (such as `MYPC-1a2b`) inside a second folder, such as a network drive: `uv run canticle logs X:\canticle-logs` sets it after a test write, `uv run canticle logs` shows it, `uv run canticle logs default` gives it up. The setting is one file in the player's own folder, so `git take` does not touch it.

A program writes on the computer first. A thread copies from there every few seconds. Nothing waits for it, but the end of a program gives it 1.5 seconds; what was not copied follows at the next start. Each `logs/` and each such folder keeps the last 50 starts or 200 MB, whichever is less. Only names that the program gave are ever removed.

## How to read one

The name says when, which process, which program (`install` is one run of the installer, `take` the one of `git take`) and which version: `20260102-183000-4711-crucible-1180-ab12cd3.log`. Each line is a date, a time, `INFO` or `ERROR`, what happened, and its values as `key=value`. A value with spaces is quoted, a long one is cut and says how long it was.

Start from the end: an `ERROR` line has the whole traceback below it. Then look upward.

| Line | Means |
|---|---|
| `start`, `system`, `folders`, `copies` | which program ran, where, and where its copies go |
| `out`, `err` | a line that `canticle` or `git take` printed |
| `menu`, `run`, `ran` | what was chosen in the menu, and a program that `canticle` ran, with its exit code |
| `differs from what we make` | the file of a mod that is not as it was installed |
| `door` | one call of the window: its arguments, its time, and what it refused |
| `save opened`, `save changed` | which save, and each change: pay, purchases, swaps |
| `roll` | everything that was rolled, with the seed |
| `battle goes out`, `scenario written` | what of the player's went into it, and the file with its SHA-256 |
| `report` | what the game wrote and how it was judged, once for each change |
| `battle paid` | the result and the rewards |
| `error in the page` | a fault of the screens themselves |
| `end`, `exit` | how it ended. Without `end` the program was killed |

A folder with the name of the log holds one folder for each battle, `battle-<number>`: `plan.json` (the roll and what was the player's), the scenario, `report-first.xsdat` and `report.xsdat` (what the game wrote first and last), and the save before and after. With these the battle can be made and judged again.
