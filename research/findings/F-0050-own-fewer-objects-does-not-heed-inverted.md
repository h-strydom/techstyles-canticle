# F-0050: In Return of Rome the trigger condition "own fewer objects" with the flag "inverted" fires as if the flag were not there

- Status: proposed
- Confidence: very-low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-12-28 in the mission [Fujiwara Revolts](../../projects/ror-missions/rules/yamato/8-fujiwara-revolts.md). The counter "0/6 kinds of Fujiwara buildings destroyed" went up and was taken back at once. The trigger that takes it back asked for "own fewer objects than 0" with the flag "inverted", that is, for one building of the kind again. It fired while none stood.

The same was said without the flag as "own objects, 1" after that ([opposite.py](../../projects/ror-missions/src/ror_missions/opposite.py)), and the scenario tool refuses the condition with the flag.

Other kinds of condition may heed the flag. These observations point that way, and none was made to test it:

- objects in area: an objective for two Houses was ticked, unticked and ticked again ([PT-20261227-01](../playtests/PT-20261227-01.md)).
- capture object and destroy object: in The Conquest of Crete every building of the found town was made anew for the player ([try 32](../../projects/ror-missions/tries.md)). The trigger of each asks with the flag that it still stands and that no opponent has it.
- diplomacy state: in Holy Man, war came at 11:15 and not at the start. The trigger asks with the flag whether you are still an ally.
- difficulty level: on Hard and on Moderate only the trigger of that level ran ([the sixth look](../../projects/ror-missions/tries.md#the-sixth-look)).

`uv run ror-missions suite <folder> --test flag` makes one map that asks each kind in both ways.

## Limits

One mission, one build. Only the number 0 was seen. The other three missions that wrote the condition were not looked at in the game. AoE2 DE was not looked at.

## Rechecks
