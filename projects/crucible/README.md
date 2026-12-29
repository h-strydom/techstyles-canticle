# Crucible

A game mode for Age of Empires II: Definitive Edition: an app makes a battle, the game plays it, and the app reads who won.

**Status:** the first step only, which proves the way to the game and back. One window with a button, a small Arabia, Britons against Franks and the computer player that the game gives them. It was not yet seen in the game or on Windows.

- **Supports:** AoE2 DE ([LAY-8](../../standards/layout.md#lay-8)).
- **Belongs here:** the rules of Crucible, its maps and its screens. Rules of the game stand in the core, never in a screen: today `page.py` only shows what `session.py` says.
- **May use:** `tools/`. Not another project.

The parts of the screens, in React, are in [screens/](screens/README.md). Today's window does not use them yet.

Why it is built this way: [decision 0024](../../standards/decisions/0024-crucible-window-packing-and-results.md).

## The rules of the Grand Melee

They are in `src/crucible/melee/`, without a screen. No battle can be played from them yet.

| What | How |
|---|---|
| Roll | Free, as often as wanted. The roll before can be brought back. From two to eight players, with one of three ways to take sides. The player may say how many play |
| Modifiers | A Global is for everyone, a Boon for you, a Curse for one enemy. Potential gives the enemies more points for Curses, one step at a time and without a limit |
| Worth | The difficulty's factor, times the points of the enemies and of hard Globals, made smaller by Boons, easy Globals and an ally. The strongest enemy counts in full, each further one more if they hold together and less if they also fight each other |
| Before the battle | One of five steps from Modest to Rich, and what raises and lowers it. No figure |
| Win | Glory, shards of the civilizations you beat, Crowns, a chance of an item. All grow with the worth. No time goes into it |
| Loss | Glory for how far you broke each enemy by your own doing. Nothing while that adds up to under a tenth of one enemy, so a resignation pays nothing. The pay rises faster than what was broken. A lost duel pays at most a fifth of its win, and while fewer than half fell any loss stays under half of a plain duel won on Moderate |
| Potential | A win on Moderate or above, at the highest step that is open, opens the next |
| Save | One file, put in place as a whole, and only one Crucible runs at a time. A result counts once, for the last load into the game and the battle as it was started. A file of another version is kept aside, and the player is told |

The numbers are in `melee/data/prices.json` and are guesses. `melee/data/pool.json` holds what a player is offered: nothing yet, because no enemy and no modifier has a written match that shows it. To see what the rules do with made-up data:

```
uv run python -m crucible.melee projects/crucible/tests/data/melee_pool.json
```

`--potential 5` shows a higher step of the ladder.

To settle from played matches: many weak enemies on Easiest pay a lot. One against seven there pays about as much as one against two on Hard.

### Left for the battle

- Task of #4296: the measure of how far each enemy was broken, from 0 to 1: the worth of his units and buildings that you destroyed, against all he had. XS can count it in the game. A fallen enemy is 1. What enemies destroyed of each other does not count. The report carries it, one number for each enemy, into `Result.broken`.
- The report carries the mark of the load (`Save.mark`), which `progress.start` draws anew each time.
- Proofs in the packed file, proposed and not built: `crucible-pack` checks every proof against the result files, as `offered` does now, and writes what passed into one data file that the packed program reads. The program then needs no result files, and packing fails if a proof no longer holds.

## Mixing a civilization

The rules are in `src/crucible/mixing/`, without a screen. Why a base piece is taken away as it is: [decision 0033](../../standards/decisions/0033-crucible-taking-a-piece-away-and-what-stays-open.md).

| What | How |
|---|---|
| A mix | One of the 56 civilizations. Each of its own pieces is a slot, and a piece of the same kind of another civilization can stand there. Several mixes are kept, one is in use |
| Owned | What was bought stays, for every mix. Putting an owned piece in and putting the own one back are free |
| Offer | Three cards, one of them an improvement when there is one. It stays, also after a restart, until a card is taken or it is paid to be dealt anew |
| Paying | A won battle earns one swap, which takes any card. Without one a card costs Glory, and shards of its civilization pay a part |
| Refused | A slot whose own piece cannot be taken away, the team bonus, a second copy, and a piece that gives this civilization nothing |
| Before a swap | The card of what is lost, the card of what is won, and what adds up or is then left without use |
| Unique technology | Of another civilization, it comes free and by itself in the age that its card names |
| Battle | `gifts.gifts` gives what `give.scenario.add` takes: first the taking away, then the new pieces |

Only what a match has shown is offered, so today nothing can be mixed. The numbers are in `mixing/data/prices.json` and are guesses.

**Not handled:**

- Who lacks a thing that most civilizations have, such as Knights, is not in our data. A bonus for it is not refused.
- What is bought out stays bought out. Glory, shards and swaps then only pile up.
- Discounts of several pieces multiply. With all that the script can give, a unit can cost a sixth of its price.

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

## The test bench

Only a piece that a match has shown is offered (rule 6 of the plan). The bench writes small matches, reads what the game reported, and writes the proofs. Why it is built this way: [decision 0030](../../standards/decisions/0030-crucible-test-bench-and-proofs.md). **It was not yet run in the game.**

```
uv run python -m crucible.bench make --out FOLDER [britons/shepherds:normal ...]
uv run python -m crucible.bench read FOLDER/canticle-bench-1.plan.json PROFILE/canticle-bench-1.xsdat --game 101.103.57257
```

`make` without pieces takes every version. It names what it cannot try, also in `not-measurable.txt`. `--expect-wrong KEY:VERSION` expects a wrong value on purpose, to see that the bench can say no.

To play a match: copy the scenario into `resources/_common/scenario` of the player's folder, start it in Single Player, wait until the chat says that the bench is done (about half a minute of game time, a watching match about a minute and a half), and leave. The result is `profile/<name of the scenario>.xsdat`. `--game` is the version of the program that played it, and has to be the one in `src/crucible/civs/data/game.json`. A proof offers nothing once that version, the effects, their targets or the script that gives them change. The version is raised by hand and is never read from a player's machine while he plays. A player whose game is newer is not looked at yet. `--probe UNIT:ATTRIBUTE:CLASS` reads a number in match 1 without any piece.

| Verdict | Meaning |
|---|---|
| proven | Every number was read, before and after and in each age, and is what the effect says |
| wrong | A number was read and is another one. No proof, and an older one is taken away |
| not measurable | Nothing gives the effect yet, a reading is missing, nothing would change, or an attack or armour reads below 0 without the piece |

Each reading is compared with a second player of the same civilization who gets nothing.

`KEY:removed` takes a piece from the civilization that has it by itself, in a match of that civilization, and `--removals` does so for all. To learn first whether the three ways work:

```
uv run python -m crucible.bench make --out FOLDER britons/shepherds:removed britons/longbowman:removed britons/yeomen:removed
```

`read` writes what it saw to `proofs/` and each proof to `src/crucible/civs/data/proofs/`. Commit both. A test refuses a proof that its record does not bear out.

What a proof does not show: that villagers gather faster when a work rate is higher, that allies get a team effect, or what a unit does in a fight.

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

The first win or loss of a battle stays, also after "Restart" in the game. The app keeps no battle on disk yet: when you close it during a battle, that battle counts as nothing.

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
