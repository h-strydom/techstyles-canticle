# Crucible

A game mode for Age of Empires II: Definitive Edition: an app makes a battle, the game plays it, and the app reads who won.

**Status:** the first step only, which proves the way to the game and back. One window with a button, a small Arabia, Britons against Franks and the computer player that the game gives them. It was not yet seen in the game or on Windows.

- **Supports:** AoE2 DE ([LAY-8](../../standards/layout.md#lay-8)).
- **Belongs here:** the rules of Crucible, its maps and its screens. Rules of the game stand in the core, never in a screen: today `page.py` only shows what `session.py` says.
- **May use:** `tools/`. Not another project.

Why it is built this way: [decision 0024](../../standards/decisions/0024-crucible-window-packing-and-results.md).

## Maps

Crucible writes its own maps, in `src/crucible/maps/`. There are three kinds for 2 to 8 players: Arabia, Golden Pit and Black Forest. The battle of today uses Arabia with its usual dials for two players; the other kinds, more players and the dials are not yet reached from the window.

An archetype is data ([`archetypes.py`](src/crucible/maps/archetypes.py)):

```python
GOLDEN_PIT = Archetype(
    "Golden Pit",
    (MIDDLE, START, MINES, FOOD, PREY, PONDS),
    woodlines=3,
    forests=3,
    rim=5,
    pit=0.15,
)
```

A map is asked for with `make(Spec(seed, "golden-pit", teams=(1, 1, 2, 2), dials={"middle": "wood"}))`. The same request gives the same map. The dials and the words on the card are in [`dials.py`](src/crucible/maps/dials.py); what stands around a start, with the sources of the numbers, is in [`start.py`](src/crucible/maps/start.py).

Every map passes [`check.py`](src/crucible/maps/check.py) before it is offered. A try that fails is followed by another one from the same seed, up to 20; after that the seed gives no map, and another seed has to be rolled.

To look at many maps at once, seen from above: `uv run python -m crucible.maps maps.png`. `--kind`, `--players`, `--count`, `--seed` and `--dial name=value` choose what is drawn.

**Not yet seen in the game:** which gate object lies along which axis, how walls placed by a scenario are drawn, the heights, the ponds and the small things lying about.

## Play a battle

1. `uv run crucible`, or start the packed file.
2. Press Play. The scenario `canticle-crucible` is now in the folder of the player who played last. Another folder: `--profile FOLDER`.
3. In the game: Single Player, Scenario, choose `canticle-crucible`, start.
4. Keep the window open. It shows the result.

**Short test battle** is for trying the way there and back: you get ten Militia, and the enemy does nothing and owns a Barracks and a Villager close to you. A player with only Houses would be defeated at once ([F-0016](../../research/findings/F-0016-houses-and-walls-do-not-keep-a-player.md)).

## What counts

The script in the scenario writes `profile/canticle-crucible.xsdat` in each game second. It holds the number of the battle, who is still in the game, the winner as the game names it, and for each player whether the game's condition "player defeated" holds. The winner alone never decides: until somebody has won, the game names who leads by score.

| What the report shows | What the app says |
|---|---|
| Ended, the enemy is defeated and you are not, the game names you | Won |
| Ended, you are defeated and the enemy is not, the game names the enemy | Lost |
| Ended in any other way: nobody or both defeated, another winner named, or over before it was seen running | No result |
| Running, and then nothing more | Still "in battle". Nothing counts, and Play makes a new battle |
| No file, a file of another battle, or a half written one | Waiting. Nothing counts |

The app reads it this way in its tests. **None of it was yet seen in the game.** Above all, not yet seen is what the game reports when you quit a match: whether the script runs once more, and whether it then holds somebody as defeated. A quit cannot read as a win as long as the enemy is not defeated. It reads as a loss only if the game itself then holds you as defeated and names the enemy. It is also not seen whether the triggers run before the script's last tick. If they do not, a real win or loss shows as "No result", with what the game said.

The first win or loss of a battle stays, also after "Restart" in the game. The app keeps nothing on disk yet: when you close it during a battle, that battle counts as nothing.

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
| [Pillow](https://python-pillow.org/) 12 | Draws the pictures of maps | MIT-CMU |
| pythonnet, clr_loader, bottle, proxy_tools | Come with pywebview | MIT |
| [PyInstaller](https://pyinstaller.org/) 6.22.3 | Packs the file. Only for building | GPL-2.0 or later, with an exception that lets the packed program have any licence. Its hooks are partly Apache-2.0 |
