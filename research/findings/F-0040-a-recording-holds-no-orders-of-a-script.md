# F-0040: A recording holds none of the orders that a script in the game gives to units

- Status: proposed
- Confidence: very-low
- Game: aoe2-de 101.103.57257

## Evidence

Seen on 2026-12-25 in one match of [EXP-20261225-05](../experiments/EXP-20261225-05-orders-from-outside-the-game/results.md). Its script gave 150 orders of its own and passed on 150 from outside. The recording holds two actions, both of kind 103, which is no order to a unit. A match of two playing AIs from [EXP-20261225-04](../experiments/EXP-20261225-04-a-batch-without-a-person/results.md) holds more than 60,000 actions.

So a playback runs the script again, instead of reading its orders ([F-0038](F-0038-a-recording-plays-back-without-our-files.md)).

## Limits

One match, counted by the kind of each action. A match in which a program outside gives orders probably cannot be played back, because its files are missing then. That was not tried.

## Rechecks
