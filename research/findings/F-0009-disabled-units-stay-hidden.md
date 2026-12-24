# F-0009: A unit that a trigger switched off stays hidden when an upgrade or a technology brings it

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-11-24, with three technologies. The units were switched off by Enable/Disable Object at the start:

- Composite Bow gave no Composite Bowman at the Archery Range.
- The technology for the Catapult Trireme gave no button at the Dock, and none for its upgrade.
- Improved Bowmen were missing in the same way.

Source: fact 83 and 84 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#techs-at-runtime-return-of-rome).

## Limits

One run. Switching the unit on by trigger after the research is the likely answer, but was not seen in the game. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
