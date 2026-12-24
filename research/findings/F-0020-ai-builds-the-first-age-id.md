# F-0020: An AI script in Return of Rome must build a building by the id of its first age: with a later id it does not build it. The Town Center is an exception

- Status: proposed
- Confidence: very-low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-11-03: an AI that was told to build 18, the Academy of a later age, never built one. The first Academy is 103.

The Town Center has 621 as its first id, but an AI builds it as 109. The game then places 621 as the foundation.

Source: fact 113 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#ai-scripts).

## Limits

One building in one mission. The unit tables of the same day name this build.

## Rechecks
