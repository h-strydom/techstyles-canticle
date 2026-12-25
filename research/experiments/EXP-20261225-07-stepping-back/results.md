# EXP-20261225-07: Yes, eight archers that a script steps back between shots do 4.4 better against five men-at-arms than standing ones

- Status: accepted
- Outcome: pass
- Plan: 35091ffb52d9a8d46354d271819ef5042faeda6e
- Findings: [F-0037](../../findings/F-0037-stepping-back-helps-archers-against-men-at-arms.md)

## Result

Sixteen matches were played and sixteen count, with 80 fights each. At speed 2 the gain is **4.36, with a 95% range from 3.93 to 4.78**. At least 2 was needed, and a range without 0. The gain is men-at-arms killed minus archers lost, stepping back minus standing.

| | Speed 2, decides | Speed 8 |
|---|---|---|
| Gain and its 95% range | 4.36 (3.93 to 4.78) | 2.61 (2.15 to 3.07) |
| Killed minus lost, standing and stepping back | -2.23 and 2.12 | -1.13 and 1.48 |
| Fights won, of 320, standing and stepping back | 203 and 313 | 273 and 297 |
| Shots kept, mark 90% | 87%, missed | 85%, missed |
| First hit on an archer later by, mark 4 s | 6.1 s, reached | 4.5 s, reached |
| Squads at the end of a lane | 0 | 0 |
| Between two runs of the rule, middle | 34 | 128 to 136 |

- **The mark for kept shots was missed.** It was only there to tell a clumsy script from a useless skill when the gain is small. The gain is large, so it changes nothing. A script that loses fewer shots could gain more.
- **At speed 8 the gain is smaller**, by about 1.7. The archers that stand do better there, and those that step back worse. So a test of this skill at speed 8 gives another number than one at speed 2, though here the same answer.
- **Fights without an end:** some were stopped after 60 seconds with both sides alive, at speed 2 in 6 standing and 7 stepping back, at speed 8 in 5 and 23. They count for the gain, and as not won. Without them the gain is 4.47 (4.11 to 4.83) at speed 2, and 2.90 (2.51 to 3.28) at speed 8.
- **What the gain is made of:** at speed 2, 0.52 more men-at-arms killed and 3.83 more archers saved. At speed 8 it is 0.11 and 2.50.
- **Matches 3 and 8 at speed 2 have the same seed.** The runner cannot choose one, and the game gave the same number twice. No two of their fights are equal. Without match 8 the gain is 4.52 (4.29 to 4.74), and without match 3 it is 4.33 (3.83 to 4.84).

| Match | Won of 40, standing and stepping back | Standing | Stepping back | Gain | First hit, standing and stepping back |
|---|---|---|---|---|---|
| speed 2, match 1 | 25 and 39 | -2.4 | 2.3 | 4.7 | 3.9 and 10.1 s |
| speed 2, match 2 | 21 and 39 | -2.77 | 2.05 | 4.82 | 3.9 and 10.0 s |
| speed 2, match 3 | 25 and 39 | -2.27 | 2.25 | 4.52 | 3.9 and 10.0 s |
| speed 2, match 4 | 30 and 40 | -2.05 | 2.38 | 4.43 | 3.9 and 10.0 s |
| speed 2, match 5 | 24 and 39 | -2.33 | 2.0 | 4.33 | 3.9 and 10.1 s |
| speed 2, match 6 | 23 and 40 | -2.4 | 2.3 | 4.7 | 4.0 and 10.0 s |
| speed 2, match 7 | 28 and 40 | -1.85 | 2.27 | 4.12 | 3.9 and 12.0 s |
| speed 2, match 8 | 27 and 37 | -1.8 | 1.43 | 3.23 | 3.9 and 10.1 s |
| speed 8, match 1 | 28 and 35 | -1.77 | 1.3 | 3.07 | 3.9 and 8.5 s |
| speed 8, match 2 | 31 and 40 | -1.88 | 1.6 | 3.48 | 3.9 and 8.4 s |
| speed 8, match 3 | 36 and 39 | -0.93 | 1.95 | 2.88 | 3.9 and 8.5 s |
| speed 8, match 4 | 34 and 39 | -1.18 | 1.45 | 2.63 | 3.9 and 8.3 s |
| speed 8, match 5 | 35 and 35 | -0.97 | 1.5 | 2.47 | 3.9 and 8.5 s |
| speed 8, match 6 | 33 and 38 | -1.07 | 1.5 | 2.57 | 3.9 and 8.4 s |
| speed 8, match 7 | 37 and 37 | -0.62 | 1.3 | 1.92 | 3.9 and 8.4 s |
| speed 8, match 8 | 39 and 34 | -0.62 | 1.23 | 1.85 | 3.9 and 8.3 s |

An independent reviewer calculated all numbers again from the raw files on 2026-12-25, with a script of its own, and got the same.
