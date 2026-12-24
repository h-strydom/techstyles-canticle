# F-0016: A player whose only objects are houses, or walls and towers, is defeated, even without conquest as victory condition

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

Seen three times:

- 2026-10-30, in AoE2 DE on build 101.103.54800: a player with only Houses was defeated at once, with a custom victory condition.
- 2026-11-21: a player with only walls and towers was defeated.
- 2026-11-23: every other player was defeated, and the player won at once. The note says that houses alone did not keep them in the game.

Source: fact 134, 135 and 138 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#players-and-victory).

## Limits

What does keep a player in the game was not tested. The old notes only give advice, and it does not agree: fact 134 adds a house to walls and towers, and fact 135 asks for a building that trains units.

In the third case the game ended whatever its victory settings. That does not fit well with [F-0002](F-0002-header-byte-ends-a-ror-mission.md), where a mission could go on after the last enemy was defeated. The header byte of these scenarios was not written down. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
