"""WRI-2 and WRI-3: a rule stands in one place, and the check that it names exists and guards it."""

import re
from collections.abc import Iterator

from checks.context import Context
from checks.problem import Problem

FILE = re.compile(r"standards/[\w-]+\.md")
RULE = re.compile(r"### (?P<id>[A-Z]{2,3}-\d{1,2})$")
CLAIM = re.compile(r"(?:in place|locked) \((?P<names>[^)]*)\)", re.IGNORECASE)


def _check_claim(context: Context, rule: str, line: str) -> Iterator[str]:
    for claim in CLAIM.finditer(line):
        for name in (match[1] for match in re.finditer(r"`([^`]*)`", claim["names"])):
            if rule not in context.claims.get(name, frozenset()):
                wrong = "guards other rules" if name in context.claims else "does not exist"
                yield f"{rule}: The check `{name}` {wrong}. Correct the rule or the check."


def check(context: Context) -> Iterator[Problem]:
    """Check the rules in standards/."""
    places: dict[str, str] = {}
    for path, text in context.tree.ours(".md"):
        rule = ""
        for number, line in enumerate(text.splitlines(), start=1) if FILE.fullmatch(path) else ():
            heading = RULE.match(line)
            if heading:
                rule = heading["id"]
                if rule in places:
                    wrong = f"The id {rule} is used twice, first in {places[rule]}. A rule stands in one place."
                    yield Problem(path, number, "WRI-2", wrong)
                places[rule] = f"{path}:{number}"
            elif rule and line.startswith("- Check: "):
                for wrong in _check_claim(context, rule, line):
                    yield Problem(path, number, "WRI-3", wrong)
