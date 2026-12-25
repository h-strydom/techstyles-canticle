# F-0028: The button "Play Again" starts a random map with the same seed, and the match still runs differently from the first seconds

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

Seen on 2026-12-25 in five matches in a row, of which two were [planned](../experiments/EXP-20261225-02-state-and-winner-by-script/results.md). Between them "Play Again" was pressed four times:

- `xsGetMapSeed()` gave 272545604 each time, and the state of both sides at second 0 was equal.
- The two planned matches differed from second 1. They ended after 2958 and 3491 seconds, with the same winner.
- A new start from the page with the settings gave another seed. That page has no field for one.

So a match on the same map can be repeated, but not its course. This fits [F-0023](F-0023-identical-matches-differ.md), without the old match tool.

## Limits

One seed, one map, one AI against itself. Whether the seed stays after the game is closed was not tested. Why the matches differ is not known.

## Rechecks
