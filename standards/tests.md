# Tests

### TST-1

Every fix carries a test that failed before it.

- Source: none that we opened
- Mark: our own judgement
- Check: in place (`commits`): a `fix` commit without a test is refused. The reviewer runs the test on the old code and sees it fail.

### TST-2

In `tools/`, every public function and everything that reads or writes a file format has a test.

- Source: none
- Mark: our own judgement
- Check: reviewer

### TST-3

Test coverage is measured on changed lines only. At least 90% of them must run in the tests. There is no target for the whole repository.

- Source: [Inozemtseva and Holmes](https://cs.ubc.ca/~rtholmes/papers/icse_2014_inozemtseva.pdf): coverage is a weak sign of how many faults the tests find, and a poor target. [Google](https://testing.googleblog.com/2020/08/code-coverage-best-practices.html) calls 90% for each change a reasonable lower limit. That number is a judgement.
- Mark: proven
- Check: in place (`tests`) for Python and TypeScript

### TST-4

A test that sometimes fails is a bug. Fix the cause. Tests are never repeated automatically until they pass.

- Source: none
- Mark: our own judgement
- Check: reviewer

### TST-5

Every problem solved in the AI stays as a saved situation that later versions must pass. Only the owner may remove one.

- Source: [SAGE](https://arxiv.org/abs/2609.36043), a preprint from another field: accepting changes on average score lets old problems return. It also happened in the owner's [older projects](../research/old-findings.md#lessons-on-method).
- Mark: our own judgement
- Check: reviewer, until the first saved situations exist

### TST-6

A TypeScript test is never switched off or left as the only one that runs, and each one expects something.

A test for Windows only is written as a plain `if (process.platform === "win32")` around it, and the reviewer looks at it.

- Source: [oxlint, vitest rules](https://oxc.rs/docs/guide/usage/linter/rules)
- Mark: our own judgement
- Check: in place (`ts-lint`, `tests`): the linter and a reading of the test files refuse the ways to switch a test off, and the run of the tests refuses one that did not run
