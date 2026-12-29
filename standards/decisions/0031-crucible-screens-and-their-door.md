# 0031: How Crucible's screens are built and reach the core

Status: accepted
Date: 2026-12-29

## Context

The first screens in React take the place of the page inside Python ([decision 0024](0024-crucible-window-packing-and-results.md)). The core is in Python, and rules stay there ([UI-6](../react.md#ui-6)). Three things had to be settled: how the built page gets into the window and the packed file, how both sides keep to the same types, and how the whole way is tested when a second person has only git and uv.

For the types we looked at a schema library on both sides, at types written twice, and at making the TypeScript from the Python dataclasses. A library adds a dependency on each side, and two hand-written copies drift.

## Decision

- `uv run pages` builds the page of each program into `src/<name>/dist/` of its project, which git ignores. It stands with the checks, as `uv run catalogue` does, because they know how to get Node.js safely. `uv run crucible` and `crucible-pack` run it first, so no old page is shown or packed.
- The window opens the built file. pywebview serves it from a port on this computer only, which scripts of type module need.
- `screen/values.py` holds what passes to the page. `screens/src/values.ts` is made from it, with a check for each value that arrives. A test fails while the two differ. The page sends only numbers and a few fixed words.
- The test of the whole way renders the screens in happy-dom and lets them talk to the real core, which runs as a second process. It draws nothing. How a screen looks is judged by eye.
- `crucible --sample POOL` plays with made-up data: a made-up result takes the game's place, and the save is another file.

## Consequences

- A change of a value of the screen needs `uv run python -m crucible.screen.typescript`.
- A run from the repository needs Node.js packages, which uv brings at the first use.
- The window now holds a local web server. Whether Windows or its firewall says something about it has to be seen there.
- Layout faults are not caught by a test. A browser test would need a downloaded browser.
