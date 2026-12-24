# F-0013: No trigger or script that was tried makes a transport ship put its passengers ashore

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

Tested on 2026-11-23 with Light Transports at a beach. None landed anyone:

- by trigger: Unload, and Task Object
- by script: the tasks 9 (Unload) and 13 (Ungarrison), the default order, and taking each passenger out of the ship

Loading works, and a script can sail the ship. The way around it: create the party on the beach and remove the passengers.

Source: fact 119 and 120 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#xs).

## Limits

One day of tests, with no AI or an immobile one. A computer player that lands by itself was not tested here. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
