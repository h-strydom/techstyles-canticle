# EXP-20261225-02: Yes, in both matches the script wrote every game second and named the player who won, and the recording and the page of the game agree

- Status: accepted
- Outcome: pass
- Plan: fe28c2dc9c1b9f72b89e282b59805c9c0085f7dc
- Findings: [F-0027](../../findings/F-0027-script-writes-each-second.md), [F-0028](../../findings/F-0028-play-again-keeps-the-seed.md)

## Result

Two matches started, two count, and two are complete and agree. With two matches there is no useful interval. This shows that the way works, not how often it fails. An independent reviewer read both files with a parser of their own on 2026-12-25 and confirmed the numbers. This text was corrected after that review.

| | Match 1 | Match 2 |
|---|---|---|
| State records | 2960, no second missing from 0 to 2958 | 3493, no second missing from 0 to 3491 |
| Winner by the script | 1 | 1 |
| Resignation in the recording | player 2 | player 2 |
| End in the file after the resignation | 0 ms (2958.376 s) | 0 ms (3491.512 s) |
| Winner on the page of the game | 1 | 1 |
| Killed, razed and the four resources, both players | equal, all 12 numbers | equal, all 12 numbers |
| `xsGetVictoryPlayer()` one record before the last | 1 | 1 |
| Time on the clock from the click to the end | 6 min 15 s | 7 min 23 s |
| File of the script, recording | 0.82 MB, 3.7 MB | 0.97 MB, 4.4 MB |

The file, the recording and the page are three outputs of one game, not independent sources. The recording names who resigned, not who won.

In both matches the winner was also the leader by score, and it was player 1. So only the trials before the plan tell winner and leader apart. In two of them, with a limit of 60 and of 900 seconds, the function gave 2 until the script declared player 1 the winner, and the last record gave 1. No match here was won by player 2.

What repeated, without a mark: the seed 272545604, and the state and the unit lists of both sides at second 0. The map itself was not compared. The first difference came at second 1. The lengths of the ticks differ earlier, from the third tick of the recordings on. That may be a lead to why matches differ, and it was not tested.

| Seconds | Match 1, players 1 and 2 | Match 2, players 1 and 2 |
|---|---|---|
| Feudal Age | 630, 637 | 606, 606 |
| Castle Age | 1530, 1574 | 1552, 1524 |
| Imperial Age | 2251, 2220 | 2408, 2517 |

The winner was the same, and the length differed by 533 s.

Apart from that, the unit lists were not compared with anything.

## Observations without a claim

- **The game can hang when it starts.** On 2026-12-25 it stood still twice, behind a black window of 640x480, for more than 90 seconds each time. The second time only the game had been started again. After the whole server container was stopped and started, it came up. The sign is in the newest folder under `logs` of the user: it stayed empty both times. In the six other starts of that day it holds `Main.txt`, which the game last wrote 13 to 21 seconds after the start where it was still running. The list of the folders is kept with the raw files as `start-logs.txt`. The window was seen, and no picture is kept.
- **About 8 matches in an hour.** From the click to the end the two matches took 6 min 15 s and 7 min 23 s. Between the end of match 1 and the recording of match 2 lay 28 seconds, with copying and pictures by hand. Matches that all reach the limit of 5400 seconds would take about 11 min 45 s each, so 5 in an hour. Both numbers are calculated from two matches, and no batch was played.
