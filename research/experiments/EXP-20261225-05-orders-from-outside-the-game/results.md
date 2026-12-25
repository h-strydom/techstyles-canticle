# EXP-20261225-05: Yes, at speed 2, 299 of 300 orders from outside moved their unit within half a game second, with 50 ms of thinking

- Status: accepted
- Outcome: pass
- Plan: 35091ffb52d9a8d46354d271819ef5042faeda6e
- Findings: [F-0033](../../findings/F-0033-a-program-outside-leads-units-in-time.md)

## Result

Six matches were played and six count. At speed 2, 299 of 300 orders were in time, and 285 were needed. The exact 95% range is 98.2 to 100%, if the orders do not influence each other. Speeds 4 and 8 do not decide, and both miss the mark.

| Match | In time, of 150 | State to movement, middle | Slowest 5% from | Slowest | Time left on the clock, middle and shortest 5% | Own order to movement, middle | Between two runs, middle and longest 5% |
|---|---|---|---|---|---|---|---|
| speed 2, match 1 | 149 | 204 | 376 | 590 | 148 and 62 ms | 68 | 34 and 60 |
| speed 2, match 2 | 150 | 200 | 224 | 268 | 150 and 138 ms | 66 | 34 and 40 |
| speed 4, match 1 | 117 | 432 | 644 | 1108 | 17 and -36 ms | 140 | 68 and 136 |
| speed 4, match 2 | 114 | 452 | 696 | 1008 | 12 and -49 ms | 164 | 72 and 148 |
| speed 8, match 1 | 0 | 824 | 1136 | 1360 | -41 and -80 ms | 272 | 136 and 216 |
| speed 8, match 2 | 0 | 824 | 1000 | 1488 | -41 and -63 ms | 272 | 136 and 192 |

Times without a unit are game milliseconds. Below 0, the answer was late already.

- **The way of an order** at speed 2: about 135 game milliseconds from the state to the order, with 100 of them for thinking, and about 67 until the scout moves. The script's own orders need the same 67.
- **Thinking:** 50 ms in the middle and 58 ms at most, over all six matches. The program outside sent 150 answers in each match, and none was lost or read by half. In the second match of each batch the script saw the last answer of the first one until its own first order, and did not take it.
- **The highest speed for tests** with quick orders from outside is 2.

**The computer was shared.** Other work ran beside the matches, as the Deviations say. The program outside was not held up. The game was: at speed 4 the longest 5% of the gaps between two runs were twice the usual gap, and most late orders of match 1 lie between seconds 136 and 330. So on a quiet computer speed 4 may do better than 231 of 300. We do not know whether it would reach 285.

An independent reviewer calculated all numbers again from the raw files on 2026-12-25, with a script of its own, and got the same.
