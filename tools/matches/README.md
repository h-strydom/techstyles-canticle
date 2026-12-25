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
| `uv run matches records FILE` | Prints what the script of a test recorded, from the stored file `...-state.xsdat`: one line of JSON for each record |
| `uv run matches install` | Puts our map into the game, so that it can be chosen by hand for the first references |
| `uv run matches learn NAME...` | Stores parts of the screen that the game shows now, as references |

Only one runs at a time, and a second one is refused. The exit code is 0 when the batch is done, 2 when a person has to look, 3 when the time was over, and 130 after a stop by hand. The game stays on at the end.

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
| `map` | A random map of the game, or the path of an `.rms` file of ours. Our script goes in front of it |
| `scripts` | Only for [a test of our own](#a-test-of-our-own): the paths of its `.xs` files, in their order |
| `state_each_second` | Only for such a test: `false` when its script begins the file again |
| `most_computer_orders` | How many orders of the computer players to units a match may have, such as 0. With more of them, the match does not count, and no batch of the experiment is played any more. Without a whole recording to count them in, it does not count and is played again |
| `ai` | The name as the game lists it. Our own AI also needs `folder`, such as `ai/player`, and is copied as it is committed. Files that have left it are removed from the game, and files of somebody else are never replaced. An AI of somebody else needs `version`, and has to be installed already. The runner uses only its name ([OPP-2](../../standards/opponents.md#opp-2)) |
| `civilization` | One from the list in `plan.py` |
| `difficulty` | One for both players. The game has no other |
| `speed` | 2, 4 or 8 |
| `time_limit` | Game seconds, at most 6000. The game lets the script write only [1 MiB](../../research/findings/F-0029-a-script-writes-one-mebibyte.md) |

All other settings are the standard ones. The runner compares them with the references before each start.

## A test of our own

A test of one skill in a small place, instead of a whole match. The batch then names a map and scripts of ours, with their paths from the top of the repository:

```json
{
  "map": "tools/matches/maps/flat.rms",
  "scripts": ["research/experiments/EXP-YYYYMMDD-NN-slug/test.xs"]
}
```

The files are taken from the commit of the batch, and the runner refuses to start when one changed after it. The line of the match has their hashes under `own_files`. So none of them may include another file, not even one of the game. A scenario of the editor cannot be played, only a map.

- **The map:** [flat.rms](maps/flat.rms) is flat grass of 120 by 120 tiles with one town centre for each player, at 7, 7 and at 113, 7. A script puts everything else on it.
- **The players:** `CanticleIdle` in [ai/idle](../../ai/idle) has no rule that does anything. **Its units still get orders:** the computer player gives [attack orders of its own](../../research/findings/F-0041-a-computer-player-orders-units-of-a-test.md) when they fight, about one for each soldier in a fight. A test that must have only the orders of its script cannot rely on it yet. The runner needs its picture once: run the batch until it stops for it, choose `CanticleIdle` for the first player, and call `uv run matches learn ai-1=CanticleIdle`.
- **The scripts** follow after ours in one file. So they can use its functions, have no `main`, and need names of their own. A rule with `highFrequency` runs as often as the game allows.
- **Records:** `openRecord("fight")`, then any number of `recordInt`, `recordFloat`, `recordText` and `recordPlace`, then `closeRecord()`. `recordFloats(n)` is shorter for many numbers: it wants `n` calls of `xsWriteFloat` after it. The time in the game is added. They go into the file with the state, and are stored and hashed with it.
- **Squads:** [rooms.xs](scripts/rooms.xs) makes, orders, measures and removes them. Name it before the script of the test.
- **Playing back:** a script that decides something by `xsGetMapSeed()` can go [out of sync](../../research/findings/F-0039-the-map-seed-reads-zero-in-a-playback.md) when its recording is played back. Use another source of change, such as the number of the fight. Keep the file of the script with the recording, because [the move orders of a script](../../research/findings/F-0040-move-orders-of-a-script-are-not-recorded.md) are not in a recording.
- **More than 1 MiB:** `restartFile()` begins the file again and writes what the runner needs to follow the match. All records before it are gone, and so is the state of each second. The batch says that with `"state_each_second": false`, and the line of each match repeats it. A test that does it without saying so gets a note. Results that the script keeps in its memory have to be written a few seconds before `time_limit`, because the match ends there.

When a script has a mistake, the game runs the match without any script, and shows a message with the line. That line counts from the top of `canticle-match.xs` as it was installed, with our script first. The runner notices after two and a half minutes, stores a picture of the message with the match (`...-message.png`), and stops with `unreadable`. Close the message and leave the match before the next batch.

## What it stores

One line for each match goes into `matches-YYYYMMDD.jsonl` beside the plan, in the [form](../../standards/templates/match.schema.json) of all matches. The raw files stay outside git: the file of our script, the recording, and pictures of the last two pages. `computer_orders` in the line is the number of [orders that the computer players gave to units](../../research/findings/F-0041-a-computer-player-orders-units-of-a-test.md), counted in the recording.

The script writes resources, age, population and kills of both players in each game second, all other values every ten seconds and at the end, and a list of the units every minute. [canticle-match.xs](src/matches/installed/canticle-match.xs) shows the order.

| `ended` | `result` | When |
|---|---|---|
| `win` | 1 or 2 | The script names the winner, the page or the recording names the same one, and none of them another. The recording says something only when a player resigned |
| `time limit` | `draw` | The limit came first. The script names a winner only to end the match, and that never counts as a win |
| `sources disagree` | `void` | Two of the three name different winners, or only the script names one |
| `computer orders` | `void` | The computer players gave more orders to units than `most_computer_orders` allows. The batch stops at once, and so does every other one of the experiment |
| `hang` | `void` | The window was black or gone, or no game second passed for 90 seconds |
| `left` | `void` | The game went back to its menus without an end |
| `incomplete` | `void` | The match ended, and the file of our script does not show it |
| `wrong settings` | `void` | Other civilisations, another difficulty, another limit or another map or script played. The batch stops at once |
| `unreadable` | `void` | A file has a form that we do not know, such as after an update of the game, or no script ran at all. The batch stops at once |

A void match is played again. The batch stops at the third one. After a hang the runner restarts the game, at most twice for a batch. The game also hangs sometimes when it starts, behind a black window, and that counts too. When the computer of the game is frozen, it waits, and notes it.

It looks at the screen before each click and each key. On one that it does not expect, or when another window is active, it does nothing. A screen without a name gets five seconds, because sparks can cover it. Then it stores a picture, says where, and stops. The same command goes on after a person has looked. Two things are checked only afterwards:

- After a search for a map or a civilisation, it clicks the first result at its fixed place. The civilisations and the difficulty are then read from the file of the script. A short hash in it shows that the map and the scripts are the installed ones. A wrong map shows on the page with the settings.
- After the keys for the speed, it reads the speed back from the file and corrects it once. When the match still runs at another speed, the line has a note.

When a page stays although its button was clicked, the game counts as frozen, and is restarted after the files are stored.

A stopped runner goes on at the next call, also in the middle of storing. The first picture of a page stays.

**To drop a stuck match**, leave it in the game, back to the main menu, and start the same command. It stores the match as `left` and goes on. When its batch is not there any more, remove `running.json` in the folder `store`. The raw files stay.

The script, the recording and the page are three outputs of one game. Comparing them finds a mistake of ours, not one of the game.

The seed can be read but not chosen. So a match can be repeated with the same settings, but not on the same map.

[Decision 0013](../../standards/decisions/0013-matches-are-played-through-the-screen.md) says that the screens never vary. That is too strong. Sparks fly over some of them, and the table of the last page moves with the length of the names. So the runner allows small differences, and searches a row for the crown.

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

Then make the references once, by hand. `run` needs all of them, and stops with the name of the first one that is missing.

1. Start the game, and run `uv run matches install`. Now the game lists our map as `canticle-match`, under the custom maps.
2. Bring up `menu`, `single-player`, `lobby`, `location` and `civilization`, and run `learn` with each name while its screen is there. The names stand in [screens.json](src/matches/screens.json).
3. On the page with the settings (`lobby`), choose our map, 2 players and all settings as they should always be. Then learn `our-map` and all names that begin with `standard-`.
4. For each AI and each difficulty that you will use, choose it there and learn the field with its text: `uv run matches learn "ai-1=AI (HD version)" "difficulty=Extreme"`.
5. Start a match, and learn `match` while it runs, `ended` on the page that names the winner, and `statistics` on the last one.

Look at each picture that it makes. The runner believes them.
