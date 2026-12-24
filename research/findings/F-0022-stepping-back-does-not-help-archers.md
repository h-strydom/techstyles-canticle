# F-0022: Stepping back between shots, done by an AI script at speed 8, is not shown to help archers against units on foot, and against scouts it costs them almost half their kills

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

Experiment 17 of 2026-12-17, 8 archers, ten maps for each line, 2 minutes for each match:

| Against | Killed, standing | Killed, stepping back | Difference, 95% range | Archers saved |
|---|---|---|---|---|
| 8 scouts | 4.2 | 2.3 | -3.2 to -0.8 | 1.3 (0.6 to 1.9) |
| 8 spearmen | 12.6 | 12.3 | -1.0 to +0.4 | 0.0 |
| 8 men-at-arms | 7.2 | 7.8 | -1.3 to +2.9 | 0.0 |

Against scouts, killed minus lost was 0.6 lower, with a range from -1.9 to +0.4. The pass mark was in git before the matches. The numbers were calculated again from the recordings and agree.

[Sorted here](../old-findings.md#experiments). SHA-256 of the tables: `017-scouts.csv` `2697145612e2e3f73926954e24c819e62a8ae473a30f42a9f78049970746669d`, `017-spears.csv` `dfac022456552d847028a7b9cf853f76df2154294fc749e80bef5d5d28e01edf`, `017-men-at-arms.csv` `e1bf40bdd4d40a658b1dd71a886591a213091fe79d115f5c0b253787ac9ca446`.

## Limits

One kind of map. At speed 8 a script may get only a turn or two for each second of the game, so this says nothing about slower play, or about a program that acts faster. The archers win the drill with spearmen anyway. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
