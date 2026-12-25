# F-0038: A recording of a match with our own map, AI and script plays back to its end without these files installed, and the script writes the same state again

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

Seen on 2026-12-25, not planned, with two matches of [EXP-20261225-07](../experiments/EXP-20261225-07-stepping-back/results.md) at speed 8:

- Match 8 played back with our files installed. Match 1 played back after the map, the script and both files of the AI had been moved out of the game's folders.
- Each time the script ran again and wrote its file with the state. It differed from the stored one in 4 bytes: the number of the map, which reads 0 in a playback. So all 80 fights and all seconds were the same.
- A recording of [EXP-20261225-06](../experiments/EXP-20261225-06-an-army-at-a-palisade/results.md) ran its own script, though that of another experiment was installed.
- The page for it is Single Player, Load Game, Replays. "All Visible" shows the whole map.

## Limits

The game had run since the matches, so it may have kept something of our files in memory. Not tried: a computer that never had them, another version of the game, normal speed, and a match with an AI that plays. Scripts that use the number of the map are another case ([F-0039](F-0039-the-map-seed-reads-zero-in-a-playback.md)).

## Rechecks
