"""A wave that stands before a wall. Seen in Jinshin War: two Stone Throwers stood still once their riders were dead."""

import re

from ror_missions.our_scripts import script
from ror_missions.ranges import RANGES


def test_a_wave_that_stands_looks_for_a_wall_as_far_as_its_weapons_reach() -> None:
    """A thrower stops where it would shoot, about 10 tiles off. The script looked for the wall within 6."""
    rules = script("general/march").split("(defrule")
    (looks,) = (rule for rule in rules if "c: wall-class" in rule or "c: 927" in rule)
    assert "(up-compare-goal gl-moved < 2)" in looks
    (far,) = (int(str(each[1])) for each in re.finditer(r"up-filter-distance c: -1 c: (\d+)", looks))
    assert far > max(RANGES.values())
