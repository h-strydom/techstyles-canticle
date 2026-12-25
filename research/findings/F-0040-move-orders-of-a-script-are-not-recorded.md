# F-0040: The 300 move orders that a script gave to units in one match are not in its recording

- Status: proposed
- Confidence: very-low
- Game: aoe2-de 101.103.57257

## Evidence

Seen on 2026-12-25 in one match of [EXP-20261225-05](../experiments/EXP-20261225-05-orders-from-outside-the-game/results.md). Its script gave 150 orders of its own and passed on 150 from outside. The recording holds two actions, both of kind 103, which is no order to a unit. A match of two playing AIs from [EXP-20261225-04](../experiments/EXP-20261225-04-a-batch-without-a-person/results.md) holds more than 60,000 actions.

Orders to attack were not recorded either in two matches of [EXP-20261225-06](../experiments/EXP-20261225-06-an-army-at-a-palisade/results.md), match 1 at speed 2 and match 2 at speed 8. In each, the script sent 10 squads to attack a piece of the palisade, and the recording holds no action of kind 10.

Other recordings of [EXP-20261225-06](../experiments/EXP-20261225-06-an-army-at-a-palisade/results.md) and [EXP-20261225-07](../experiments/EXP-20261225-07-stepping-back/results.md) do hold orders to units, all of kind 10. Those are the computer player's own ([F-0041](F-0041-a-computer-player-orders-units-of-a-test.md)).

So a playback runs the script again, instead of reading its orders ([F-0038](F-0038-a-recording-plays-back-without-our-files.md)).

## Limits

Three matches, counted by the kind of each action. The orders to attack went to a piece of a palisade, and not to a soldier. A match in which a program outside gives orders probably cannot be played back, because its files are missing then. That was not tried.

## Rechecks
