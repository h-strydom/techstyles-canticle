"""What the small stand-ins for the game have in common."""

import operator
from collections.abc import Callable

COMPARE: dict[str, Callable[[float, float], bool]] = {
    **{"==": operator.eq, "!=": operator.ne, ">=": operator.ge},
    **{"<=": operator.le, ">": operator.gt, "<": operator.lt},
}
