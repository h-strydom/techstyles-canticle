# EXP-20261225-05: In AoE2 DE, can a program outside the game lead units through files, with orders that arrive within half a game second?

- Searched: file, xsOpenFile, read, order, outside, connection, delay, tick, speed 8
- Found: [F-0027](../../findings/F-0027-script-writes-each-second.md) shows that a script writes a file while the match runs, and [F-0019](../../findings/F-0019-script-can-read-the-winner.md) that one writes at the end. Nothing says whether a script sees a file that changes during the match, or how late an order is.
- Attempt: 1
- Main measure: for each speed, how many of 300 orders from outside move their unit at most 0.5 game seconds after the script wrote the state that the order answers. An order that never arrives counts as late
- Pass: at least 285 of 300 at speed 2, and at least 285 of 300 at speed 8
- Fail: fewer than 285 at both speeds, also when the script never sees the changed file
- Undecided: anything else, such as 285 or more at only one speed, or a match that is missing
- Stop: after 4 matches that count, 2 at each speed
- Review: not yet passed. An independent agent read it on 2026-12-25, before any match. Three points block: a scout must stand before its order, or an old walk counts as the answer. The state file must be as large as that of a real match. A pass says nothing yet about the time that the brain needs to think. Changed since then, and not looked at again: only a standing scout gets an order, and each scout is named. The state has the size of a full match. The time left for the brain is reported. The limit of 1 MiB is an open point and no longer claimed as solved. Each result has its consequence, and the difficulty is named

## Method

Build 101.103.57257. A flat map of ours, the AI that does nothing on both sides, difficulty Extreme as in all matches of the runner so far, 660 game seconds. Player 1 has 20 scouts on the stance that does not attack, each at least 8 tiles from the next.

**The road is still open.** This plan assumes that the answer comes in a second file. A trial of its own looks at which roads into a running script exist at all. Its answer goes in here before the reviewer looks again. The measure and the marks stay the same for every road.

**One order from outside:**

1. In each run of its fast rule, the script writes a state with a number, the time of the game in milliseconds, and 6 numbers for each of 400 objects, about 10 kB. That is our estimate for two full populations. The scouts are among them, and the rest is filled up. Every 4 game seconds the state asks for an order for one scout.
2. The program outside reads and checks the whole state. It writes the answer in another file and then renames it: the number of the state, the scout, and a place 3 tiles away. In both files the number stands at the start and at the end, so that a half file is seen.
3. The script looks for the answer in every run. When the number is new, it gives the order, and notes the first run in which the scout has moved. An order without movement after 2 game seconds is lost.

**Who gets which order:** scouts 1 to 10 take turns with the orders from outside, and 11 to 20 with orders that the script gives by itself, 2 seconds after each one from outside. So each scout gets an order every 40 seconds, and 150 of each kind fit in a match. The script's own orders show the delay of the game alone.

**A scout must stand:** the state asks only for a scout that has not moved for 5 game seconds. If one still moves when its turn comes, the match does not count, because an old walk could pass for an answer.

**The files:** a script writes only the file with the name of its map ([F-0027](../../findings/F-0027-script-writes-each-second.md)). The state has to start that file again in each run, or it is full after about 100 runs. Two things follow, and the trials look at them first:

- Whether starting again avoids the limit of 1 MiB is not known. [F-0029](../../findings/F-0029-a-script-writes-one-mebibyte.md) names it as not tested.
- It also removes the record that the runner needs. So the script keeps its results in memory and writes them at the end, and the runner has to accept that for this test.

**Why 0.5 seconds:** an archer shoots every 2 seconds, as the data of the game says. Half a second late leaves most of that time to walk. The number is our own judgement.

**What it leaves for the brain:** 0.5 game seconds are 250 ms on the clock at speed 2, and 62 ms at speed 8. At speed 8 a script runs only about every 130 game milliseconds, so there are three or four runs in that time, and some go to giving the order and seeing the movement. The program here does not think. So the results give, for each speed, how many milliseconds on the clock lie between the state being read and the last moment at which an answer is still in time: the middle one, and the shortest 5%.

**Why 285 of 300:** when 98% of all orders are really in time, this passes nearly always. When 90% are, it passes in 1 of 1,000 tries. At exactly 95% it is a coin flip. Orders in one match are not independent, so both matches are also shown alone.

**Trials before it:** up to 5 matches to make both programs work. They are kept and do not count. After them nothing changes.

**Does not count and is played again:** a hang, a scout that did not stand, or a match in which the game host was frozen. The third one ends the experiment as undecided.

**Also written down:** the middle delay and the slowest 5%, each part of the way, the time between two runs of the rule, and the delay of the script's own orders at each speed.

## What follows

- **Pass:** a decision record for this connection. It names the time left for the brain. A brain that needs longer cannot give quick orders at that speed, although this test passed.
- **Only speed 2 passes:** the same connection. Everything that needs quick orders is tested at speed 2, where a long match takes almost four times as long.
- **Only speed 8 passes:** nobody expects that, so something in the test is wrong. No decision before it is explained.
- **Fail:** the brain cannot give quick orders from outside. The owner gets the choice between a brain that only plans while a script in the game fights, and another connection.

**Time on the game host:** about 2.5 minutes for a match at speed 8, and 6.5 at speed 2. Together 18 minutes, and up to 30 for the trials.

## Deviations
