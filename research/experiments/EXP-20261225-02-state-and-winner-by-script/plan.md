# EXP-20261225-02: Does a script in the game give the state of both sides for every game second and the winner, so that a match between two computer players needs no other tool?

- Searched: xs, script, file, winner, victory, resign, recorded, replay, seed, repeat, identical, AoE2Control
- Found: [F-0019](../../findings/F-0019-script-can-read-the-winner.md) names the winner in the last tick, but only from single matches that ended by a cheat. [F-0018](../../findings/F-0018-the-games-ai-resigns.md) says that the computer player ends a match by resigning. [F-0023](../../findings/F-0023-identical-matches-differ.md) says that equal matches differ, but the old match tool may have added chance. Nothing says whether a file can hold each second, or whether the recording agrees.
- Attempt: 1
- Main measure: in how many of the two matches the file of the script is complete and agrees with the recording
- Pass: two of two
- Fail: none of two, or the two sources name different winners in any match
- Undecided: anything else, also fewer than two matches that count after 4 starts
- Stop: after 2 games that count, or after 4 started games
- Review: an independent reviewer, 2026-12-25. Changed: the state is compared with the page of the game, a match without a resignation does not count, a crash does, void is decided before the files are opened, the time between resignation and end may be 5 seconds, equal matches count once, and the files are copied before the next start.

## Method

The random map [canticle-match](game/canticle-match.rms) is the Arabia of the game with [our script](game/canticle-match.xs) in front. The script changes nothing in the match before the time limit. It writes to its own file.

- **Settings:** build 101.103.57257, Standard Game, Random Map, Tiny (2 player), both places "AI" on Extreme, both Franks, victory Conquest, standard resources, 200 population, normal reveal, cheats off, Record Game on. The match starts at speed 2.0 and is set to 8.0 by key within the first game minutes.
- **Time limit:** at 5400 game seconds the script writes a record (kind 1004) and declares player 1 the winner.
- **Second match:** "Play Again" on the page with the statistics. Before that, and before anything else is started, the file of the script and the recording are copied away and hashed.

**Complete** means: the file has at least one state record for each game second from 0 to the last one, and it can be read to its last byte.

**Agree** means all of this:

- In the last state record neither player is in the game any more. Its `xsGetVictoryPlayer()` is the winner by the script. In every record before that tick this function gives the leader by score, which is not used.
- The recording holds a resignation of exactly one player, and the other one is the winner by the recording. It is the same winner.
- The end in the file is 0 to 5 game seconds after the resignation in the recording. The exact difference is written down.
- For both players, units killed, buildings razed, and food, wood, stone and gold collected in the last state record equal the page with the statistics, after rounding, to 1.
- That page names the same winner. A picture of it is kept. If it is missing or cannot be read, the match does not count.

**What counts.** A match that reaches the time limit, or ends without a resignation in the recording, is reported but does not count, and another one is played. A match is `void` when the server froze or stopped the game, or when somebody gave input other than the speed keys and the camera. That is decided before the files are opened. A crash of the game counts as a match that is not complete. If the seed and all state records of two matches are equal, they count as one, and the result is undecided.

**Leader or winner.** For each match, `xsGetVictoryPlayer()` in the last record and in the one before are written down. If they are equal in both matches, only the trial before this plan tells the winner from the leader, and the result says so.

**Also written down, without a mark:** what repeats between the two matches. That is the seed, the start of both sides, the first second in which the state differs, the times of the ages, the winner and the length. Two matches are only an example. Also the time on the clock for each match, for planning.

This does not test whether the script changes how the computer players play. It says nothing about strength.

## Deviations

- Both matches ran at speed 8 from the first tick, not from 2.0 with a key. "Play Again" had kept the speed of the trial before them. The key for faster was still pressed and changed nothing.
- The plan was not on the exchange repository before the matches, as RUN-2 asks. It was only committed here. The recording of match 1 carries a time 4 seconds after that commit.
- The file of the script was also read while each match ran, to follow it.
