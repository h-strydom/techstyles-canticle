# 0024: Crucible's window, its packing, and when a result counts

Status: accepted
Date: 2026-12-28

## Context

This replaces [decision 0022](0022-crucible-is-one-packed-python-program.md). A review showed that the winner which the game names is the leader until somebody has won, so it cannot decide a result alone.

Crucible begins as `projects/crucible`. The owner approved a plan with a core in Python, screens in React in the web view of Windows, and one file to start. A new package and new outside libraries need a record ([DEC-1](../decisions.md#dec-1)). Its first step has to prove the way to the game and back, also from a packed file.

For the window we looked at:

- **pywebview:** a few lines of Python open the system's web view, and the page calls Python directly. No server, no port.
- **A local server and the browser:** nothing new to install, but no window of its own, a port that a firewall may ask about, and a process that stays when the tab is closed.
- **Tkinter:** comes with Python, but cannot show the screens that are planned.
- **A shell in Tauri that starts the core:** needs Rust and a second program. It stays the way out if the packed file starts too slowly.

For the one file: **PyInstaller** needs no compiler. **Nuitka** translates to C, needs a C compiler, and is under the AGPL-3.0 today. Antivirus programs may flag its files less often, which we have not measured.

## Decision

- `projects/crucible` uses `tools/scenarios` and AoE2ScenarioParser to write scenarios, as [decision 0012](0012-canticle-is-gpl.md) allows.
- The window is pywebview 6.2.1 (BSD-3-Clause).
- The file is made with PyInstaller 6.22.3 (GPL-2.0 or later, with its exception for packed programs), in a dependency group that only building needs. It is one file without UPX, made on Windows by the command `crucible-pack`.
- The game reports through a script in the scenario that writes a small file in the player's profile folder. A result counts only when the match ended, the game holds exactly one player as defeated, and it names the other as the winner.
- The first page is text inside Python: when it was written, no check read interface files. It goes away with the React screens.

## Consequences

- The packed file holds Python and unpacks itself at each start. How long that takes on Windows, and what the antivirus says, has to be seen there.
- PyInstaller does not see what is imported by a name in a string. The self-test of the packed file has to load it.
- The rules for interfaces do not read the page as text. It must stay this small.
- Finding the player's folder now exists here and in `ror-missions`. A third user moves it to `tools/`, or sooner when one of the two has to change.
