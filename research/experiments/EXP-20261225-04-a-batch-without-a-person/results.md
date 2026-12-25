# EXP-20261225-04: Yes, the runner played four matches and one with a time limit without a person, and named the right winner each time, once player 2

- Status: accepted
- Outcome: pass
- Plan: e931ab4c00ac8e44322b619730ab98ac777ed381
- Findings: [F-0030](../../findings/F-0030-script-names-player-2-as-winner.md)

## Result

Five matches were played and five count. In all five the line of the runner is the right one. With five matches there is no useful interval: this shows that it works, not how often it fails. The third batch was not due, because player 2 won a match of the first.

| | Line of the runner | The reader | Length | Resigned in the recording | Click to stored line |
|---|---|---|---|---|---|
| four, match 1 | win of 1 | Britons | 3375 s | player 2 | 7 min 17 s |
| four, match 2 | win of 2 | Mongols | 2835 s | player 1 | 6 min 7 s |
| four, match 3 | win of 1 | Britons | 2827 s | player 2 | 6 min 8 s |
| four, match 4 | win of 1 | Britons | 2879 s | player 2 | 6 min 14 s |
| limit | time limit, draw | Britons | 600 s | nobody | 1 min 29 s |

- **The reader** was a fresh agent with only the pictures, under letters in a random order. It also read the time on each page, and that equals the length in the line. The page says "victorious" to player 1 in every match but the second. At the time limit it does so too, because the script has to name a winner to end the match.

| Match | First page | Crown at | Row | Time | Scores of rows 1 and 2 |
|---|---|---|---|---|---|
| four, match 1 | victorious | Britons | 1 | 00:56:15 | 19209, 10106 |
| four, match 2 | defeated | Mongols | 2 | 00:47:15 | 5851, 13883 |
| four, match 3 | victorious | Britons | 1 | 00:47:07 | 14849, 6759 |
| four, match 4 | victorious | Britons | 1 | 00:47:59 | 15186, 6422 |
| limit | victorious | Britons | 1 | 00:10:00 | 905, 778 |
| EXP-20261225-03, match 1 | victorious | Britons | 1 | 00:52:03 | 16126, 6168 |

- **Files:** no second is missing. The largest file of the script has 438,462 bytes, for 3375 seconds. All seeds differ. No line has a note.
- **Speed:** the first batch took 27 min 57 s, so 8.6 matches in an hour. About 50 seconds of each match go into the menus and the start.
- **Calls:** the runner was called 24 times for the first batch, the last time with nothing left to do, and twice for the second. In between nobody touched the game.

All four wins came by resignation, and there was no hang or freeze. In every win the winner also had the higher score at the end. In match 2 `xsGetVictoryPlayer()` had given 2 since second 663, so its last value did not change there.

**One win of player 2 was seen before this plan, and not planned.** In a trial at 09:05 player 1 was an AI of ours that does nothing. Player 2 won after 1948 s. The recording holds no resignation, and the script and the page both name player 2. That is the only win here without a resignation. Its raw files are kept as `idle-001`.

After the batches the runner was changed. It finds the crown on the last page also when long names move the table. After a review it looks at the screen before each click, and stores each match once, also when it is stopped in between.

An independent reviewer read this on 2026-12-25 and refuted nothing. The trial, the table of the reader and the number of calls were corrected after that review.
