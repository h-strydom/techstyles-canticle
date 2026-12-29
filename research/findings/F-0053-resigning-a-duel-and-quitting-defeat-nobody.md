# F-0053: After a quit, or a resignation in a duel, a scenario's script sees an enemy named as winner and nobody defeated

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

With seven computer players who were also each other's enemies, "resign" read otherwise: the script saw the player defeated and out of the game, winner 7, second 144, while the other seven were still in the game. That is a plain defeat. A likely reason, not proven: in the duel the match ends at once, and here it goes on, so the game's condition "player defeated" still comes to hold while the script sees it.

**What Crucible infers from this, not seen.** The computer player resigns when it loses ([F-0018](F-0018-the-games-ai-resigns.md)). In a duel the script should then see winner 1 and nobody defeated, since in all files above an end by leaving named the other side. Crucible reads that as a win, as long as no second enemy is still undefeated. One duel must show it: let the computer player resign, without destroying all it has, and read winner 1, nobody defeated. If the game names the enemy or nobody there, the reading is wrong for that case. Also not seen is whom the game names when you quit with an ally or with several enemies still standing.

## Limits

One duel and one battle of eight, a map each. A quit was only seen in the duel. Not seen with allies. Not seen for a match that is left through the game's other menus or by closing the game.

## Rechecks
