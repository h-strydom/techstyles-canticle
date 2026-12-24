# F-0003: Saved games of a Return of Rome campaign do not load when its scenarios carry the data sets of AoE2 instead of the list [11]

- Status: proposed
- Confidence: very-low
- Game: return-of-rome 101.103.57257

## Evidence

Tested on 2026-11-08. The game said "Package has no dependencies, can't determine data set". With the data set list `[11]` in the file header, as the editor of Return of Rome writes it, the saved games loaded.

Source: fact 155 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#triggers).

## Limits

One campaign. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
