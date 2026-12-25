# EXP-20261225-04: Yes, the runner played four matches and one with a time limit without a person, and named the right winner each time, once player 2

- Status: proposed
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
- **Files:** no second is missing. The largest file of the script has 438,462 bytes, for 3375 seconds. All seeds differ. No line has a note.
- **Speed:** the first batch took 27 min 57 s, so 8.6 matches in an hour. About 50 seconds of each match go into the menus and the start.
- **Calls:** the runner was called 23 times for the first batch and twice for the second. In between nobody touched the game.

All four wins came by resignation. A win by destroying everything was not seen, and neither was a hang or a freeze. In every win the winner also had the higher score at the end.

After the batches the runner was changed once: it now finds the crown on the last page also when long names move the table.
