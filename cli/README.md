# cli

The command `canticle`, one way into the parts of the repository ([decision 0043](../standards/decisions/0043-one-command-for-the-whole-repository.md)).

- **For:** AoE2 DE and Return of Rome.
- **Belongs here:** words, the menu and the short status. The work is done by what it calls.
- **Does not belong here:** installing, clearing or building. The commands for development keep their own.
- **May use:** `tools/` and `projects/`. Nothing imports from here.

## Use

You need [uv](https://docs.astral.sh/uv/). In the top folder, type `uv run --package canticle canticle`, or double-click [canticle.cmd](../canticle.cmd). It shows what is installed and opens a menu. Arrows move, Enter takes the marked line, Space ticks several, Esc or q goes back, Ctrl+C leaves. When a stop comes in the middle of a clear, `put-back` brings back what moved.

| To | Type after `uv run --package canticle canticle` |
|---|---|
| see what is installed | `status` |
| install campaigns | `install egypt yamato`, or `install --all` for all finished ones |
| take ours out again | `remove hittites`, or `remove --all` |
| [clear the game](../tools/userfolder/README.md#clear-the-game) | `clear`, or `clear scenarios banks` |
| undo the last clear | `put-back` |
| update, as `git take` does | `update` |
| set the copy up for development | `setup`, and `dev` lists the commands |

`--dry-run` changes nothing. `--game FOLDER` names the folder of the game when it is not found, and `--profile NUMBER` your user folder. A name may be a part of the title, with or without capitals, blanks and hyphens. It asks nothing, except before `clear` moves your files.

`uv run canticle` works too, and first installs the whole workspace, with all that development needs. The root has no package of its own, so uv cannot give that word less, unless `uv run check` asked for its own packages by name. So the longer form is the one for a player.

A new part that installs and removes is one entry in [registry.py](src/canticle/registry.py).
