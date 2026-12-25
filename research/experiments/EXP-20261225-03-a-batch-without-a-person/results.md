# EXP-20261225-03: Not decided, because the file of the script stopped at 1 MiB in the second match, and the runner had to change

- Status: accepted
- Outcome: undecided
- Plan: 3e4c62459e17fdbecbadd48ed5de2144d02bd5c8
- Findings: [F-0029](../../findings/F-0029-a-script-writes-one-mebibyte.md)

## Result

Two of the four matches were played, and nobody touched the game. Then the plan ended this attempt, because the runner needed a repair.

| | Match 1 | Match 2 |
|---|---|---|
| Line of the runner | win of player 1 | void, `left` |
| Last whole second in the file of the script | 3123 | 3766 |
| Size of that file | 868,222 bytes | 1,048,574 bytes |
| Resignation in the recording | player 2, at 3123.752 s | player 2, at 4779.782 s |
| Last page | crown at Britons, 52:03, by a fresh reader who saw only the pictures | "You are victorious!" |

Match 2 ran to its end, and player 1 won. The file of the script stopped 1013 seconds before that, in the middle of a record. So the runner never saw the end. The recording and a picture of the last page were copied by hand, and are not in its line. Their SHA-256:

- recording: `2f0aa022e53dfaaf6ae9ea5676fb414a3cee013be897553808843e079122560e`
- picture: `783ae426b7fdb4bb0ae885f3890d698891b47438a6e2ab41ff13c619457118f8`

The runner made two mistakes of its own:

- It waits 90 seconds without a game second before it looks at the screen. This clock began again with each call, and the calls were shorter than that. So it waited 9 minutes for a match that was over.
- It called the match `left`, and did not store the recording.

Player 2 won no match here, and the batch with the time limit was not played. A new plan follows with a changed script and runner.

An independent reviewer read this on 2026-12-25 and refuted nothing. The hashes were added after that review.
