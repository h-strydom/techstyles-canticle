"""Works out what the game reads once an effect is there.

The game holds hit points, train times and prices as whole numbers. In the played matches every one of them was rounded
half up after its multiplication, which it does with numbers of 32 bits. That each of several multiplications rounds
on its own follows from that, and no match has shown it yet.
"""

import math
import struct

from crucible.bench.measures import ATTRIBUTE, FROM_ONE, Key, Measure
from crucible.civs.official import ATTRIBUTES

COSTS = tuple(ATTRIBUTES[f"{each}_cost"] for each in ("food", "wood", "gold", "stone"))
_WHOLE = (ATTRIBUTES["hit_points"], ATTRIBUTES["train_time"], *COSTS)


def whole(key: Key) -> bool:
    """Say whether the game holds this number as a whole one."""
    return key.kind == ATTRIBUTE and key.attribute in _WHOLE


def _single(value: float) -> float:
    return struct.unpack("f", struct.pack("f", value))[0]


def _times(key: Key, value: float, factor: float) -> float:
    if not whole(key):
        return value * factor
    # The script names a factor with six decimals.
    return float(math.floor(_single(value * _single(round(factor, 6))) + 0.5))


def applied(key: Key, control: float, found: list[Measure], age: int) -> float:
    """Give what `control` becomes by the measures of this number up to an age, in their order."""
    value = control
    for each in found:
        if each.key != key or each.age > age:
            continue
        if each.op == "times":
            value = _times(key, value, each.value)
        elif each.op == FROM_ONE:
            value = max(value, 1.0) * each.value
        else:
            value = value + each.value if each.op == "add" else each.value
    return value


def grown(got_before: float, control_before: float, control: float) -> float:
    """Give what a whole number becomes when the game itself makes it grow with an age, as the control shows.

    It grows from the rounded number, which match 7 showed on walls.
    """
    return float(math.floor(_single(got_before * control / control_before) + 0.5))
