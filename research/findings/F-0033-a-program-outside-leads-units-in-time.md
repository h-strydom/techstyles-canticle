# F-0033: At speed 2, a program outside the game that thinks for 50 ms can lead units through two files, and its orders move them within half a game second

- Status: proposed
- Confidence: moderate
- Game: aoe2-de 101.103.57257

## Evidence

In [EXP-20261225-05](../experiments/EXP-20261225-05-orders-from-outside-the-game/results.md) this held for 299 of 300 orders in two matches, with a state of 400 objects in each run of the script. The middle order moved its scout after about 0.2 game seconds, and could have come 150 ms later on the clock.

## Limits

One order at a time, for one scout that stood still, on a flat map without a fight. At speed 4 it was 231 of 300 on a busy computer, and at speed 8 none of 300. Normal speed was not tested. The program ran on the computer of the game.

## Rechecks
