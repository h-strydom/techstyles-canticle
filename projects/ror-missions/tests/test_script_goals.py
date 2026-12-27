"""The goals of the scripts that are built: a number has one owner, and nobody reads one that was never set.

A goal begins with -1 (tries.md, the fourth look). A search writes four numbers from the goal that it names.
"""

import re
from functools import cache

import pytest
from mission_reading import rules

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
OPPONENTS = [(mission, int(number)) for mission, players in sorted(all_settings().items()) for number in players]
FOUND = 4  # What a search found: our own things, the last of them, those of others, and the last of them.

each_script = pytest.mark.parametrize(("mission", "number"), OPPONENTS)


@cache
def _script(mission: str, number: int) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


def _numbers(text: str) -> dict[str, int]:
    return {str(found[1]): int(found[2]) for found in re.finditer(r"\(defconst (gl-[\w-]+) (\d+)\)", text)}


def _searched(text: str) -> set[str]:
    return {str(found[1]) for found in re.finditer(r"\(up-get-search-state (gl-[\w-]+)\)", text)}


def test_all_scripts_are_looked_at() -> None:
    assert len(OPPONENTS) == 111


@each_script
def test_no_goal_is_used_twice(mission: str, number: int) -> None:
    text = _script(mission, number)
    searched, owners = _searched(text), dict[int, str]()
    for name, first in _numbers(text).items():
        if name == "gl-found-others" or (name.endswith("-y") and f"{name[:-1]}x" in _numbers(text)):
            continue  # The second half of what a search or a point holds.
        width = FOUND if name in searched else 2 if name.endswith("-x") else 1
        for each in range(first, first + width):
            assert each not in owners, f"Goal {each} is of {owners.get(each)} and of {name}."
            owners[each] = name


def _written(actions: str, numbers: dict[str, int]) -> set[int]:
    """Give the goals that these actions fill, whatever they held before."""
    found: set[int] = set()
    for line in re.finditer(r"\((set-goal|up-modify-goal|up-get-[\w-]+|up-copy-point) ([^()]*)\)", actions):
        word, rest = str(line[1]), str(line[2]).split()
        if word == "set-goal" or (word == "up-modify-goal" and rest[1].endswith(":=")):
            first, width = rest[0], 1
        elif word == "up-get-search-state":
            first, width = rest[0], FOUND
        elif word in ("up-get-point", "up-copy-point"):
            first, width = rest[-1], 2
        elif word == "up-get-threat-data":  # A goal for each of the four things that it tells.
            found.update(numbers[each] for each in rest if each in numbers)
            continue
        elif word in ("up-get-fact", "up-get-point-distance"):
            first, width = rest[-1], 1
        else:
            continue
        if first in numbers:
            found.update(range(numbers[first], numbers[first] + width))
    return found


def _compared(facts: str) -> set[str]:
    """Give the goals that these facts read, without those that are asked for -1 on purpose."""
    found = {str(each[1]) for each in re.finditer(r"\bgoal (gl-[\w-]+) (?!-1\b)", facts)}
    for each in re.finditer(r"up-compare-goal (gl-[\w-]+) (\S+) ([\w-]+)", facts):
        if str(each[3]) != "-1":
            found.add(str(each[1]))
            if str(each[2]).startswith("g:"):
                found.add(str(each[3]))
    return found


@each_script
def test_every_goal_that_is_compared_was_set_before(mission: str, number: int) -> None:
    """A rule that always runs stands before the one that reads: it asks `true`, or for one of the levels."""
    text = _script(mission, number)
    numbers, known = _numbers(text), set[int]()
    for rule in rules(text):
        facts, _, actions = rule.partition("=>")
        assert not {name for name in _compared(facts) if numbers[name] not in known}, rule
        if all(
            str(found[1]) == "true" or str(found[1]).startswith("difficulty ")
            for found in re.finditer(r"\(([^()]*)\)", facts)
        ):
            known |= _written(actions, numbers)
