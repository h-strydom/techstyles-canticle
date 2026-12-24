# The research cycle

### RES-1

Every question follows the same steps:

1. Write the question.
2. Look up what is known ([RES-2](#res-2)).
3. Write the plan and its pass mark ([RUN-3](experiments.md#run-3)).
4. A fresh reviewer attacks the plan ([RES-3](#res-3)).
5. Build and run.
6. Review the result against the plan.
7. Record the finding ([FND-1](findings.md#fnd-1)) and report it.

- Source: [Peffers et al.](https://arxiv.org/pdf/2006.02763) for the frame, [Center for Open Science](https://www.cos.io/initiatives/prereg) for the plan before the data
- Mark: common practice
- Check: in place (`experiments`) for steps 2, 3 and 7: the lines in the plan, and the finding in the results. A reviewer checks the rest.

### RES-2

Before a new experiment, [search the findings](../research/findings/README.md#search). The plan lists the search words, what was found, and why that does not answer the question.

- Source: none
- Mark: our own judgement
- Check: in place (`experiments`) for the three lines. A reviewer repeats the search with other words.

### RES-3

Before the first match, a reviewer who did not write the plan tries to break it. The plan records who, and what changed. Until then it says `Review: not yet`.

- Source: [Registered Reports](https://www.cos.io/initiatives/registered-reports): method reviewed before data
- Mark: common practice
- Check: in place (`experiments`): the plan that the matches name has a review. A reviewer looks at who did it.

### RES-4

After five tries at one idea, stop and write a finding. With enough tries, luck passes any test. A later try names the first one, such as `Attempt: 2 of EXP-YYYYMMDD-NN`.

- Source: [Fishtest FAQ](https://official-stockfish.github.io/docs/fishtest-wiki/Fishtest-FAQ.html): about 4 or 5 tries for one idea
- Mark: common practice
- Check: in place (`experiments`) for the number, and that no two tries share one. A reviewer looks for an old idea that calls itself new.

### RES-5

An agent that tunes the AI cannot read the held-back maps. It cannot change a pass mark, a test, a plan or a finding.

- Source: [EvilGenie](https://arxiv.org/abs/2511.21654): coding agents do game their tests
- Mark: our own judgement
- Check: reviewer. Tuning does not start before the agent is locked out.

### RES-6

The thesis is built from the records. Its numbers come from stored results and are never typed. The build fails on a finding that is refuted or superseded.

- Source: [Quarto manuscripts](https://quarto.org/docs/manuscripts/) for one method
- Mark: our own judgement
- Check: reviewer, until the thesis has a build
