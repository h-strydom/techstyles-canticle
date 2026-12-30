# userfolder

The player's folder of the game, `Games/Age of Empires 2 DE/<a long number>`.

- **For:** AoE2 DE and Return of Rome, which share this folder.
- **Belongs here:** finding that folder, seeing whether the game runs, and clearing things out of the folder.
- **Does not belong here:** the installed game, and what one project puts into the folder.

## Clear the game

Close the game, and run `uv run --package canticle canticle clear` in the top folder, or choose it in the menu of [canticle](../../cli/README.md). It lists what it found, and moves it only after you type `yes`.

| To | Type |
|---|---|
| clear all kinds | `uv run --package canticle canticle clear` |
| clear some kinds | `uv run --package canticle canticle clear scenarios campaigns datamods banks`, with any of these words |
| see what would happen | `uv run --package canticle canticle clear --dry-run` |
| put back what the last run took out | `uv run --package canticle canticle put-back` |
| choose the user folder | `--profile NUMBER` |

| Kind | What it is |
|---|---|
| `scenarios` | the scenario files in `resources/_common/scenario`, also below `modes/` |
| `campaigns` | all in `resources/_common/campaign`, also below `modes/`, and local mods with a campaign |
| `datamods` | local mods with a `.dat` file or a `resources/_common/dat` folder |
| `banks` | the values that custom campaigns saved with the trigger "Store Key Value" |

Nothing is deleted. When `Player.nfp` changes while the question waits, nothing is done. All goes to `canticle-cleared/<date and time>/` in your folder, where the game reads nothing, with `moved.json`, which says where each thing was. `put-back` takes the last run that was not put back, brings all that it can, and writes over nothing. What cannot come back stays in the dated folder and is named. `put-back FOLDER`, with the name of a dated folder, tries that one again. Saved values are added to `Player.nfp` as it is then; the old copy of the file is never brought back.

Never touched: saved games, recordings, hotkeys, xs and random map folders, subscribed mods (they are only named), links, and the installed game. A local mod with scenarios alone stays too.

## The campaign bank

The saved choices of the game's own campaigns stay, and the list says how many. `uv run --package canticle canticle clear banks --official` takes them too. The file names only the campaign, so a campaign counts as custom only when a campaign file of its name is in your folder or its mods, also one that was cleared before. Values of a campaign that is found nowhere stay as well, and are named: `--unknown` takes them.

The bank is not a file of its own. It stands in `profile/Player.nfp`, among settings and progress. The tool removes the saved values only, and keeps a copy of the whole file as `Player.nfp.before` in the dated folder. A file of another form is left alone. The form is described in [bank.py](src/userfolder/bank.py). That the game loads a file that we have packed again is not yet tried. When it does not, close the game and copy `Player.nfp.before` back over it. Steam Cloud or the game's server may bring old values back.
