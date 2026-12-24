# 0011: What uses AoE2ScenarioParser is one package under the GPL-3.0

Status: proposed
Date: 2026-12-25

## Context

We need to read and write scenario files of AoE2 DE. The library AoE2ScenarioParser does it, and keeps up with new versions of the file. Canticle is under the MIT licence.

The licence of the library is stated in two ways. The licence file in its repository, which is also inside the package, is the GPL-3.0. Its page on PyPI and the end of its README say MIT. We follow the licence file, because that is the safe reading.

The other ways were to ask the author first, to keep a second repository, or to write our own reader.

## Decision

The owner decided: everything that uses the library goes in one folder under the GPL-3.0, and the rest stays under MIT. The folder is `tools/scenarios/`.

- **What is GPL:** everything in that folder, also `records.json`. It holds names and default values of the library, and pages about it will be made from there.
- **Who may import it:** nobody else in this repository. Code that imports this package, and is shared together with it, falls under the GPL too. The same holds for code that imports the library itself.
- **What others do instead:** they start the command `scenarios`, or use the files it makes. A scenario file that it writes does not become GPL by that.
- **When a project has to import it:** a new record puts that project under the GPL too. The computer player in `ai/` never imports it.

This is our reading of the licence, and not legal advice.

The library is fixed to version 0.9.9. The package reaches into parts of it that are not meant for others, so a new version needs its tests and the records made again.

## Consequences

- The rest of the repository can be used under MIT, also by people who do not want the GPL.
- A mission port that builds scenarios with Python code is GPL, or gives its data to the command.
- No check guards who imports the package. A reviewer does.
- If the author says that MIT holds, a new record can lift the limit.
