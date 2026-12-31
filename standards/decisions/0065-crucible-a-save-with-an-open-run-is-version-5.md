# 0065: A save lives through later versions, and one with an open run is version 5

Status: accepted
Date: 2026-12-31

## Context

[Decision 0060](0060-crucible-a-save-lives-through-later-versions.md) had the joined program write version 4. Runs came after it. An older build keeps a run that it does not understand, but cannot play it, and called such a save damaged. Without a run, the older build reads the save.

## Decision

- The program writes version 4 while no run is open, and 5 while one is. It reads 1, 2, 3, 4 and 5. Versions 1 and 3 keep civilisations in an older form, which is converted on reading. 5 has the form of 4.
- What a save holds and the program does not know is kept, and written back where it stood (`melee/unknown.py`). A new field therefore needs no new version.
- A new version is numbered when the meaning of what is kept changes. It comes with a conversion from every version before, and a test on a save that the older code wrote (`tests/data/`).
- An export is refused when no import would take it.

## Consequences

A build of version 4 says of a save with an open run that a newer Crucible made it, and leaves the file as it is. A save of a later version is still not read by an older program. An import takes keys that the program does not know, within the limits on size, length and number that hold for all of it.
