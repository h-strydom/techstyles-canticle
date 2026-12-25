# EXP-20261225-02: Yes, in both matches the script wrote every game second and the winner, and the recording and the page of the game agree

- Status: proposed
- Outcome: pass
- Plan: fe28c2dc9c1b9f72b89e282b59805c9c0085f7dc
- Findings: [F-0027](../../findings/F-0027-script-writes-each-second.md), [F-0028](../../findings/F-0028-play-again-keeps-the-seed.md)

## Result

Two matches started, two count, and two are complete and agree. With two matches there is no useful interval. This shows that the way works, not how often it fails.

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

In both matches the winner was also the leader by score. So only the trial before the plan tells them apart. There the script declared player 1 the winner while player 2 led by one point, and the last record changed from 2 to 1.

What repeated, without a mark: the seed 272545604, the map and the state at second 0. The first difference came at second 1.

| Seconds | Match 1, players 1 and 2 | Match 2, players 1 and 2 |
|---|---|---|
| Feudal Age | 630, 637 | 606, 606 |
| Castle Age | 1530, 1574 | 1552, 1524 |
| Imperial Age | 2251, 2220 | 2408, 2517 |

The winner was the same, and the length differed by 533 s.

The numbers of the unit lists were not compared with anything.
