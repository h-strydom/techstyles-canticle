# Crucible

A game mode for Age of Empires II: Definitive Edition: an app makes a battle, the game plays it, and the app reads who won.

**Status:** the first step only, which proves the way to the game and back. One window with a button, one small land map, Britons against Franks and the computer player that the game gives them. It was not yet seen in the game or on Windows.

- **Supports:** AoE2 DE ([LAY-8](../../standards/layout.md#lay-8)).
- **Belongs here:** the rules of Crucible, its maps and its screens. Rules of the game stand in the core, never in a screen: today `page.py` only shows what `session.py` says.
- **May use:** `tools/`. Not another project.

Why it is built this way: [decision 0022](../../standards/decisions/0022-crucible-is-one-packed-python-program.md).

## Play a battle

1. `uv run crucible`, or start the packed file.
2. Press Play. The scenario `canticle-crucible` is now in the folder of the player who played last. Another folder: `--profile FOLDER`.
3. In the game: Single Player, Scenario, choose `canticle-crucible`, start.
4. Keep the window open. It shows the result.

**Short test battle** is for trying the way there and back: you get five Militia, and the enemy does nothing and owns one house close to you.

## What counts

The script in the scenario writes `profile/canticle-crucible.xsdat` in each game second. It holds the number of the battle, who is still in the game, and the winner as the game names it ([F-0019](../../research/findings/F-0019-script-can-read-the-winner.md), [F-0030](../../research/findings/F-0030-script-names-player-2-as-winner.md)).

| What happens | What the app says |
|---|---|
| The match ends and the game names you | Won |
| The match ends and the game names the enemy, also because you resigned | Lost |
| The match ends and the game names nobody | No result |
| You quit to the menu, the game or the PC crashes, or power fails | Still "in battle". Nothing counts, and Play makes a new battle |
| No file, a file of another battle, or a half written one | Waiting. Nothing counts |

So a loss is only ever a loss that the game itself reported. The first result of a battle stays, also after "Restart" in the game. The app keeps nothing on disk yet: when you close it during a battle, that battle counts as nothing.

## Make the one file for Windows

A Windows program is made on Windows. You need [uv](https://docs.astral.sh/uv/) and this repository on a local disk ([F-0001](../../research/findings/F-0001-checks-fail-on-a-windows-network-drive.md)). In its top folder:

```
uv run --package crucible --group build crucible-pack
```

It writes `projects\crucible\dist\Crucible.exe` with PyInstaller, starts it twice without a window to try it, and prints the time of each start, the size and the SHA-256. The window of the packed file needs the WebView2 runtime, which Windows 10 and 11 normally have.

On Linux the same command makes a file that passes the same self-test. Its window needs a web view of the system, so only Windows is meant.

## Libraries

| Library | For | Licence |
|---|---|---|
| [AoE2ScenarioParser](https://github.com/KSneijders/AoE2ScenarioParser) 0.9.9 | Writes the scenario | GPL-3.0 ([decision 0011](../../standards/decisions/0011-the-scenario-parser-is-gpl.md)) |
| [pywebview](https://pywebview.flowrl.com/) 6.2.1 | The window | BSD-3-Clause |
| pythonnet, clr_loader, bottle, proxy_tools | Come with pywebview | MIT |
| [PyInstaller](https://pyinstaller.org/) 6.22.3 | Packs the file. Only for building | GPL-2.0 or later, with an exception that lets the packed program have any licence. Its hooks are partly Apache-2.0 |
