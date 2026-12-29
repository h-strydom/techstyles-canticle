"""Takes the text of a script apart: its constants, and the facts and actions of each rule."""

import re
from dataclasses import dataclass

type Words = tuple[str, ...]
type Fact = Words | tuple[str, list["Fact"]]  # The second form is `or`, `not` and `and`.


@dataclass(frozen=True)
class Rule:
    number: int  # Its place in the script.
    facts: list[Fact]
    actions: list[Words]


def read(text: str) -> tuple[dict[str, int], list[Rule]]:
    text = "\n".join(line.partition(";")[0] for line in text.splitlines())
    found: list[tuple[str, str]] = re.findall(r"\(defconst (\S+) (-?\d+)\)", text)
    names = {name: int(value) for name, value in found}
    rules: list[Rule] = []
    for number, rule in enumerate(text.split("(defrule")[1:]):
        facts, _, actions = rule.partition("=>")
        does = [tuple(each.split()) for each in _lines(actions)]
        rules.append(Rule(number, [_fact(each) for each in _lines(facts)], does))
    return names, rules


def _lines(part: str) -> list[str]:
    stripped = (line.strip() for line in part.splitlines())
    return [line[1:-1] for line in stripped if line.startswith("(") and not line.startswith("(defconst")]


def _fact(text: str) -> Fact:
    if not (found := re.match(r"(or|not|and) (.*)$", text.strip())):
        return tuple(text.split())
    parts: list[Fact] = []
    depth, start, inner = 0, 0, found[2]
    for place, sign in enumerate(inner):
        if sign == "(":
            depth += 1
            start = place + 1 if depth == 1 else start
        elif sign == ")":
            depth -= 1
            if not depth:
                parts.append(_fact(inner[start:place]))
    return found[1], parts
