# userfolder

The player's folder of the game, `Games/Age of Empires 2 DE/<a long number>`.

- **For:** AoE2 DE and Return of Rome, which share this folder.
- **Belongs here:** finding that folder, seeing whether the game runs, and clearing things out of the folder.
- **Does not belong here:** the installed game, and what one project puts into the folder.

## Clear the game

Close the game, and double-click [clear.cmd](clear.cmd) here. Or run `uv run --package userfolder userfolder` in the top folder. It lists what it found, and moves it only after you type `yes`.

| To | Type |
|---|---|
| clear all kinds | `clear.cmd` |
| clear some kinds | `clear.cmd scenarios campaigns datamods banks`, with any of these words |
| see what would happen | `clear.cmd --dry-run` |
| put back what the last run took out | `clear.cmd --put-back` |
| choose the user folder | `--profile NUMBER` |

| Kind | What it is |
|---|---|
| `scenarios` | the scenario files in `resources/_common/scenario`, also below `modes/` |
| `campaigns` | all in `resources/_common/campaign`, also below `modes/`, and local mods with a campaign |
| `datamods` | local mods with a `.dat` file or a `resources/_common/dat` folder |
| `banks` | every value that a campaign saved with the trigger "Store Key Value", also the choices of the official campaigns |

Nothing is deleted. All goes to `canticle-cleared/<date and time>/` in your folder, where the game reads nothing, with `moved.json`, which says where each thing was. `--put-back` takes the last run, and writes over nothing: what is in the way stays in the dated folder.

Never touched: saved games, recordings, hotkeys, xs and random map folders, subscribed mods (they are only named), links, and the installed game. A local mod with scenarios alone stays too.

## The campaign bank

The bank is not a file of its own. It stands in `profile/Player.nfp`, among settings and progress. The tool removes the saved values only, and keeps a copy of the whole file as `Player.nfp.before` in the dated folder. A file of another form is left alone. The form is described in [bank.py](src/userfolder/bank.py). That the game loads a file that we have packed again is not yet tried. When it does not, close the game and copy `Player.nfp.before` back over it. Steam Cloud or the game's server may bring old values back.
