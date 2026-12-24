# F-0012: A trigger cannot make a unit count for half a population: the game cuts -0.5 to a whole number

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

Tested twice:

- 2026-11-07: -0.5 on every kind of villager left each at 1.
- 2026-11-09: with -0.5 forced into the field for fractions, the game cut it too.

The script call `xsEffectAmount(cSetAttribute, unit, 110, -0.5, player)` works.

Source: fact 154 and 166 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#triggers).

## Limits

Only attribute 110 (population). The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
