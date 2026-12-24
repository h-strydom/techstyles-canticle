# F-0023: Matches with the same AI version on the same maps do not repeat: the click for the Feudal Age moves by about 30 seconds

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

Experiment 6 of 2026-12-16 played ten maps twice, with the same version on both sides, which gives 20 pairs of openings:

- The second click differed by -40 to +80 s. The standard deviation is 30 s, the average +12.3 s.
- The test that the old project used (a 95% range by resampling) gave +0.1 to +25.7 s. So it called two identical batches different. A test that swaps the signs gives p = 0.08.

So a comparison needs to know how much equal versions differ, and more than ten maps for a small effect.

[Sorted here](../old-findings.md#experiments). SHA-256 of the tables: `006-first.csv` `4fb16ab1904c92077305259cc6071ff863f12fb39dbb9240c24bb9392747ca38`, `006-again.csv` `e359628f364acf27d644d40307096b66dacfcb7d9dd2539fc613c6d06b95a12b`.

## Limits

One version, one kind of map, speed 8 and the first 12 minutes. Why they differ is not known: the scripts use chance, and the match tool may add some. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
