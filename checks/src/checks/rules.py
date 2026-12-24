"""WRI-2 and WRI-3: each rule has one id, all its parts, and a check that really exists."""

import re
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass

from checks.context import Context
from checks.markdown import links, prose
from checks.problem import Problem

FOLDER = "standards/"
INDEX = f"{FOLDER}README.md"
ID = r"[A-Z]{2,3}-\d{1,2}"
RULE_HEADING = re.compile(rf"### (?P<id>{ID})$")
PART = re.compile(r"- (?P<name>Source|Mark|Check): (?P<text>\S.*)")
ROW = re.compile(r"\| (?P<first>[^|]+?) \| (?P<second>[^|]+?) \|")
CLAIM = re.compile(r"(?:in place|locked) \((?P<names>`[\w-]+`(?:(?:, | and )`[\w-]+`)*)\)", re.IGNORECASE)
NO_NAME = re.compile(r"(?:^|[.;] )(?:in place|locked)\b(?! \(`)")
PARTS = ["Source", "Mark", "Check"]


@dataclass(frozen=True)
class Rule:
    """One rule, as it stands in a file of standards/."""

    id: str
    path: str
    line: int
    parts: tuple[tuple[str, str], ...]

    def problem(self, rule: str, message: str) -> Problem:
        """Report a problem at this rule."""
        return Problem(self.path, self.line, rule, f"{self.id}: {message}")


@dataclass(frozen=True)
class Index:
    """The words and files that standards/README.md defines."""

    marks: frozenset[str]
    checks: frozenset[str]
    files: dict[str, str]


def _read_rules(path: str, text: str) -> Iterator[Rule]:
    found: list[tuple[str, int, list[tuple[str, str]]]] = []
    for number, line in enumerate(text.splitlines(), start=1):
        heading, part = RULE_HEADING.match(line), PART.match(line)
        if heading:
            found.append((heading["id"], number, []))
        elif part and found:
            found[-1][2].append((part["name"], part["text"].strip()))
    for rule, line, parts in found:
        yield Rule(rule, path, line, tuple(parts))


def _read_index(text: str) -> Index:
    tables: dict[str, list[tuple[str, str]]] = {}
    part = ""
    for line in text.splitlines():
        if line.startswith("## "):
            part = line.removeprefix("## ")
        elif match := ROW.match(line):
            tables.setdefault(part, []).append((match["first"], match["second"]))
    files = {prefix: link.target for first, prefix in tables.get("Files", []) for link in links(first)}
    marks, checks = (frozenset(first for first, _ in tables.get(name, [])[1:]) for name in ("Marks", "Checks"))
    return Index(marks, checks, files)


def _claimed(text: str) -> set[str]:
    return {name[1] for claim in CLAIM.finditer(text) for name in re.finditer(r"`([\w-]+)`", claim["names"])}


def _check_claims(context: Context, rule: Rule, text: str, words: frozenset[str]) -> Iterator[Problem]:
    lowered = text.lower()
    if not lowered.startswith(tuple(words)):
        yield rule.problem("WRI-3", f"The check must start with one of: {', '.join(sorted(words))}.")
    for ticket in (match[0] for match in re.finditer(r"planned(?: \(#\d+\))?", lowered)):
        if ticket not in words:
            yield rule.problem("WRI-3", f"`{ticket}` is not in the table of {INDEX}. Name a ticket that is still open.")
    if NO_NAME.search(lowered):
        yield rule.problem("WRI-3", "Name the check that does it, such as: in place (`size`).")
    claimed = _claimed(text)
    guards = {name for name, rules in context.claims.items() if rule.id in rules}
    for name in sorted(claimed - guards):
        what = "guards other rules" if name in context.claims else "does not exist"
        yield rule.problem("WRI-3", f"The check `{name}` {what}. Correct the rule or the check.")
    for name in sorted(guards - claimed):
        yield rule.problem("WRI-3", f"The check `{name}` guards this rule. Say so in its Check line.")


def _check_rule(context: Context, rule: Rule, index: Index) -> Iterator[Problem]:
    names = [name for name, _ in rule.parts]
    if names != PARTS:
        yield rule.problem("WRI-3", f"A rule has one each of {', '.join(PARTS)}, in this order. Found: {names}.")
        return
    parts = dict(rule.parts)
    if parts["Mark"] not in index.marks:
        yield rule.problem("WRI-3", f"The mark must be one of: {', '.join(sorted(index.marks))}.")
    if index.files.get(rule.id.partition("-")[0]) != rule.path.removeprefix(FOLDER):
        yield rule.problem("WRI-2", f"The table of files in {INDEX} does not give this id to this file.")
    yield from _check_claims(context, rule, parts["Check"], index.checks)


def _check_mentions(context: Context, rules: dict[str, Rule]) -> Iterator[Problem]:
    prefixes = {rule.partition("-")[0] for rule in rules}
    mention = re.compile(rf"(?<![\w-])(?:{'|'.join(sorted(prefixes))})-\d{{1,2}}(?![\w-])")
    for path, text in context.tree.ours(".md"):
        for number, line in prose(text):
            for unknown in sorted({match[0] for match in mention.finditer(line)} - rules.keys()):
                yield Problem(path, number, "WRI-2", f"There is no rule {unknown}.")
        for link in links(text):
            rule = rules.get(link.text)
            if rule and not link.target.endswith(f"#{rule.id.lower()}"):
                yield Problem(path, link.line, "WRI-2", f"The link {rule.id} must lead to #{rule.id.lower()}.")


def check(context: Context) -> Iterator[Problem]:
    """Check every rule, and every place that names one."""
    files = [(path, text) for path, text in context.tree.ours(".md") if re.fullmatch(rf"{FOLDER}[\w-]+\.md", path)]
    index = _read_index(dict(files).get(INDEX, ""))
    rules = [rule for path, text in files for rule in _read_rules(path, text)]
    counts = Counter(rule.id for rule in rules)
    for rule in rules:
        if counts[rule.id] > 1:
            yield rule.problem("WRI-2", "This id is used twice. A rule stands in one place.")
        yield from _check_rule(context, rule, index)
    known = {rule.id: rule for rule in rules}
    for name, guarded in sorted(context.claims.items()):
        for missing in sorted(guarded - known.keys()):
            yield Problem(INDEX, 0, "WRI-3", f"The check `{name}` guards {missing}, and there is no such rule.")
    if known:
        yield from _check_mentions(context, known)
