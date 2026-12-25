# Experiments and matches

Forms: [plan](templates/experiment-plan.md), [results](templates/experiment-results.md), [playtest note](templates/playtest-note.md), [line of a match](templates/match.schema.json). Why they look like this: [decision 0009](decisions/0009-research-records.md).

### RUN-1

Each experiment has one folder: `research/experiments/EXP-YYYYMMDD-NN-slug/`, with `plan.md` and later `results.md`. Failed and abandoned experiments stay. Results may be corrected while they are `proposed`, and not after they are `accepted`.

Two branches can take the same number. The plan without matches then moves to the next free one. When both have matches, both stay, and one says so under Deviations: `- Same number as EXP-YYYYMMDD-NN-slug`.

- Source: none
- Mark: our own judgement
- Check: in place (`experiments`), over all commits

### RUN-2

A match that will count as evidence does not start without a committed plan. The owner may always play. That gives a playtest note ([RUN-9](#run-9)). A date in git can be invented, so the plan goes to the exchange repository before the first match.

- Source: [Center for Open Science](https://www.cos.io/initiatives/prereg)
- Mark: common practice
- Check: in place (`experiments`): each stored match, and the results, name a commit in which the plan was complete, and that commit is at most one day later than the date of the matches. A reviewer looks at the exchange. The first match runner must refuse to start without such a commit.

### RUN-3

A plan names one main measure, and says what counts as pass, fail and undecided, and when it stops. Once matches start, only its Deviations section, the last one, may grow.

- Source: [Center for Open Science](https://www.cos.io/initiatives/prereg)
- Mark: common practice
- Check: in place (`experiments`): the plan is still the one in the commit that the matches name. A reviewer judges the rules in it.

### RUN-4

Each match record holds what is needed to run it again: game and build, version of both players, map, settings, seed if the game allows one, plan commit, result and length. A machine writes one line for each match in `matches-YYYYMMDD.jsonl`, beside the plan. A recording belongs to one match only, and so does every other file except a picture (`.png`, `.jpg`). A stored line is never changed or removed.

- Source: [NeurIPS checklist](https://neurips.cc/public/guides/PaperChecklist), [AAAI checklist](https://aaai.org/conference/aaai/aaai-23/reproducibility-checklist/)
- Mark: common practice
- Check: in place (`experiments`)

### RUN-5

A claim about strength needs enough games. This many show that a player wins more than half:

| True win rate | Games |
|---|---|
| 70% | about 40 |
| 60% | about 170 |
| 55% | about 650 |

This allows a 5% chance of a false success and a 20% chance of missing a true one. Comparing two versions through their results against the same opponents takes about four times as many. Ten games prove little: 7 wins of 10 fits a true rate from 40% to 89%.

- Source: our own calculation (exact binomial, one-sided)
- Mark: proven
- Check: reviewer

### RUN-6

Do not stop early because the score looks good. The plan fixes the number of games, or uses a sequential test, which is made for looking after each game.

- Source: [Johari et al.](https://arxiv.org/abs/1512.04922), [Fishtest mathematics](https://official-stockfish.github.io/docs/fishtest-wiki/Fishtest-Mathematics.html)
- Mark: proven
- Check: reviewer

### RUN-7

Compare two versions under equal conditions: same maps, seeds and opponents, each played from both sides.

- Source: [Fishtest mathematics](https://official-stockfish.github.io/docs/fishtest-wiki/Fishtest-Mathematics.html), which counts pairs of games in chess
- Mark: common practice
- Check: reviewer

### RUN-8

Recordings and raw logs stay outside git and are never overwritten. The line of each match lists their names and SHA-256 hashes. That is what shows a changed file. A match that counts names its recording or a file that its script wrote, and that file is not empty. Pictures and notes alone prove no match.

- Source: none
- Mark: our own judgement
- Check: in place (`experiments`) for the hashes, and in place (`languages`) for recordings and logs in git. A reviewer looks at the files outside.

### RUN-9

A playtest note, `research/playtests/PT-YYYYMMDD-NN.md`, records what one person saw. It judges how the game feels to the owner, and it can start a question or a test. It never proves strength.

- Source: [ACM SIGSOFT, engineering research](https://www2.sigsoft.org/EmpiricalStandards/docs/standards?standard=EngineeringResearch) warns against relying only on opinions
- Mark: common practice
- Check: reviewer
