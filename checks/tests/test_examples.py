"""CHK-5: each rule that a check guards has an example, and the example is refused."""

import pytest

from breaking import files, python_code, records, scripts, studies
from breaking.example import EXAMPLES, Example
from checks.command import run_checks
from checks.registry import CHECKS
from repo import Repo, everything

CHECK_BY_NAME = {check.name: check for check in CHECKS}
MODULES = (files, python_code, records, scripts, studies)


@pytest.mark.parametrize("example", EXAMPLES, ids=[example.name for example in EXAMPLES])
def test_example_is_refused(example: Example, records: Repo) -> None:
    example.break_it(records)
    problems = run_checks(everything(records), [CHECK_BY_NAME[example.check]], print)
    refusals = [problem for problem in problems if problem.rule == example.rule and example.says in problem.message]
    assert refusals, problems
    for refusal in refusals:
        print(refusal)
        assert refusal.path


def test_every_check_has_an_example() -> None:
    guarded = {(rule, check.name) for check in CHECKS for rule in check.rules}
    covered = {(rule, example.check) for example in EXAMPLES for rule in (example.rule, *example.also)}
    assert covered == guarded
    assert {example.break_it.__module__ for example in EXAMPLES} == {module.__name__ for module in MODULES}
