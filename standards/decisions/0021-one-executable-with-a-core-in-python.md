# 0021: Crucible is one executable with a core in Python

Status: accepted
Date: 2026-12-28

## Context

The owner wants Crucible as one file that somebody can take from GitHub and run, or build. The core rolls battles, makes maps, writes the scenario, reads the result and keeps the save. It was open which language that core has: Rust or Python.

- **Rust**, with the screens in Tauri. It gives a smaller file that starts fast. No Rust library writes scenarios of the current version of the game. A test filled a template from Rust, so it can be done, but it is a second scenario writer of our own, to be repaired after each change of the format by the game.
- **Python**, packed into one file.

## Decision

A core in Python, with screens in React and TypeScript in the web view of Windows, in one Windows executable.

- The library for scenarios is in Python: AoE2ScenarioParser, behind [tools/scenarios](../../tools/scenarios/README.md).
- The code of the missions for free ground, ways between places, the technology tree and scripts of computer players is reused, not written again.
- Nothing in Crucible needs the speed of Rust.

## Consequences

- The file is larger than one from Rust and starts slower, because it unpacks Python first.
- Antivirus programs flag packed Python files more often.
- The first piece of work therefore packs one file and measures both. If that disappoints, a small shell in another language can start the same core, and the screens stay as they are.
- A download without a paid signature brings a warning from Windows. That is settled before the program is shared.
- The screens and the core are two languages, with one typed door between them ([UI-6](../react.md#ui-6)).
- The core imports the scenario library, so it is under the GPL-3.0 ([decision 0012](0012-canticle-is-gpl.md)).
