# F-0051: In Return of Rome a trigger whose condition "capture object" names a dead object does not run, also when another branch of its "or" holds

- Status: proposed
- Confidence: very-low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-12-28 in the mission [The Caravan](../../projects/ror-missions/rules/voices-of-babylon/6-the-caravan.md). One of two Catapults of nobody was killed 20 seconds in. At 30 seconds the other became the player's and showed his colour. The trigger that asked "the first is yours, or the second is yours" did not run until the end of the look at 1:02. The same trigger with the living one alone ran at once.

The missions count each thing with a trigger of its own since then ([joined.py](../../projects/ror-missions/src/ror_missions/joined.py)). `uv run ror-missions suite <folder> --test flag` makes a map that asks it again, in the line "one of two is dead". That line has not run in the game.

## Limits

One test, one kind of object, one kind of condition. Other conditions that name an object were not asked. "Destroy object" holds for a dead one, which is its purpose. AoE2 DE was not looked at.

## Rechecks
