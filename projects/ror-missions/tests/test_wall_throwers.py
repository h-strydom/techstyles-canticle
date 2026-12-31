"""How many Stone Throwers go with a wave once a wall was seen, and what their price waits for (#4335).

The user never wants Hard weaker: there they come on top of the wave. On Easy and Moderate they take places, at most
one for each three men.
"""

import re
from dataclasses import dataclass, field
from typing import cast

import pytest
from mission_reading import MISSIONS
from rule_facts import COMPARE, of_goals

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.settings import rome_id

THROWER, SOLDIER = 913, 906
EASY, MODERATE, HARD = 3, 2, 1
OPPONENT = ("ave-caesar-2", 4)
MANY = 9999


def _script(mission: str, number: int) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


def _rules(text: str) -> list[tuple[list[str], list[str]]]:
    found: list[tuple[list[str], list[str]]] = []
    for rule in text.split("(defrule")[1:]:
        facts, actions = (
            cast("list[str]", re.findall(r"^\s*\((.*)\)\s*$", side, re.MULTILINE))
            for side in rule.split("\n)")[0].split("=>")
        )
        found.append((facts, actions))
    return found


@dataclass
class _Pick:
    """The soldiers and throwers at home, and the wave that the pick of the script makes of them."""

    difficulty: int
    goals: dict[str, int] = field(default_factory=dict)
    local: list[int] = field(default_factory=list)

    def _value(self, word: str) -> int:
        return self.goals.get(word, MANY) if word.startswith("gl-") else int(word)

    def _count(self, fact: str) -> bool:
        words = fact.split()
        if words[0] == "difficulty":
            return COMPARE[words[1]](self.difficulty, int(words[2]))
        held = of_goals(words, self._value)
        assert held is not None, fact
        return held

    def _do(self, action: str, at_home: dict[int, int]) -> None:
        match action.split():
            # The shares of the kinds are not played: their goals stay unset, which takes nobody out.
            case ["set-goal", name, value] | ["up-modify-goal", name, "g:=", value] if name.startswith("gl-siege"):
                self.goals[name] = self._value(value)
            case ["up-full-reset-search"]:
                self.local = []
            case ["up-find-local", "c:", kind, how, most] if kind.isdigit():  # Nobody else is at home.
                wanted = self._value(most) if how == "g:" else int(most)
                free = at_home.get(int(kind), 0) - self.local.count(int(kind))
                self.local += [int(kind)] * max(0, min(wanted, free))
            case ["up-remove-objects", "1", "-1", "g:>=", name]:
                del self.local[self._value(name) :]
            case _:
                pass

    def wave(self, size: int, at_home: dict[int, int], *, seen: bool = True) -> list[int]:
        rules = _rules(_script(*OPPONENT))
        self.goals = {"gl-wave-size": size, "gl-siege": 0, "gl-throwers": 2 if seen else 0, "gl-siege-top": 0}
        for facts, actions in rules:
            sets = any(re.search(r"(set|modify)-goal gl-siege(-top)? ", each) for each in actions)
            if sets and "true" not in facts and all(self._count(fact) for fact in facts):
                for action in actions:
                    self._do(action, at_home)
        for facts, actions in rules:
            if "up-compare-goal gl-ready g:>= gl-wave-size" in facts:
                for action in actions:
                    self._do(action, at_home)
        return self.local


AT_HOME = {SOLDIER: 20, THROWER: 2}


@pytest.mark.parametrize("size", [3, 5, 9])
def test_on_hard_the_throwers_come_on_top_of_the_wave(size: int) -> None:
    wave = _Pick(HARD).wave(size, AT_HOME)
    assert (wave.count(SOLDIER), wave.count(THROWER)) == (size, 2)


@pytest.mark.parametrize("level", [EASY, MODERATE])
@pytest.mark.parametrize(("size", "throwers"), [(1, 0), (3, 0), (4, 1), (7, 1), (8, 2), (12, 2)])
def test_below_hard_a_wave_has_one_thrower_at_most_for_each_three_men(level: int, size: int, throwers: int) -> None:
    wave = _Pick(level).wave(size, AT_HOME)
    assert (wave.count(THROWER), len(wave)) == (throwers, size)


@pytest.mark.parametrize("level", [EASY, HARD])
def test_before_a_wall_was_seen_no_thrower_is_taken(level: int) -> None:
    assert _Pick(level).wave(8, AT_HOME, seen=False) == [SOLDIER] * 8


@pytest.mark.parametrize(("mission", "number"), [OPPONENT, ("imperium-romanum-3", 2), ("glory-of-greece-8", 2)])
def test_the_workshop_and_its_throwers_wait_with_everything_else(mission: str, number: int) -> None:
    text = _script(mission, number)
    buys = [
        facts
        for facts, actions in _rules(text)
        if "goal gl-breach-walled 1" in facts and any(each.startswith(("build ", "train ")) for each in actions)
    ]
    thrower = rome_id("Stone Thrower")
    assert f"(train {thrower})" in text
    waits = re.findall(r"\(\s*(or \(unit-type-count-total \d+ >= 1\) \(wood-amount >= \d+\))\s*\)", text)
    assert buys
    for facts in buys:
        assert "or (goal gl-holding 0) (town-under-attack)" in facts
        assert set(waits) <= set(facts) or not waits
