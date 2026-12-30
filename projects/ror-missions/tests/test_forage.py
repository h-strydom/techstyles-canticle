"""A town on Hard that has eaten what lies beside it, and may not farm, goes for food farther away (#4353).

The rules of its script run here on a model of its food and of what it has seen. The model of script_model has no food.
"""

import math
import operator
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import cache
from typing import cast

import pytest

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings, rome_id

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
FORAGERS = [("glory-of-greece-1", 3), ("glory-of-greece-1", 4)]
HARD, MODERATE, STANDARD = 1, 2, 3
COMPARE: dict[str, Callable[[int, int], bool]] = {
    **{"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge, "==": operator.eq}
}
SEARCHES = ("up-full-reset", "up-find", "up-filter", "up-clean", "up-remove", "up-get-search-state")
SHORE_FISH, SALMON, TUNA, WHALE = (rome_id(name) for name in ("Shore Fish", "Salmon", "Tuna", "Whale"))
BUSHES = (rome_id("Berry Bush"),) * 3


@cache
def _script(mission: str, number: int) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


def _rules(text: str) -> list[tuple[list[str], list[str]]]:
    found: list[tuple[list[str], list[str]]] = []
    for rule in text.split("(defrule")[1:]:
        body = rule.split("\n)")[0]
        if "gl-forage" in body or "food-amount 0 gl-goal-x" in body:
            facts, actions = (
                cast("list[str]", re.findall(r"^\s*\((.*)\)\s*$", part, re.MULTILINE)) for part in body.split("=>")
            )
            found.append((facts, actions))
    return found


@dataclass
class _Town:
    level: int
    food: int
    seen: tuple[int, ...] = ()  # The kinds of the things with food that he has seen within reach.
    left_out: set[int] = field(default_factory=set)  # The kinds that the search of the moment drops.
    wood: int = 1000
    time: int = 0
    goals: dict[str, int] = field(default_factory=dict)
    off: set[int] = field(default_factory=set)
    gathered: list[int] = field(default_factory=list)  # The seconds at which villagers were sent to food.
    walked: list[tuple[int, tuple[int, int]]] = field(default_factory=list)

    def _value(self, word: str) -> int:
        if word == "gl-time":
            return self.time
        return self.goals.get(word, 0) if word.startswith("gl-") else int(word)

    def _true(self, fact: str) -> bool:  # noqa: PLR0911 one case each
        words = fact.split()
        match words:
            case ["true"]:
                return True
            case ["difficulty", how, value]:
                return COMPARE[how](self.level, int(value))
            case ["goal", name, value]:
                return self._value(name) == int(value)
            case ["up-compare-goal", name, how, value]:
                return COMPARE[how.removeprefix("c:").removeprefix("g:")](self._value(name), self._value(value))
            case ["food-amount", how, value]:
                return COMPARE[how](self.food, int(value))
            case ["wood-amount", how, value]:
                return COMPARE[how](self.wood, int(value))
            case ["unit-type-count-total", _, how, value]:
                return COMPARE[how](8, int(value))
            case _:
                raise ValueError(fact)

    def _goal(self, words: list[str]) -> None:
        match words:
            case ["up-modify-goal", name, "c:+", value]:
                self.goals[name] += int(value)
            case ["up-modify-goal", name, "c:mod", value]:
                self.goals[name] %= int(value)
            case ["set-goal", name, value] | ["up-modify-goal", name, "g:=", value]:
                self.goals[name] = self._value(value)
            case _:
                raise ValueError(words)

    def _search(self, words: list[str]) -> None:
        match words:
            case ["up-get-search-state", name]:
                assert name == "gl-found"
                self.goals["gl-found-others"] = sum(kind not in self.left_out for kind in self.seen)
            case ["up-full-reset-search"]:
                self.left_out.clear()
            case ["up-remove-objects", "2", "1", "==", kind]:  # Of the others, by the id of the thing.
                self.left_out.add(int(kind))
            case _:
                pass

    def _do(self, action: str, rule: int) -> None:
        words = action.split()
        match words:
            case ["set-goal" | "up-modify-goal", *_]:
                self._goal(words)
            case ["up-get-fact", "food-amount", _, name]:
                self.goals[name] = self.food
            case [search, *_] if search.startswith(SEARCHES):
                self._search(words)
            case ["up-target-objects", *_]:
                self.gathered.append(self.time)
            case ["up-target-point", name, *_]:
                assert name == "gl-goal-x"
                self.walked.append((self.time, (self.goals["gl-goal-x"], self.goals["gl-goal-y"])))
            case ["disable-self"]:
                self.off.add(rule)
            case ["up-set-target-point", "gl-home-x"]:
                pass
            case _:
                raise ValueError(action)

    def run(self, text: str, until: int, income: int = 0) -> None:
        rules = _rules(text)
        assert rules
        while self.time < until:
            self.food += income
            for place, (facts, actions) in enumerate(rules):
                if place not in self.off and all(self._true(fact) for fact in facts):
                    for action in actions:
                        self._do(action, place)
            self.time += 1


@pytest.mark.parametrize(("mission", "number"), FORAGERS)
def test_a_town_without_food_sends_villagers_to_food_that_it_has_seen(mission: str, number: int) -> None:
    town = _Town(HARD, food=15, seen=BUSHES)
    town.run(_script(mission, number), 300)
    assert town.gathered
    assert 100 <= town.gathered[0] <= 150  # After about two minutes without any.
    assert not town.walked


@pytest.mark.parametrize(("mission", "number"), FORAGERS)
def test_a_town_that_has_seen_no_food_looks_around_farther_and_farther(mission: str, number: int) -> None:
    town = _Town(HARD, food=15)
    town.run(_script(mission, number), 900)
    (center,) = (
        each for each in load(MISSIONS[mission]).players[number - 1].objects if object_name(each.kind) == "Town Center"
    )
    places = [place for _, place in town.walked]
    assert len(set(places)) >= 4
    size = load(MISSIONS[mission]).width
    assert all(0 <= x < size and 0 <= y < size for x, y in places)
    assert all(math.dist(place, (center.x, center.y)) <= 32 for place in places)
    assert not town.gathered


@pytest.mark.parametrize(("mission", "number"), FORAGERS)
def test_a_town_whose_food_comes_in_or_that_is_not_on_hard_stays_at_home(mission: str, number: int) -> None:
    script = _script(mission, number)
    for town, income in (
        (_Town(HARD, food=15, seen=BUSHES), 1),
        (_Town(MODERATE, 15, BUSHES), 0),
        (_Town(STANDARD, 15, BUSHES), 0),
    ):
        town.run(script, 600, income=income)
        assert not town.gathered
        assert not town.walked


@pytest.mark.parametrize(("mission", "number"), FORAGERS)
def test_fish_in_deep_water_is_no_food_for_a_villager_and_fish_at_the_shore_is(mission: str, number: int) -> None:
    script = _script(mission, number)
    deep = _Town(HARD, food=15, seen=(SALMON, TUNA, WHALE))
    deep.run(script, 300)
    assert not deep.gathered
    assert deep.walked
    shore = _Town(HARD, food=15, seen=(SALMON, SHORE_FISH))
    shore.run(script, 300)
    assert shore.gathered


def test_no_other_town_goes_foraging() -> None:
    others = [
        (mission, int(number))
        for mission, players in all_settings().items()
        for number in players
        if (mission, int(number)) not in FORAGERS and "town" in players[number]
    ]
    assert not [each for each in others if "gl-forage" in _script(*each)]
