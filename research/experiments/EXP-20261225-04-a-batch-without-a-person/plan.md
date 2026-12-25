# EXP-20261225-04: Does the match runner play a batch without a person, and does it name the right winner, also when player 2 wins?

- Searched: matches, runner, batch, winner, victory, player 2, resign, unattended, seed
- Found: [F-0027](../../findings/F-0027-script-writes-each-second.md) shows the way for two matches that were started by hand, and player 1 won both. [F-0019](../../findings/F-0019-script-can-read-the-winner.md) names the winner from single matches that ended by a cheat. Nothing says whether a batch runs without a person, or whether a real win of player 2 is seen. [EXP-20261225-03](../EXP-20261225-03-a-batch-without-a-person/results.md) asked the same and was not decided, because the file of the script stopped at 1 MiB ([F-0029](../../findings/F-0029-a-script-writes-one-mebibyte.md)). The script and the runner changed since then.
- Attempt: 2 of EXP-20261225-03
- Main measure: in how many of the matches that reached an end, void ones included, the line of the runner is the right one. The right line names the winner that a reader finds on the last two pages of the game. For a match that reached the limit it is `draw`, whatever the pages show
- Pass: in all of them. Nobody had to help. Every batch that was due finished with its full number of matches that are not void. At least one match was won by player 2: the reader names Mongols, the line says `win` and 2, and the limit was not reached. The line of the batch with the limit says `time limit` and `draw`, with no winner
- Fail: a line names another winner than the reader, or names one for a match that reached the limit, or says `sources disagree` or `wrong settings`. Fail goes before undecided
- Undecided: anything else, also when a line says `incomplete` or `left`, when a line says `hang` and the stored file is over 1,048,276 bytes or ends in half a record, when somebody had to help, when the pages of a match disagree or one is missing, when the match of the batch with the limit ends before it, or when player 2 won no match
- Stop: each batch after its number of matches that are not void, or at its third void match. That is at most 7 matches that count
- Review: an independent agent that did not write the plan, 2026-12-25, for the first attempt and again for this one. Changed for this one: `left` is no longer left out, a `hang` with a full or cut file is undecided, every batch has to finish, fail goes before undecided, and the lines decide whether the third batch is due.

## Method

Build 101.103.57257, with [the runner](../../../tools/matches/README.md) as it is committed before this plan. All settings are in the batch files, and the rest is what the runner checks as standard. In all of them player 1 is Britons and player 2 is Mongols, so that a mixed up side can be seen.

1. [four.json](four.json): 4 matches of the game's own AI on Extreme against itself.
2. [limit.json](limit.json): 1 match of the same, with a time limit of 600 seconds. Known matches of this AI take about 3000.
3. [two-weaker-first.json](two-weaker-first.json): 2 matches, only when the first batch finished and no line of it says `win` and 2. The game has one difficulty for both players. So player 1 gets the older AI "CD version", which is expected to be weaker.

**The reader** is a fresh agent. It gets only the pictures that the runner stored, under neutral names: the page that says "victorious" or "defeated" to player 1, and the page with the statistics, where a crown marks the winner. It writes down the civilisation beside the crown. Its answers are stored before anybody gives it the lines.

**Only a `hang`** without any sign of an end is left out of the main measure. All matches are reported, void ones with their reason and pictures.

**Without a person** means that nobody clicks, types or changes a file of the game from the first call of a batch to its end. The runner is called again and again with `--minutes`, because the agent that starts it cannot keep a command open for long. Between two calls nobody touches the game.

**No repairs.** When the runner, its references or a batch file change after the first call, or an unknown screen needs a person, this attempt ends as undecided, or as fail when a fail was already seen. A new attempt gets a new plan.

**Also written down, without a mark:** the size of the file of the script, the time on the clock and the matches in an hour, the lengths, the seeds, whether each match ended by a resignation or without one, and all notes. Only the kind of win that was seen is claimed. This says nothing about strength.

## Deviations

- At 09:05 on the same day, before this plan was committed, a trial of the runner had already ended with a win of player 2: against an AI of ours that does nothing, after 1948 s, without a resignation in the recording. It was not planned, and the plan should have named it.
- The answers of the reader were not stored before the lines were there. The reader never got a line, but its table was put in the results only after the review.
- The raw files of that trial, `idle-001`, with their SHA-256 (RUN-8), because F-0030 uses it: `idle-001-state.xsdat` 5c922755336015600102e76482a7771bf3e18932bf4c26c41ecde757e38c1274, `idle-001-match.aoe2record` bab8fd723d22592181bd048f0e7382929e795bbd8f5c85135ee9e62da32c267d, `idle-001-end.png` 7e5d877e07aa4f8c9a19ad9e6964f9a891f071731d94bd464255acd9b548a196, `idle-001-statistics.png` b44939c31c76fd1bac7329d291a05e28efd60570142d6803d244de7bf1d11964.
