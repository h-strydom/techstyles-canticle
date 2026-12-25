# EXP-20261225-05: In AoE2 DE, can a program outside the game lead units through files, and do its orders arrive within half a game second when it thinks for 50 ms?

- Searched: file, xsOpenFile, read, order, outside, connection, delay, tick, speed 8
- Found: [F-0027](../../findings/F-0027-script-writes-each-second.md) shows that a script writes a file while the match runs, and [F-0019](../../findings/F-0019-script-can-read-the-winner.md) that one writes at the end. Nothing says whether a script sees a file that changes during the match, or how late an order is. Trials of 2026-12-25 do, and they were seen before this plan was final. They stand under Method
- Attempt: 1
- Main measure: at speed 2, how many of 300 orders from outside move their unit at most 0.5 game seconds after the script wrote the state that the order answers. The program outside waits 50 ms on the clock before each answer. An order that never arrives counts as late. The same number at speeds 4 and 8 does not decide
- Pass: at least 285 of 300
- Fail: fewer than 285 of 300
- Undecided: one of the two matches at speed 2 is missing
- Stop: after 6 matches that count, 2 at each of the speeds 2, 4 and 8
- Review: passed on the second look, 2026-12-25, before any match that counts, by an independent agent that did not write the plan. The first look blocked it on three points. Changed: only a standing scout gets an order, and each scout is named. The state has the size of a full match. The answer includes 50 ms of thinking, and the time left is reported. After trials, speed 2 alone decides and speed 4 is new. The limit of 0.5 s and the 285 are older than the trials. The trials make a pass likely, so what is new is mostly the time left and the speed for tests. Scripts, batches, reader and deviations were looked at on the same day by the same reviewer, before any match that counts, and it may be played. In the trial at speed 2 that used this script, 149 of 150 orders were in time, and at speed 8 none of 16. So a pass is expected. Set before the matches: a match in which no order at all arrived says that the program outside did not run, and does not count, unless its own output shows that it answered. The match also does not count when the runner noted another speed than the batch asks for. The reader does not know these two rules yet, and has to before it judges

## Method

Build 101.103.57257. A flat map of ours, the AI that does nothing on both sides, difficulty Extreme as in all matches of the runner so far, 690 game seconds. Player 1 has 20 scouts on the stance that does not attack, each at least 8 tiles from the next.

**What was known before this plan was final.** Trials on the branch `4077-own-tests` looked for a road into a running script. They were not planned, and are no evidence. We calculated their numbers again from their records:

- A script can open a file by its name while the match runs, and sees each new version that is put in its place by renaming.
- From writing a state of 13 kB to seeing the scout move took 96 to 102 game milliseconds at speed 2 (55 orders), and 384 to 408 at speed 8 (66 orders). The program outside did not think.
- A script runs about every 16 ms on the clock, whatever the speed. That is 33 game milliseconds at speed 2, 65 at speed 4, and 130 at speed 8.
- Every way takes at least three runs: one until the answer is read, and two until the scout is seen moving. A script that gives the order by itself also needs these two.
- An old file with orders of an earlier match lost about the first 45 orders of one trial.

**One order from outside:**

1. In each run of its fast rule, the script begins its file again and writes a state: the mark of the match (its seed), a number, the time of the game in milliseconds, and 8 numbers for each of 400 objects, about 13 kB. That is our estimate for two full populations. The script reads them in each run from 400 real objects: the 20 scouts and 380 other units, 190 for each player, that stand still far from the scouts on the stance that does not attack. From second 60 on, every 4 game seconds the state asks for an order for one scout.
2. The program outside reads and checks the whole state, and waits 50 ms. Then it writes the answer in another file and renames it: the mark of the match, the number of the state, the scout, and a place 3 tiles from where the scout stands. In both files the number stands at the start and at the end, so that a half file is seen.
3. The script opens the file with the answer in every run. When the mark is that of this match and the number is new, it gives the order, and notes the first run in which the scout has moved. An order without movement after 2 game seconds is lost.

