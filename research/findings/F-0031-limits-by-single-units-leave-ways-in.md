# F-0031: In the Return of Rome missions, switching off single units instead of their building left ways to make them

- Status: proposed
- Confidence: very-low
- Game: return-of-rome 101.103.57257

## Evidence

The owner said on 2026-12-25 that the older missions got the limits wrong again and again: "They get no archery units" was built by switching off single units, and not the trunk of the technology, the Archery Range.

The game's data (`empires2_x2_p1.dat`, SHA-256 `fe4d566b98b0e40b05af749fc61c48b3317194d5cefd2ed5d40b80cefbd4b00d`), read on the same day into [tree.json](../../projects/ror-missions/src/ror_missions/tree.json), shows how that happens:

- The Archery Range trains many units, and each upgrade is a unit with another id. With only the Bowman (4) off, the others stay.
- The building has another id in each age: 87, then 10 in the Bronze Age and 14 in the Iron Age. The older tool switched off only 87 for a forbidden Archery Range.
- No unit has a second place that trains it, for any civilization. So a building that is off in all its forms, and does not stand, covers all its units.

## Limits

The owner's words, and a reading of data. Nobody has tried in the game whether the later forms are a way in, or whether a building that stands goes on training when it is off. [Try 6](../../projects/ror-missions/tries.md) asks both.

## Rechecks
