# 0027: The shared parts, built and tested with Vite and happy-dom

Status: accepted
Date: 2026-12-29

## Context

[Decision 0023](0023-typescript-with-react.md) opened TypeScript and left three things to the first screens: web pages, the program that builds them, and tests that press a button. The picked screens of Crucible need one set of parts and a catalogue of it ([UI-2](../react.md#ui-2)). A second person needs only git and uv.

## Decision

`tools/interface` is a new package with the parts, the named colours and sizes, and the catalogue.

| Program | Licence | For |
|---|---|---|
| [Vite](https://vite.dev/) | MIT | Builds a page and serves the catalogue. It was installed already, under Vitest. It takes no settings file |
| [happy-dom](https://github.com/capricorn86/happy-dom) | MIT | A page in memory, in which the tests press the parts |
| [Pillow](https://python-pillow.github.io/) | MIT-CMU | Shrinks the pictures of the game |

The catalogue is a page of our own, with a check of our own that every part is in it.

Not taken:

- **Storybook.** It does more, with far more packages and settings.
- **jsdom.** It does the same as happy-dom with many more packages.
- **A real browser in the tests** (Playwright). It draws, and it is a download of hundreds of MB that uv does not bring. How a part looks is judged by a person in the catalogue.

Tooltips are placed with CSS anchor positioning, so no code measures the page and no length is set by hand. The web view of Windows has it ([decision 0021](0021-one-executable-with-a-core-in-python.md)).

## Consequences

- A test does not see the layout. A part that changes its size is found in the catalogue, not by a check.
- An older browser shows a tooltip in the wrong place.
- A new part costs an entry in the catalogue.
