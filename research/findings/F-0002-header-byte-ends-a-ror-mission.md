# F-0002: A Return of Rome scenario ends in victory when the last enemy is defeated, whatever its victory settings, if the first of the nine unnamed bytes in its data header is 1

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

Tested on 2026-11-08 with a converted AoE1 DE mission:

- With the byte at 1, which AoE2ScenarioParser 0.9.8 writes by default, the mission ended the moment the last enemy was defeated.
- With only this byte set to 0, it did not. The editor of Return of Rome writes all nine bytes as 0.

Source: fact 155 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#triggers).

## Limits

One converter. How many missions were tried is not written down. What the other eight bytes do is not known. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
