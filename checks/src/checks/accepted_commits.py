"""Published commits that break a rule and that the gate accepts, because a published commit is never made again.

Add one only after it was pushed: the whole hash, and why it is accepted. A secret in it must be changed first.
"""

from collections.abc import Iterable

from checks.history import Commit
from checks.problem import Problem

ACCEPTED: dict[str, str] = {}
FILE = "checks/src/checks/accepted_commits.py"


def apply(problems: Iterable[Problem], commits: Iterable[Commit]) -> list[Problem]:
    """Take away the problems of accepted commits, and report an entry that accepts nothing."""
    names = {commit.hash: commit.name for commit in commits if ACCEPTED.get(commit.hash, "").strip()}
    left = [problem for problem in problems if problem.path not in names.values()]
    broken = {problem.path for problem in problems}
    for accepted in ACCEPTED:
        if names.get(accepted) not in broken:
            text = f"{accepted[:10]} needs a whole hash, a reason, and a problem that it accepts. Correct or remove it."
            left.append(Problem(FILE, 1, "CHK-4", text))
    return left