**Who gets which order:** scouts 1 to 10 take turns with the orders from outside, and 11 to 20 with orders that the script gives by itself, 2 seconds after each one from outside. So each scout gets an order every 40 seconds, and 150 of each kind fit in a match. The script's own orders show the delay of the game alone.

**A scout must stand:** the state asks only for a scout that has not moved for 5 game seconds. If one still moves when its turn comes, the match does not count, because an old walk could pass for an answer.

**The files:** a script writes only the file with the name of its map ([F-0027](../../findings/F-0027-script-writes-each-second.md)). It begins this file again in each run. In the trials that kept it far below the 1 MiB of [F-0029](../../findings/F-0029-a-script-writes-one-mebibyte.md). It also removes the state of each second, so the batch says `"state_each_second": false`. The results stay in the memory of the script, and it writes them at the end. The program outside removes an old file with orders before the match.

**Why from second 60:** the runner sets the speed with keys after the start. The script also notes the time between two runs, which shows the speed.

**Why 0.5 game seconds:** an archer strikes every 2 seconds and stands 0.35 of them. That leaves 1.65 seconds to walk, and an order that is half a second late still leaves 70% of it. In half a second a soldier on foot also walks about half a tile, and that is how close the archers in [the goal](../../../ai/goal.md) come to the villagers. This is a need in the game, so it is the same at every speed. It is our own judgement, and it was the mark before the trials.

**Why 50 ms of thinking:** without it, the test would pass a brain that has no time to think. A brain has to read 400 objects and compare two armies. 50 ms is our guess for a plain program, and nobody has measured it. The results also give the time that was left: how many milliseconds on the clock the answer could have come later and still be in time, the middle one and the shortest 5%.

**Why speed 2 decides:** it is the slowest that the runner sets, and the closest to how a person plays. Speeds 4 and 8 only make tests shorter. From the trials we expect about 0.2 game seconds at speed 2, 0.4 at speed 4 and 0.8 at speed 8. So speed 8 will probably miss the mark. We do not move the mark for that, because at speed 8 the brain would have only about 15 ms.

**Why 285 of 300:** when 98% of all orders are really in time, this passes nearly always. When 90% are, it passes in 1 of 1,000 tries. At exactly 95% it is a coin flip. Orders in one match are not independent, so both matches are also shown alone.

**Trials before it:** up to 5 more matches to make both programs work. They are kept and do not count. After them nothing changes.

**Does not count and is played again:** a hang, a scout that did not stand, or a match in which the game host was frozen. The third one ends the experiment as undecided.

**Also written down:** the middle delay and the slowest 5%, each part of the way, the time between two runs of the rule, and the delay of the script's own orders at each speed.

## What follows

- **Pass:** a decision record for this connection. It names the time that the brain has.
- **The speed for tests:** everything that needs quick orders from outside is tested at the highest speed at which this speed and all lower ones reach 285 of 300. Skills that a script leads by itself are not bound by that.
- **Fail:** the brain cannot give quick orders from outside. When the time left shows that a shorter thinking time would have passed, the owner hears that first. Otherwise the owner gets the choice between a brain that only plans while a script in the game fights, and another connection.

**Time on the game host:** about 6.5 minutes for a match at speed 2, 4 at speed 4, and 2.5 at speed 8. Together 26 minutes, and up to 30 for the trials.

## Deviations

Before the matches that count:

- Three of the five trials were played: two at speed 8, of which the first is void because the runner could not read its records, and one at speed 2 over the full length. Speed 4 was not tried.

During the matches that count:

- The computer was shared. Tests of other work ran beside the matches, with 10 to 38 processes on average that wanted to run on 12 cores (load average over one minute, from 17:29 on). For the matches before that, we have only averages over 15 minutes, from 14 to 19. The matches at speed 4 were played at the highest load. No match was repeated for it.
- The program outside prints its counts for each match since 9960a31, and the reader leaves out what the review asked for. Both were changed before the first match that counts.
