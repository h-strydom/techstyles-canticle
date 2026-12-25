# EXP-20261225-09: In Return of Rome, does a garrison without villagers stay at its posts, fight back and count as a player?

- Searched: garrison, sit still, idle, explore, defeated, victory, last enemy, Priest, Return of Rome
- Found: [F-0016](../../findings/F-0016-houses-and-walls-do-not-keep-a-player.md) says what does not keep a player alive, and not what does. [F-0002](../../findings/F-0002-header-byte-ends-a-ror-mission.md) says that a mission can go on after the last enemy, from one converter, and does not fit well with the first. [F-0017](../../findings/F-0017-empty-player-gets-a-town.md) is about a player without any object.
- Attempt: 1
- Main measure: in how many of three valid runs all readings in the table below are as expected
- Pass: three of three
- Fail: the same reading is wrong in two or three of the three runs
- Undecided: anything else
- Stop: after 3 valid runs, or after 5 runs in total
- Review: not yet

## Method

The map is [try 2](../../../projects/ror-missions/tries.md) of the missions project. `uv run ror-missions try 2 FOLDER` makes it from the commit of this plan, and prints its SHA-256: `6df0bce1d7915db7baa0e8561abb49a0d9d7db73425aacea9a51d14e94a1150f`. All runs use that file.

- Player 1 is a person who does nothing. He owns a Town Center and one Clubman.
- Player 2 is the garrison: three posts with 2 Clubmen each, a Barracks, 2 Sentry Towers and a piece of wall. It has no villager and no resources.
- Player 3 has 2 Priests, a Granary and a Storage Pit, as the player has at the start of Opening Moves.
- Both use [still.per](../../../projects/ror-missions/src/ror_missions/scripts/still.per), which gives no order at all. They are allies.

At 5:10 a trigger sends the Clubman of player 1 to post a. At 8:00 a trigger kills everything of players 2 and 3.

| Reading on the screen | Expected | What it shows |
|---|---|---|
| Posts at 5:00 | 2, 2, 2 | nobody leaves a post |
| Priests at 5:00 | 2 | the same for the others |
| Attacker dead | 1 | those at post a fight back. One Clubman loses against two that fight |
| Posts b and c at 7:00 | 2, 2 | the others do not run to help |
| Defeated before 7:50, garrison and priests | 0, 0 | both count as players |
| Defeated after 8:00 | 1 | the last enemy is gone |
| The message at 9:00 | it comes | the mission goes on after the last enemy |

Post a at 7:00 is written down and decides nothing. A run is valid when the game showed no message about a script. When the game ends before 9:00, the run is valid, the last reading is wrong, and the readings of a picture from before the end count. So a picture is taken at 7:55 and one at 9:05. They stay outside git ([RUN-8](../../../standards/experiments.md#run-8)). The same speed is used in all runs, on the current build.

Each wrong reading has its own way out in [tries.md](../../../projects/ror-missions/tries.md), so the results name each of them, whatever the outcome is.

Before the first run that counts, the map may be played to see whether it loads and its lines show. That run counts for nothing. When the map has to change after it, this plan is changed too, before any run that counts.

The answer holds for a garrison with a Barracks. It does not say which of its objects keeps it in the game.

## Deviations
