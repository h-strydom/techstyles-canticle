# Tests

### TST-1

Every fix carries a test that failed before it.

- Source: none that we opened
- Mark: our own judgement
- Check: planned (#4062): a `fix` commit without a test is refused. The reviewer runs the test on the old code and sees it fail.

### TST-2

In `tools/`, every public function and everything that reads or writes a file format has a test.

- Source: none
- Mark: our own judgement
- Check: reviewer

### TST-3

Test coverage is measured on changed lines only. There is no target for the whole repository.

- Source: [Inozemtseva and Holmes](https://cs.ubc.ca/~rtholmes/papers/icse_2014_inozemtseva.pdf): coverage is a weak sign of how many faults the tests find, and a poor target
- Mark: proven
- Check: planned (#4062). That ticket sets the pass mark.

### TST-4

A test that sometimes fails is a bug. Fix the cause. Tests are never repeated automatically until they pass.

- Source: none
- Mark: our own judgement
- Check: reviewer

### TST-5

Every problem solved in the AI stays as a saved situation that later versions must pass. Only the owner may remove one.

- Source: [SAGE](https://arxiv.org/abs/2609.36043), a preprint from another field: accepting changes on average score lets old problems return
- Mark: our own judgement
- Check: reviewer, until the first saved situations exist
