# F-0017: An active player without any object gets a starting town from the game and plays it

- Status: proposed
- Confidence: very-low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-11-17 in a campaign: the game placed a Town Center and villagers for a player who had nothing on the map. Setting the number of active players to the last one who owns something avoids it.

Source: fact 141 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#players-and-victory).

## Limits

One campaign. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
