# EXP-20261225-05: In AoE2 DE, can a program outside the game lead units through files, with orders that arrive within half a game second?

- Searched: file, xsOpenFile, read, order, outside, connection, delay, tick, speed 8
- Found: [F-0027](../../findings/F-0027-script-writes-each-second.md) shows that a script writes a file while the match runs, and [F-0019](../../findings/F-0019-script-can-read-the-winner.md) that one writes at the end. Nothing says whether a script sees a file that changes during the match, or how late an order is.
- Attempt: 1
- Main measure: for each speed, how many of 300 orders from outside move their unit at most 0.5 game seconds after the script wrote the state that the order answers. An order that never arrives counts as late
- Pass: at least 285 of 300 at speed 2, and at least 285 of 300 at speed 8
- Fail: fewer than 285 at both speeds, also when the script never sees the changed file
- Undecided: 285 or more at only one speed, or a match is missing
- Stop: after 4 matches that count, 2 at each speed
- Review: not yet passed. An independent agent read it on 2026-12-25, before any match. Three points block: a scout must stand before its order, or an old walk counts as the answer. The state file must be as large as that of a real match. A pass says nothing yet about the time that the brain needs to think. Nothing has changed yet

## Method

Build 101.103.57257. A flat map of ours, the AI that does nothing on both sides, 660 game seconds. Player 1 has 20 scouts that stand far apart, on the stance that does not attack.

**One order:**

1. In each run of its fast rule, the script starts its file again and writes a number, the time of the game in thousandths of a second, and the place of each scout. Starting again keeps it under the limit of [F-0029](../../findings/F-0029-a-script-writes-one-mebibyte.md).
2. The program outside reads it. It writes the answer in a second file and then renames it, so that the script never sees half of one. The answer holds the number, a scout and a place 3 tiles away. In both files the number stands at the start and at the end, so that a half file is seen.
3. The script tries to read the answer in every run. When the number is new, it gives the order, and notes the first run in which the scout has moved. An order without movement after 2 game seconds is lost.

The outside orders come every 4 game seconds, 150 in a match. Between them, the script gives 150 orders by itself in the same way. They show the delay of the game alone. The results are kept in the memory of the script and written at the end.

**Why 0.5 seconds:** an archer shoots every 2 seconds, as the data of the game says. Half a second late leaves most of that time to walk. The number is our own judgement.

**Why 285 of 300:** when 98% of all orders are really in time, this passes nearly always. When 90% are, it passes in 1 of 1,000 tries. At exactly 95% it is a coin flip. Orders in one match are not independent, so both matches are also shown alone.

**Trials before it:** up to 5 matches to make both programs work. They are kept and do not count. After them nothing changes.

**Does not count and is played again:** a hang, or a match in which the game host was frozen. The third one ends the experiment as undecided.

**Also written down:** the middle delay and the slowest 5%, each part of the way, the runs of the rule in a game second, and the delay of the script's own orders at each speed.

## What follows

- **Pass:** a decision record for this connection. Quick skills are tested at speed 8, and once at speed 2.
- **Undecided, only speed 2 is quick enough:** the same connection. Quick skills are tested at speed 2, which takes about three times as long.
- **Fail:** the brain cannot give quick orders from outside. The owner gets the choice between a brain that only plans while a script in the game fights, and another connection.

**Time on the game host:** about 2.5 minutes for a match at speed 8, and 6.5 at speed 2. Together 18 minutes, and up to 30 for the trials.

## Deviations
