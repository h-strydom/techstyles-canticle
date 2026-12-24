# F-0012: A trigger cannot make a unit count for half a population: the game cuts -0.5 to a whole number

- Status: proposed
- Confidence: very-low
- Game: return-of-rome 101.103.57257

## Evidence

Tested on 2026-11-09: -0.5 was forced into the field for fractions, and the game cut it to a whole number.

An earlier try on 2026-11-07 does not count. AoE2ScenarioParser had already changed the value before the game read it.

The old project names a way that works: the script call `xsEffectAmount(cSetAttribute, unit, 110, -0.5, player)`.

Source: fact 154 and 166 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#triggers).

## Limits

One test, and only attribute 110 (population). The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
