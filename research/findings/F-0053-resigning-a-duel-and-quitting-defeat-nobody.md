# F-0053: When a player leaves a match, a scenario's script sees him out, but not always as defeated

- Status: proposed
- Confidence: moderate
- Game: aoe2-de 101.103.57257

## Evidence

Battles written by Crucible against the game's computer player (2026-12-29). The scenario's XS script wrote a file in each game second with the winner and, for each player, whether he is in the game and whether the condition "player defeated" holds. Files of these runs are in [real_reports.py](../../projects/crucible/tests/real_reports.py).

| Battle and end | Named winner | You: defeated | Others | Last second |
|---|---|---|---|---|
| Duel, "resign" | the enemy | no | all out | 24 |
| Duel, quit while ahead | the enemy | no | all out | 50 |
| Duel, quit while behind | the enemy | no | all out | 98 |
| Duel, destroyed by the enemy | the enemy | yes | all out | 19 |
| Duel, you destroyed the enemy | you | no | the enemy defeated | 79 |
| Duel, the computer player gave up (twice) | you | no | the enemy defeated | |
| Eight, each against each, quit | player 7 | yes | seven still in | 144 |
| You and an ally against two, "resign" | player 3, an enemy | no | three still in | 49 |
| You and an ally against two, quit | player 3, an enemy | no | three still in | 50 |

In all files you were out of the game at the end. While a match runs, the game may name the same winner as after you left: player 3 was named at second 47 too.

The script ran once more after you had left. After "Continue" the file did not change.

The script measures what was destroyed only while the match runs. After a full win it still gave 0.22 of the enemy's worth, as his last building fell after the last measurement.

A computer player who gives up is held as defeated, so his giving up is a plain win.

A likely reason why a quit among eight reads as defeated and one in a duel does not, not proven: in the duel the match ends at once, and among eight it goes on, so the condition "player defeated" still comes to hold while the script sees it.

## Limits

A map each, one or two matches per row. Not seen: what the script reads of what you still have after you left or were destroyed, a defeat while your ally plays on, a quit among several enemies who are allied, and a match that is left through the game's other menus or by closing the game.

## Rechecks
