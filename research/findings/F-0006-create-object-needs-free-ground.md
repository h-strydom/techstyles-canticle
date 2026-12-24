# F-0006: Create Object does not place a Granary where a Gaia berry bush stands on its ground

- Status: proposed
- Confidence: very-low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-11-19: a Gaia berry bush stood where a Granary should come, and no Granary came. Removing a building and creating one on the same tile works one second later.

Source: fact 161 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#triggers).

## Limits

One building and one bush. Which other objects block it is not known. When a player builds, flags and similar objects do not (fact 69). The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
