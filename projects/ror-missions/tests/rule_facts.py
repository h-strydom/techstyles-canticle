"""The facts of a script that the small models of single tests read alike: the goals of the script, and its rules."""

import operator
import re
from collections.abc import Callable
from typing import cast

COMPARE: dict[str, Callable[[float, float], bool]] = {
    **{"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge, "==": operator.eq, "!=": operator.ne}
}


def of_goals(words: list[str], value: Callable[[str], int]) -> bool | None:
    """Say whether a fact about goals holds, or None for any other fact. `value` reads a goal or a number."""
    match words:
        case ["true"]:
            return True
        case ["goal", name, wanted]:
            return value(name) == int(wanted)
        case ["up-compare-goal", name, how, other]:
            return COMPARE[how.removeprefix("c:").removeprefix("g:")](value(name), value(other))
        case _:
            return None


def sides(rule: str) -> tuple[list[str], list[str]]:
    """Give the facts and the actions of one rule, from the text behind its `(defrule`."""
    facts, actions = (
        cast("list[str]", re.findall(r"^\s*\((.*)\)\s*$", side, re.MULTILINE))
        for side in rule.split("\n)", maxsplit=1)[0].split("=>")
    )
    return facts, actions
