# F-0056: In Return of Rome a player who starts in the Iron Age sees what his ally sees, unless Writing is off in his options

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-12-31 on small maps with locked alliances, noted as [try 122](../../projects/ror-missions/tries.md). The maps are made by `ror-missions sight-ways`.

| Start of the person | Writing (19) in his options | His ally's House at 0:15 and 0:42 |
|---|---|---|
| Stone Age | open | dark, in each of seven ways to set the alliance |
| Bronze Age | open | dark, allies in the Bronze Age |
| Iron Age | open | lit, allies in the Bronze or Iron Age, and in Capture without its trigger |
| Iron Age | off | dark, and he is in the Iron Age all the same |
| Bronze Age, Iron by a trigger | open | dark |
| Iron Age | off, on again by a trigger at 0:20 | dark, and lit at 1:03 after he researched it at 0:50 |

By the game's data Writing is researched at the Government Center from the Bronze Age, and it sets resource 50. The person had no Government Center on the Iron Age maps.

## Limits

One build, one session, each case seen once. Not seen: the button in a Government Center after the trigger switched Writing on again, and an ally who learns Writing himself. Only a start in the options was tried, not other technologies that a late start may give.

## What we do

[writing.py](../../projects/ror-missions/src/ror_missions/writing.py) switches Writing off for a person who starts in the Iron Age and has an ally, and on again where he can have a Government Center.

## Rechecks
