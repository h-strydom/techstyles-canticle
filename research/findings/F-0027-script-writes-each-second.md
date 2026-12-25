# F-0027: A script in a random map can write the state of both players to a file in every game second at speed 8

- Status: current
- Confidence: moderate
- Game: aoe2-de 101.103.57257

## Evidence

[Two planned matches](../experiments/EXP-20261225-02-state-and-winner-by-script/results.md) of the game's own AI against itself: no second is missing in 2959 and 3492 seconds. Units killed, buildings razed and resources collected agree with the page of the game, and the end agrees with the recording. These are three outputs of one game, not independent sources. An independent reviewer confirmed the numbers on 2026-12-25.

- The file has the name of the map with the ending `.xsdat`, in the folder `profile` of the user. It grew while the match ran, because the script closes it after each record.
- When the match ends, a fast rule runs once more. Then `xsGetPlayerInGame` is false for both, and `xsGetVictoryPlayer()` gave the player who won, as [F-0019](F-0019-script-can-read-the-winner.md) says. In both matches the recording names the other player as the one who resigned.
- `xsDeclareVictory` ended four trial matches at a time limit. The raw files hold the recordings of all four, and the last record of the script for two.

## Limits

The confidence is for the record of each second. The winner rests on less: player 1 won both matches and also led by score, and in the trials the script itself declared player 1. A win of player 2 was not seen here. Matches ended only by a resignation or by the time limit of the script.

One map and two players. The game ran on Linux under Proton. Whether the script changes how the computer players play was not tested. Not tested in Return of Rome.

## Rechecks
