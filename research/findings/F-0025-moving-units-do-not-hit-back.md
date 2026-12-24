# F-0025: Units that walk under a move order mostly have no target while an enemy is close, even when their stance allows attack

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

Experiment 67, from recordings of map 2013 on 2026-12-17. Share of the time without a target, with an enemy within 2 tiles (archers: 5), away from home:

| Match | Unit | Standing | Walking |
|---|---|---|---|
| `20261217-212531` | Archers | 2% of 734 s | 81% of 135 s |
| `20261217-223145` | Archers | 6% of 345 s | 75% of 427 s |
| `20261217-225255` | Archers | 27% of 115 s | 95% of 221 s |
| `20261217-225255` | Skirmishers | 24% of 246 s | 91% of 328 s |

We calculated the table again from the recordings, and it agrees.

[Sorted here](../old-findings.md#experiments). SHA-256 of `map-2013.track.gz` in each match, in the same order: `3fed8f51b957f5493137ba10cabd288fe391eadb904bcf3fac62011735af8564`, `34d7e7d0b2a10c7bb716af1da88be5bda4e4b8bacbcf6bd65160a91fb4401193`, `c4f1fe3bb99f14ad6cb4bb4e142ab7e7286bfda08e21c5b2809caf89b8d3ae0e`.

## Limits

Not planned, one map and three matches. That the order is the cause is an explanation: units that flee walk too. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
