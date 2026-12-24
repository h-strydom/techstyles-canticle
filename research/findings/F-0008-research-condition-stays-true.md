# F-0008: In a looping trigger, the condition Research Technology stays true every second for as long as the technology is researched

- Status: proposed
- Confidence: very-low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-11-19: purchases were counted twice when the technology was reset one second later. The old project then switched it on and off again, in this order, in the same trigger. Whether that counts each purchase once was not written down.

Source: fact 163 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#triggers).

## Limits

One playtest. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
