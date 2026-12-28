# F-0052: A unit left out of a group that is made anew keeps the number of the group

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

Run on 2026-12-28 with the map `mark` of the test suite ([mark.py](../../projects/ror-missions/src/ror_missions/suite/mark.py)), one Clubman each, `object-data-group-flag` said in the chat. Never marked: -2. After `up-modify-group-flag 1`: 5, the number of the group. After `up-modify-group-flag 0`: -2. After `up-create-group` with a search that does not hold him: 5.

## Limits

One run, one unit kind, a group of one unit that was made anew from an empty search.

## Rechecks
