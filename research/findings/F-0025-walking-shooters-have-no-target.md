# F-0025: Away from their base, the walking archers and skirmishers of the old AI had no target in 57 to 95% of the seconds in which an enemy soldier was within 5 tiles

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

Experiment 67, from recordings of map 2013 on 2026-12-17. Each cell is the share of seconds without a target, and all seconds with an enemy soldier close. Close is 5 tiles for archers and skirmishers, and 2 for the others. Home is within 27 tiles of the town centre.

| Match | Unit | Stands, home | Stands, away | Walks, home | Walks, away |
|---|---|---|---|---|---|
| `20261217-212531` | Archers | 2% of 115 s | 2% of 734 s | 38% of 42 s | 81% of 135 s |
| | Skirmishers | 9% of 171 s | 1% of 347 s | 75% of 230 s | 57% of 67 s |
| | Knights | 21% of 42 s | 17% of 70 s | 33% of 85 s | 57% of 245 s |
| | Militia | 0% of 9 s | 14% of 22 s | 51% of 35 s | 48% of 42 s |
| | Scouts | | | | 100% of 6 s |
| `20261217-223145` | Archers | | 6% of 345 s | | 75% of 427 s |
| | Skirmishers | 4% of 23 s | 2% of 214 s | 0% of 3 s | 64% of 84 s |
| | Shotel Warriors | | 3% of 36 s | | 37% of 294 s |
| `20261217-225255` | Archers | 7% of 27 s | 27% of 115 s | 81% of 16 s | 95% of 221 s |
| | Skirmishers | 14% of 173 s | 24% of 246 s | 91% of 184 s | 91% of 328 s |
| | Shotel Warriors | 0% of 2 s | 35% of 84 s | 60% of 5 s | 54% of 245 s |
| | Pikemen | 100% of 9 s | 32% of 95 s | 94% of 36 s | 60% of 89 s |

The claim leaves out:

- Knights, Militia and Scouts: they were on the stance that forbids attack ([F-0024](F-0024-aoe2control-swaps-two-stances.md)).
- Shotel Warriors and Pikemen: they fight hand to hand, so they were measured at 2 tiles, and their share is lower.
- Units at home: few seconds, and shares from 0 to 91%.

We calculated the table again from the recordings.

[Sorted here](../old-findings.md#experiments). SHA-256 of `map-2013.track.gz` in each match, in the same order: `3fed8f51b957f5493137ba10cabd288fe391eadb904bcf3fac62011735af8564`, `34d7e7d0b2a10c7bb716af1da88be5bda4e4b8bacbcf6bd65160a91fb4401193`, `c4f1fe3bb99f14ad6cb4bb4e142ab7e7286bfda08e21c5b2809caf89b8d3ae0e`.

## Limits

Not planned, one map and three matches. The recordings show that a unit moved, not why. The old page says that a move order stops units from hitting back. That was not measured: they may also have fled, or walked to a target that was just gone. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
