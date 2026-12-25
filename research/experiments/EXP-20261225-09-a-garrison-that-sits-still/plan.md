# EXP-20261225-09: In Return of Rome, does a garrison without villagers stay at its posts, fight back and count as a player?

- Searched: garrison, sit still, idle, explore, defeated, victory, last enemy, Priest, variable, Return of Rome
- Found: [F-0016](../../findings/F-0016-houses-and-walls-do-not-keep-a-player.md) says what does not keep a player alive, and not what does. [F-0002](../../findings/F-0002-header-byte-ends-a-ror-mission.md) says that a mission can go on after the last enemy, from one converter, and does not fit well with the first. [F-0017](../../findings/F-0017-empty-player-gets-a-town.md) is about a player without any object.
- Attempt: 1
- Main measure: in how many of three valid runs all readings in the table below are as expected
- Pass: three of three
- Fail: the same reading is wrong in two or three of the three runs
- Undecided: anything else
- Stop: after 3 valid runs, or after 5 runs in total
- Review: passed on the second look, 2026-12-25, before any match, by an independent agent that did not write the plan. The first look blocked it on the readout and on readings that are missing after an early end

## Method

The map is [try 2](../../../projects/ror-missions/tries.md) of the missions project. `uv run ror-missions try 2 FOLDER` makes it from the commit of this plan, and prints its SHA-256: `0e06d9e2efe5e7417e66e0d94fe9217e09b090021e5a2e50153d8c1df8436f06`. All runs use that file.

- Player 1 is a person who does nothing. He owns a Town Center and one Clubman.
- Player 2 is the garrison: three posts, a, b and c, with 2 Clubmen each, a Barracks, 2 Sentry Towers and a piece of wall. It has no villager and no resources.
- Player 3 has 2 Priests, a Granary and a Storage Pit, as the player has at the start of Opening Moves.
- Both use [still.per](../../../projects/ror-missions/src/ror_missions/scripts/still.per), which gives no order at all. They are allies.

At 5:10 a trigger sends the Clubman of player 1 to post a. At 8:00 a trigger kills everything of players 2 and 3. Triggers count, and [three numbers on the screen](../../../projects/ror-missions/tries.md#how-to-read-the-numbers) show the readings. A 9 means "not measured".

| Reading | Expected | What it shows |
|---|---|---|
| `a 5:00`, `b 5:00`, `c 5:00` | 2, 2, 2 | nobody leaves a post |
| `priests 5:00` | 2 | the same for the others |
| `attacker dead 7:00` | 1 | those at post a fight back. One Clubman loses against two that fight |
| `b 7:00`, `c 7:00` | 2, 2 | the others do not run to help |
| `garrison out 7:45`, `priests out 7:45` | 0, 0 | neither is defeated, so both count as players |
| `all out 8:20` | 1 | the last enemy is gone |
| The message at 9:00 | it comes | the mission goes on after the last enemy |

`a 7:00` is written down and decides nothing.

**When the game ends early**, the run is valid, and every reading that was not taken counts as wrong. That is a 9, and also a number that no picture shows. So an end before 7:45 never reads as "not defeated". The page at the end of the game, which names who was defeated, is photographed too, and the results say which player it was.

A run is not valid only when the game showed a message about a script, or when it crashed.

All runs are played at the game's normal speed, 1.7, on the current build, 101.103.57257. A picture is taken at 5:05, 7:05, 7:55 and 9:05, and at each unexpected end. The readings up to 7:45 are taken from the last picture before 8:00, because a defeated player may lose his number. The pictures stay outside git ([RUN-8](../../../standards/experiments.md#run-8)).

Each wrong reading has its own way out in [tries.md](../../../projects/ror-missions/tries.md), so the results name each of them, whatever the outcome is.

**A rehearsal comes first**, and counts for nothing. It shows that the map loads, and that the three numbers begin with 1 and change as described. It also shows that the mission does not end by itself before 8:00. When the map has to change after it, this plan and its hash are changed too, before any run that counts.

The answer holds for a garrison with a Barracks. It does not say which of its objects keeps it in the game.

## Deviations
