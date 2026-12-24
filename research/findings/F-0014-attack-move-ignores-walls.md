# F-0014: Melee units on an attack-move do not attack a closed wall in their way

- Status: proposed
- Confidence: very-low
- Game: return-of-rome 101.103.57257

## Evidence

Tested on 2026-11-21: units that met a closed wall, or whose target was walled in on all sides, stood there until they were killed. A script order could name a piece of the wall. When it fell they went on to the next piece and not through the gap.

Source: fact 130 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#xs).

## Limits

One test map. Siege weapons were not tested. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
