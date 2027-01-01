# 0060: A save lives through later versions

Status: superseded by 0065
Date: 2026-12-31

## Context

Until others had the program, a new version could set an old save aside and start anew. The owner now plays on a save of their own while the program changes, and branches built apart gave the save two forms under the numbers 2 and 3.

## Decision

- The joined program writes version 4 and reads 1, 2, 3 and 4. Versions 1 and 3 keep civilisations in an older form, which is converted on reading.
- What a save holds and the program does not know is kept, and written back where it stood (`melee/unknown.py`). A new field therefore needs no new version.
- A new version is numbered when the meaning of what is kept changes. It comes with a conversion from every version before, and a test on a save that the older code wrote (`tests/data/`).
- An export is refused when no import would take it.

## Consequences

A save of a later version is still not read by an older program. An import takes keys that the program does not know, within the limits on size, length and number that hold for all of it.
