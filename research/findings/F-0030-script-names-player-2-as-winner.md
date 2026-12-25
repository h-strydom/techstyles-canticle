# F-0030: The last record of a script in a random map names the winner also when player 2 wins because player 1 resigned

- Status: proposed
- Confidence: moderate
- Game: aoe2-de 101.103.57257

## Evidence

[A planned batch](../experiments/EXP-20261225-04-a-batch-without-a-person/results.md) of four matches of the game's own AI against itself. In match 2 player 1 resigned at second 2835. `xsGetVictoryPlayer()` gave 2 in the last record, and a reader who saw only the last pages named player 2. In the other three player 2 resigned, and all places name player 1. This adds the case that [F-0027](F-0027-script-writes-each-second.md) did not have.

## Limits

One win of player 2 in a planned match. All four ended by a resignation, and the winner also had the higher score each time. The file of the script, the recording and the page are three outputs of one game. One map and two players, under Proton. Not tested in Return of Rome.

## Rechecks
