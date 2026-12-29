# F-0053: After a resignation or a quit, a scenario's script sees the enemy named as winner and nobody defeated

- Status: proposed
- Confidence: moderate
- Game: aoe2-de 101.103.57257

## Evidence

One duel against one computer player, written by Crucible and loaded anew for each end (2026-12-29). The scenario's XS script wrote a file in each game second with the winner and, for each player, whether he is in the game and whether the condition "player defeated" holds. Files of this run are in [real_reports.py](../../projects/crucible/tests/real_reports.py).

| End | Winner | Defeated | In the game | Last second |
|---|---|---|---|---|
| "resign", then "You have been defeated!" | the enemy | nobody | nobody | 24 |
| Quit while ahead | the enemy | nobody | nobody | 50 |
| Quit while behind | the enemy | nobody | nobody | 98 |
| Destroyed by the enemy | the enemy | you | nobody | 19 |
| The enemy destroyed | you | the enemy | nobody | 79 |

The script ran once more after the match had ended. After "Continue" the file did not change. So the two ways of leaving look the same, and the named winner says nothing about who led.

The script measures what was destroyed only while the match runs. After the full win it still gave 0.22 of the enemy's worth, as his last building fell after the last measurement.

## Limits

One map and one enemy. Not seen with allies or several enemies, where the named winner may differ. Not seen for a match that is left through the game's other menus or by closing the game.

## Rechecks
