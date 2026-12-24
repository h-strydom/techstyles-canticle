# F-0015: The script function `xsGetRandomNumberLH(low, high)` gives numbers below `low` when `low` is above 0

- Status: proposed
- Confidence: very-low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-11-21: towers of 125 HP were set to `xsGetRandomNumberLH(40, 76)` percent. They came out at 5 to 43 HP, which is 4 to 34%. That fits numbers from 0 to `high - low`.

Safe form, for `low` to `high` inclusive: `low + xsGetRandomNumberLH(0, high - low + 1)`.

Source: fact 133 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#xs).

## Limits

One pair of numbers, on one set of towers. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
