# matches

Plays batches of matches between two computer players, without a person. For each match it stores who won, and what both sides had in each game second.

- **Supports:** AoE2 DE, in a window of 1920 by 1080 with the English texts. Not Return of Rome.
- **Belongs here:** starting, following and recording matches.
- **Does not belong here:** statistics over matches, and how an AI thinks.

Why it works like this: [decision 0013](../../standards/decisions/0013-matches-are-played-through-the-screen.md).

## Use

| Command | What it does |
|---|---|
| `uv run matches run BATCH` | Plays the batch, or goes on where it stopped |
| `uv run matches run BATCH --minutes 90` | Stops after this time. A match that runs goes on in the game, and the same command picks it up |
| `uv run matches learn NAME...` | Stores parts of the screen that the game shows now, as references |

The exit code is 0 when the batch is done, 2 when a person has to look, 3 when the time was over, and 130 after a stop by hand. The game stays on at the end.

## A batch

A JSON file in the folder of an experiment, committed together with a complete `plan.md` or after it. Without that the runner refuses to start ([RUN-2](../../standards/experiments.md#run-2)). The runner itself has to be committed too.

```json
{
  "matches": 4,
  "map": "Arabia",
  "players": [
    { "ai": "AI", "civilization": "Britons" },
    { "ai": "AI (HD version)", "civilization": "Mongols" }
  ],
  "difficulty": "Extreme",
  "speed": 8,
  "time_limit": 5400
}
```

| Name | What it can be |
|---|---|
| `map` | A random map of the game. Our script goes in front of it |
| `ai` | The name as the game lists it. Our own AI also needs `folder`, such as `ai/player`, and is copied as it is committed. An AI of somebody else needs `version`, and has to be installed already. The runner uses only its name ([OPP-2](../../standards/opponents.md#opp-2)) |
| `civilization` | One from the list in `plan.py` |
| `difficulty` | One for both players. The game has no other |
| `speed` | 2, 4 or 8 |
| `time_limit` | Game seconds, at most 6000. The game lets the script write only [1 MiB](../../research/findings/F-0029-a-script-writes-one-mebibyte.md) |

All other settings are the standard ones. The runner compares them with the references before each start.

## What it stores

One line for each match goes into `matches-YYYYMMDD.jsonl` beside the plan, in the [form](../../standards/templates/match.schema.json) of all matches. The raw files stay outside git: the file of our script, the recording, and pictures of the last two pages.

The script writes resources, age, population and kills of both players in each game second, all other values every ten seconds and at the end, and a list of the units every minute. [canticle-match.xs](src/matches/installed/canticle-match.xs) shows the order.

| `ended` | `result` | When |
|---|---|---|
| `win` | 1 or 2 | The script and the page of the game name the same winner, and so does the recording when a player resigned |
| `time limit` | `draw` | The limit came first. The script names a winner only to end the match, and that never counts as a win |
| `sources disagree` | `void` | Two of the three name different winners, or only the script names one |
| `hang` | `void` | The window was black or gone, or no game second passed for 90 seconds |
| `left` | `void` | The game went back to its menus without an end |
| `incomplete` | `void` | The match ended, and the file of our script does not show it |
| `wrong settings` | `void` | Other civilisations, another difficulty or another limit played. The batch stops at once |

A void match is played again. The batch stops at the third one. After a hang the runner restarts the game, at most twice for a batch. The game also hangs sometimes when it starts, behind a black window, and that counts too. When the computer of the game is frozen, it waits, and notes it.

On a screen that it does not know, it clicks nothing. It stores a picture, says where, and stops. The same command goes on after a person has looked.

The script, the recording and the page are three outputs of one game. Comparing them finds a mistake of ours, not one of the game.

The seed can be read but not chosen. So a match can be repeated with the same settings, but not on the same map.

## Setting it up

The game runs on a Linux desktop with xdotool and ImageMagick. How to reach it stands in `~/.config/canticle/matches.json`, or in the file that `--settings` names:

| Name | What it is |
|---|---|
| `run` | A command, as a list of words. It gets a script for bash as one more word, and runs it on the desktop |
| `status` | A command that prints `running`, or `paused` while the desktop is frozen |
| `start`, `stop` | Commands for the desktop with the game |
| `window` | How the title of the window begins |
| `user_folder` | The game's folder for this user, with `savegame` in it, as `run` sees it |
| `program` | The game's program file, as `run` sees it |
| `store` | A folder on this computer for raw files and references |

Then make the references once. Set everything on the page with the settings as you want it, with our map chosen, bring each screen up, and run `learn` with its name from [screens.json](src/matches/screens.json). For a text in a list, use the field and the text: `uv run matches learn "ai-1=AI (HD version)"`. Look at each picture that it makes.
