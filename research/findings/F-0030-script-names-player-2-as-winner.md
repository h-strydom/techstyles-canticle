# F-0030: The last record of a script in a random map names the winner also when player 2 wins because player 1 resigned

- Status: current
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

[A planned batch](../experiments/EXP-20261225-04-a-batch-without-a-person/results.md) of four matches of the game's own AI against itself. In match 2 player 1 resigned at second 2835. `xsGetVictoryPlayer()` gave 2 in the last record, and a reader who saw only the last pages named player 2. In the other three player 2 resigned, and all places name player 1.

[F-0019](F-0019-script-can-read-the-winner.md) had already reported 2 when player 1 resigned, from a single match. This confirms it in a planned one, and adds the case that [F-0027](F-0027-script-writes-each-second.md) did not have.

Not planned: in a trial on the same day, before the plan, player 2 won after 1948 s against an AI that does nothing. The recording holds no resignation, and the last record gave 2 there too.

## Limits

The claim rests on one planned match. There the function had given 2 since second 663, because player 2 also led by score. So this match does not show that the last record differs from the leader. All four planned matches ended by a resignation. The file of the script, the recording and the page are three outputs of one game. One map and two players, under Proton. Not tested in Return of Rome.

## Rechecks
