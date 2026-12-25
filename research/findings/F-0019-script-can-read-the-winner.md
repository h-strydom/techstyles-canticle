# F-0019: The script function `xsGetVictoryPlayer()` names the winner in the one tick that runs when a match ends

- Status: current
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

Tested on 2026-12-08 in single matches against a computer player:

- It gave 1 when player 1 won, and 2 when player 1 resigned.
- A fast rule wrote one record at the end and never a second. So everything must be written in that tick.
- `xsGetPlayerInGame` does not work for this: it turns false for the winner too.

Source: fact 127 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#xs).

## Limits

Two players only, and the win came from a cheat. Not tested in Return of Rome. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks

- 101.103.57257: [results](../experiments/EXP-20261225-04-a-batch-without-a-person/results.md)
