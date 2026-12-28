# F-0050: In Return of Rome the trigger condition "own fewer objects" with the flag "inverted" fires as if the flag were not there

- Status: proposed
- Confidence: very-low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-12-28 in the mission [Fujiwara Revolts](../../projects/ror-missions/rules/yamato/8-fujiwara-revolts.md). The counter "0/6 kinds of Fujiwara buildings destroyed" went up and was taken back at once. The trigger that takes it back asked for "own fewer objects than 0" with the flag "inverted", that is, for one building of the kind again. It fired while none stood.

The same was said without the flag as "own objects, 1" after that ([opposite.py](../../projects/ror-missions/src/ror_missions/opposite.py)), and the scenario tool refuses the condition with the flag.

The other kinds that our missions write with the flag were asked on a map of the suite on 2026-12-28, build 101.103.57257. After 1:26 all nine lines said good: objects in area, destroy object, capture object, accumulate attribute, variable value (and the comparison "less" without the flag), bring object to area, bring object to object, diplomacy state. **That map had not yet shown a failure**: it had no line that must come out as FAILED. So they are seen good, and not proven by it.

Older observations point the same way for objects in area ([PT-20261227-01](../playtests/PT-20261227-01.md)), capture and destroy object (the found town of The Conquest of Crete, [try 32](../../projects/ror-missions/tries.md)) and diplomacy state (war in Holy Man at 11:15 and not at the start). For difficulty level, on Hard and on Moderate only the trigger of that level ran ([the sixth look](../../projects/ror-missions/tries.md#the-sixth-look)).

`uv run ror-missions suite <folder> --test flag` makes the map. It has since got a line that must fail, "own fewer", and lines for difficulty level and for "own objects, 1".

## Limits

One mission, one build. Only the number 0 was seen. The new form, "own objects, 1", was seen in two missions on 2026-12-28, same build: in Yamato 8 the count stayed at 1 of 6 and went back to 0 with a new Stable, in Greece 1 the box stayed ticked, opened with a new Farm and closed again. On the test map of the same day it held for a finished Barracks and not for its foundation. The control line of that map, this condition with the flag, said FAILED as it should, so the map does show a failure. The fault itself was seen in Yamato 8 only. Greece 8 and Voices of Babylon 8 were not looked at. AoE2 DE was not looked at.

## Rechecks
