# F-0021: Twenty Feudal Age archers of the old scripts that go within reach of a defended town centre lose about ten more, with no gain shown in villagers killed

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

Two planned experiments of 2026-12-16, each on the same ten maps for 4 minutes, against 25 villagers and 4 skirmishers:

| Change | Own soldiers lost | More lost, 95% range | More villagers killed, 95% range |
|---|---|---|---|
| Standing 8 tiles away, not 10 (experiment 2) | 1.8 to 12.5 | +8.0 to +13.6 | -2.6 to +3.0 |
| Going in while it looks empty (experiment 3) | 1.3 to 10.6 | +8.4 to +10.1 | -5.6 to +1.1 |

Both were worse on all ten maps. The pass mark of experiment 3 was in git before the matches. That of experiment 2 came 21 seconds after the first match began, and a match takes longer than that. The numbers were calculated again from the recordings and agree.

[Sorted here](../old-findings.md#experiments). SHA-256 of the tables: `002-archers-attack.csv` `eee28e2e36e47d75f6255c8ca4bfc856f4f786114fb9f10230ebacd53bb10202`, `003-archers-attack.csv` `8f5c4fb66bbe2b1574d430a32b05ce7a9cc93b07366af4ca2664ec2fd4bb9d3b`.

## Limits

One kind of map (Arabia), speed 8, one side and one opponent, the game's own AI. Experiment 2 also changed other rules. The 10 tiles are a rule of the old scripts and not the best distance. Later ages and other units were not tested. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
