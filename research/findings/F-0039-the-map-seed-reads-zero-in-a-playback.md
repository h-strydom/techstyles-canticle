# F-0039: While a recording plays back, `xsGetMapSeed()` gives 0 and not the number of the match, so a script that decides by it can go out of sync

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

Seen on 2026-12-25 in three playbacks, not planned. The files that the script wrote again all have 0 as the number.

The script of [EXP-20261225-06](../experiments/EXP-20261225-06-an-army-at-a-palisade/results.md) uses the number to choose the place of its rooms. Its recording stopped after 121 game seconds with "Out of sync replaying game". The scripts of the other two do not use it, and played to their end.

## Limits

The number is the likely reason for the stop, and we did not test it by itself. One recording stopped. A script that stores the number, and decides nothing by it, is not harmed.

## Rechecks
