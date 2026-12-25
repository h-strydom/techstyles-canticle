# F-0028: The button "Play Again" starts a random map with the same seed, and the match still runs differently from the first seconds

- Status: current
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

Seen on 2026-12-25 in five matches in a row, of which two were [planned](../experiments/EXP-20261225-02-state-and-winner-by-script/results.md). Between them "Play Again" was pressed four times. The first trial ran at speed 2, the second began at 2 and was set to 8, and the other three ran at 8. An independent reviewer checked the files on 2026-12-25.

- `xsGetMapSeed()` gave 272545604 each time, and the state of both sides at second 0 was equal.
- The two planned matches differed from second 1, and ended after 2958 and 3491 seconds, with the same winner. Match 2 and the trial of 900 seconds, also at speed 8, differed from second 5.
- A new start from the page with the settings gave another seed, -1853170627. The recording of that match is kept, and the file of the script is not. That page has no field for a seed.

So a match can be started again with the same seed, but its course does not repeat. This fits [F-0023](F-0023-identical-matches-differ.md), without the old match tool.

## Limits

One seed, one map, one AI against itself. Whether the seed stays after the game is closed was not tested. The map itself was not compared, only the seed, and the state of both sides at second 0. Why the matches differ is not known. A lead, not tested: the lengths of the ticks differ before the state does.

## Rechecks
