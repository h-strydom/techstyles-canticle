"""The facts of a script that the small models of single tests read alike: the goals of the script."""

import operator
from collections.abc import Callable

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
