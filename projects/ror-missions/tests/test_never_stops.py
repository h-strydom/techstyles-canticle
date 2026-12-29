"""No attacker stops for good (#4309).

The player of the Hittites saw Ramesses stop attacking: who was left of a wave stood at the walls of Kadesh, and no wave
left for 15 minutes while one of them lived.
"""

import itertools
import re
from functools import cache
from typing import final

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.settings import MINUTE, all_settings

PICK = "(up-create-group 0 0 c: wave)"
LEVELS = {"Hard": 1, "Moderate": 2, "Easy": 3}
ATTACKERS = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    # Who goes after a stolen thing, waits for his turn or for a war is held back on purpose.
    if (attack := his.get("attack"))
    and not ({"follows", "turns"} & set(attack) or attack.get("after") == "war")
    and mission in MISSIONS
]


def _top(text: str) -> list[str]:
    """Split a list of facts or actions into its outermost parts."""
    parts, depth, start = list[str](), 0, 0
    for place, char in enumerate(text):
        if char == "(":
            start = place if not depth else start
            depth += 1
        elif char == ")":
            depth -= 1
            if not depth:
                parts.append(text[start + 1 : place])
    return parts


# The goals that decide when a wave leaves.
WAVE = re.compile(
    r"(wave-size|next-wave|held|free|patience|short|due|late|left|smallest|pause|first|largest|begin|seen)\b"
)


def _of_a_wave(action: str) -> bool:
    if action.startswith(("up-create-group 0 0 c: wave", "disable-self")):
        return True
    words = action.split()
    return words[0] in {"set-goal", "up-modify-goal"} and WAVE.search(words[1]) is not None


@cache
def _text(mission: str, number: int) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


@final
class _Script:
    """The goals of a script while its rules run. What it does not know is taken to be true, and does nothing."""

    def __init__(self, text: str, level: int) -> None:
        self.constants = {str(found[1]): int(found[2]) for found in re.finditer(r"\(defconst (\S+) (-?\d+)\)", text)}
        parts = (re.sub(r";[^\n]*", "", rule.split("(defconst")[0]).partition("=>") for rule in rules(text))
        every = [(_top(facts), _top(actions)) for facts, _, actions in parts]
        self.rules = [(facts, actions) for facts, actions in every if any(_of_a_wave(each) for each in actions)]
        self.goals = dict[str, int]()
        self.off = set[int]()
        self.level, self.out, self.left = level, 0, list[int]()

    def value(self, kind: str, word: str) -> int:
        if kind.startswith("g:"):
            return self.goals.get(word, 0)
        return int(word) if word.lstrip("-").isdigit() else self.constants.get(word, 0)

    def holds(self, fact: str) -> bool:
        if fact.startswith("or "):
            return any(self.holds(each) for each in _top(fact))
        if fact.startswith("not "):
            return True
        match fact.split():
            case ["goal", name, value]:
                found = self.goals.get(name, 0) == int(value)
            case ["difficulty", how, value]:
                found = _compare(self.level, how, int(value))
            case ["up-compare-goal", name, how, value]:
                kind, _, sign = how.rpartition(":")
                found = _compare(self.goals.get(name, 0), sign, self.value(f"{kind}:", value))
            case ["up-group-size", "c:", "wave", how, value]:
                found = _compare(self.out, how, int(value))
            case _:
                found = True
        return found

    def do(self, action: str, place: int) -> None:
        match action.split():
            case ["set-goal", name, value]:
                self.goals[name] = self.value("c:", value)
            case ["up-modify-goal", name, how, word] if name not in {"gl-time", "gl-ready"}:
                old, new = self.goals.get(name, 0), self.value(how, word)
                sign = how.partition(":")[2]
                changed = {"=": new, "+": old + new, "-": old - new, "max": max(old, new), "min": min(old, new)}
                changed |= {"*": old * new, "/": old // max(new, 1)}
                self.goals[name] = changed[sign]
            case ["up-create-group", _, _, "c:", "wave"]:
                self.out = 1
                self.left.append(self.goals["gl-time"])
            case ["disable-self"]:
                self.off.add(place)
            case _:
                pass

    def run(self, ready: int, minutes: int) -> list[int]:
        """Let time pass while nobody of a wave ever dies or comes home. Give the seconds at which waves left."""
        for second in range(0, minutes * MINUTE, 10):
            # Somebody is always seen, for who waits for that.
            self.goals |= {"gl-time": second, "gl-ready": ready, "gl-found-others": 1}
            for place, (facts, actions) in enumerate(self.rules):
                if place not in self.off and all(self.holds(fact) for fact in facts):
                    for action in actions:
                        self.do(action, place)
        return self.left


def _compare(one: int, how: str, other: int) -> bool:
    return {"<": one < other, "<=": one <= other, ">": one > other, ">=": one >= other, "==": one == other}.get(
        how, one != other
    )


@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize(("mission", "number"), ATTACKERS)
def test_who_is_left_of_a_wave_holds_the_next_one_for_a_pause_at_most(mission: str, number: int, level: str) -> None:
    script = _Script(_text(mission, number), LEVELS[level])
    left = script.run(ready=40, minutes=100)
    pause = max(script.goals["gl-pause"], 2 * MINUTE)
    assert len(left) >= 3, left
    gaps = [later - sooner for sooner, later in itertools.pairwise(left)]
    assert max(gaps[:6]) <= 2 * pause + 20, gaps


@pytest.mark.parametrize(("mission", "number"), ATTACKERS)
def test_a_few_men_still_go_when_they_have_waited_a_whole_pause(mission: str, number: int) -> None:
    """Room, gold or anything else may run short. Three men still go."""
    script = _Script(_text(mission, number), LEVELS["Moderate"])
    assert len(script.run(ready=3, minutes=100)) >= 3


def test_who_stands_and_has_nothing_to_hit_goes_home_after_a_minute() -> None:
    """Attack-move to a place that cannot be reached leaves men standing for good."""
    text = script_for(load(MISSIONS["reign-of-the-hittites-3"]), "reign-of-the-hittites-3", 3)
    (home,) = (rule for rule in rules(text) if "up-compare-goal gl-stuck c:>= stuck-passes" in rule)
    assert "(up-target-point gl-home-x" in home
    assert "(up-reset-group c: wave)" in home
    passes = next(int(str(found[1])) for found in re.finditer(r"\(defconst stuck-passes (\d+)\)", text))
    between = next(int(str(found[1])) for found in re.finditer(r"\(defconst seconds-between-orders (\d+)\)", text))
    assert passes * between <= MINUTE
