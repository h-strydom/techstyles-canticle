# F-0010: After an upgrade by technology, units keep the id they had before, so a trigger or script that changes only the new id misses them

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-11-18:

- Clubmen that became Axemen (531) stayed listed as 281. More hit points for 531 alone did not reach them.
- A Barracks of the second age still counted as 12, the first one.
- The game's own bonuses name every id of a line.

Source: fact 82 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#techs-at-runtime-return-of-rome).

## Limits

Two unit lines in one project. AoE2 DE may differ: the notes of the old script labs say that some upgraded units get a new id and others keep it. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
