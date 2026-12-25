# F-0027: A script in a random map can write the state of both players to a file in every game second at speed 8, and its last record names the winner

- Status: proposed
- Confidence: moderate
- Game: aoe2-de 101.103.57257

## Evidence

[Two planned matches](../experiments/EXP-20261225-02-state-and-winner-by-script/results.md) of the game's own AI against itself: no second is missing in 2959 and 3492 seconds. The winner and the end agree with the recording and with the page of the game. So do units killed, buildings razed and resources collected.

- The file has the name of the map with the ending `.xsdat`, in the folder `profile` of the user. It grew while the match ran, because the script closes it after each record.
- When the match ends, a fast rule runs once more. Then `xsGetPlayerInGame` is false for both, and `xsGetVictoryPlayer()` is the winner. Before that it is the leader by score. This agrees with [F-0019](F-0019-script-can-read-the-winner.md).
- `xsDeclareVictory` ended four trial matches at a time limit.

## Limits

One map, two players, and player 1 won both. The game ran on Linux under Proton. Whether the script changes how the computer players play was not tested. Not tested in Return of Rome.

## Rechecks
