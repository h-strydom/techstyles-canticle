"""Villagers change over to what is short while plenty of another lies unused.

In Siege in Canaan on Hard the game showed under 100 food until minute 21, while wood and gold grew to 3000 each.
"""

import itertools
import re
from typing import final

from mission_reading import rules

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.opponents import script_for

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
CANAAN = "ascent-of-egypt-12"


@final
class Town:
    """The rules of the script that move villagers, run on what lies in store."""

    def __init__(self, mission: str = CANAAN, number: int = 2) -> None:
        self.rules = [
            rule
            for rule in rules(script_for(load(MISSIONS[mission]), mission, number))
            if "gl-moved-" in rule.partition("=>")[0]
        ]
        self.share = {"food": 45, "wood": 30, "gold": 25, "stone": 0}
        self.store = {"food": 0, "wood": 0, "gold": 0}
        self.goals = dict[str, int]()
        self.changes = list[int]()

    def _holds(self, fact: str) -> bool:
        match fact.split():
            case ["goal", name, value]:
                return self.goals.get(name, 0) == int(value)
            case ["up-compare-goal", "gl-time", _, _]:
                return self.goals["gl-time"] >= self.goals.get("gl-balance-at", 0)
            case [amount, how, value] if amount.endswith("-amount"):
                have = self.store[amount.removesuffix("-amount")]
                return have < int(value) if how == "<" else have > int(value)
            case ["strategic-number", name, _, value]:
                return self.share[name.split("-")[1]] >= int(value)
            case _:
                return True

    def run(self, second: int) -> None:
        self.goals["gl-time"] = second
        for rule in self.rules:
            facts, _, actions = rule.partition("=>")
            if all(self._met(line) for line in _lines(facts)):
                for action in _lines(actions):
                    self._do(action.split(), second)

    def _met(self, line: str) -> bool:
        if line.startswith("or "):
            return any(self._holds(str(one[1])) for one in re.finditer(r"\(([^()]*)\)", line))
        return self._holds(line)

    def _do(self, words: list[str], second: int) -> None:
        match words:
            case ["up-modify-sn", name, how, value]:
                self.share[name.split("-")[1]] += int(value) * (1 if how == "c:+" else -1)
                self.changes.append(second)
            case ["set-goal", name, value]:
                self.goals[name] = int(value)
            case ["up-modify-goal", "gl-balance-at", how, _]:
                self.goals["gl-balance-at"] = second + (60 if how == "c:+" else 0)
            case _:
                pass


def _lines(part: str) -> list[str]:
    """Give the facts or actions of one half of a rule."""
    return [str(line[1]) for line in re.finditer(r"^\s*\((.*)\)\s*$", part, re.MULTILINE)]


def test_villagers_leave_what_piles_up_for_the_food_and_come_back() -> None:
    town = Town()
    town.store = {"food": 40, "wood": 3000, "gold": 3000}
    for second in range(600):
        town.run(second)
    assert town.share == {"food": 75, "wood": 15, "gold": 10, "stone": 0}
    town.store = {"food": 700, "wood": 3000, "gold": 3000}
    for second in range(600, 1200):
        town.run(second)
    assert town.share == {"food": 45, "wood": 30, "gold": 25, "stone": 0}


def test_it_moves_no_more_than_once_a_minute() -> None:
    town = Town()
    for second in range(600):
        town.store = {"food": 40 if second % 2 else 900, "wood": 900, "gold": 100}
        town.run(second)
    times = sorted(set(town.changes))
    assert times
    assert all(later - sooner >= 60 for sooner, later in itertools.pairwise(times))


def test_nothing_moves_while_nothing_is_short_or_nothing_piles_up() -> None:
    town = Town()
    for store in ({"food": 40, "wood": 500, "gold": 500}, {"food": 400, "wood": 3000, "gold": 3000}):
        town.store = store
        for second in range(300):
            town.run(second)
    assert town.changes == []


def test_there_are_farms_for_those_who_come_to_the_food() -> None:
    text = script_for(load(MISSIONS[CANAAN]), CANAAN, 2)
    (farms,) = (rule for rule in rules(text) if "gl-farms-short" in rule.partition("=>")[0])
    assert "gl-moved-wood-food" in farms
    assert "(can-build farm-first)" in farms or "(can-build 50)" in farms
    assert "up-modify-goal gl-farms-short c:* 2" in text


def test_nobody_leaves_the_wood_where_a_wonder_is_built_again() -> None:
    assert Town("voices-of-babylon-8", 2).rules == []
