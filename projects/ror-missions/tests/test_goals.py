"""The parts of a script are written apart, so this holds that no two of them keep a number in the same goal."""

import re
from collections import defaultdict
from functools import cache

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings

# From 29 on, a goal has one name in every script. Below that, each script deals them out to the numbers of its levels.
FIXED = 29


@cache
def _scripts() -> dict[str, str]:
    missions = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
    return {
        f"{mission} {number}": script_for(missions[mission], mission, int(number))
        for mission, players in all_settings().items()
        for number in players
    }


def _goals(text: str) -> dict[str, int]:
    """Give every goal of a script. A place takes two: the one of its name ending in -x, and the next."""
    goals = {str(found[1]): int(found[2]) for found in re.finditer(r"\(defconst (gl-[\w-]+) (\d+)\)", text)}
    places = {f"{name[:-2]}-y": value + 1 for name, value in goals.items() if name.endswith("-x")}
    return places | goals


def test_no_script_keeps_two_things_in_one_goal() -> None:
    for script, text in _scripts().items():
        names: dict[int, list[str]] = defaultdict(list)
        for name, value in _goals(text).items():
            names[value].append(name)
        assert not {value: each for value, each in names.items() if len(each) > 1}, script


def test_a_goal_of_one_part_is_not_that_of_another() -> None:
    names: dict[int, set[str]] = defaultdict(set)
    for text in _scripts().values():
        for name, value in _goals(text).items():
            if value >= FIXED:
                names[value].add(name)
    assert not {value: each for value, each in names.items() if len(each) > 1}
