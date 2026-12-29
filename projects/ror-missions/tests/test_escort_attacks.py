"""The escort goes for what it knows of yours near the landing, and is ordered once for each place.

Read from I Shall Return: your Town Center at (69, 82) is 23 tiles from the water where the escort waits, so from there
it may not see it. The water nearest to it, (59, 75), is 12 tiles off.
"""

import math
import re
from typing import final

from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.opponents import script_for

BABYLON = "voices-of-babylon-4"
TOWN_CENTER = (69, 82)
BEACHES = ((52, 86), (63, 71))
type Place = tuple[int, int]


@final
class Harbour:
    """The rules of the escort, run by themselves: what it is ordered, turn by turn."""

    def __init__(self) -> None:
        text = script_for(load(MISSIONS[BABYLON]), BABYLON, 2)
        self.constants = {
            str(found[1]): int(str(found[2])) for found in re.finditer(r"\(defconst ([\w-]+) (\d+)\)", text)
        }
        self.rules = [rule.partition("=>") for rule in rules(text)]
        self.rules = [
            each for each in self.rules if re.search(r"gl-(aim|dest|sent)", each[0] + each[2].partition("(defconst")[0])
        ]
        self.goals: dict[str, int] = {"gl-time": 0}
        for facts, _, actions in self.rules:
            if "(true)" in facts:
                self._act(actions)
        for name, value in zip(("gl-beach", "gl-water"), ((52, 86), (46, 86)), strict=True):
            self.goals[f"{name}-x"], self.goals[f"{name}-y"] = value
        self.goals["gl-landing-step"], self.goals["gl-landing-at"] = 4, 10_000
        self.yours: list[Place] = []
        self.orders: list[Place] = []
        self.ships: list[tuple[Place, int]] = []  # His warships: where each is, and what it does.
        self.ordered: list[list[tuple[Place, int]]] = []  # Who got each order.
        self.local: list[tuple[Place, int]] = []
        self.picked = 0
        self.remote: list[Place] = []
        self.at: Place = (0, 0)
        self.within = 999

    def turn(self) -> None:
        self.goals["gl-time"] += 20
        for facts, _, actions in self.rules:
            if "(true)" not in facts and all(
                self._holds(str(fact[1])) for fact in re.finditer(r"^\s*\((.*)\)\s*$", facts, re.MULTILINE)
            ):
                self._act(actions)

    def _value(self, word: str) -> int:
        if word.lstrip("-").isdigit():
            return int(word)
        return self.goals.get(word, 0) if word.startswith("gl-") else self.constants[word]

    def _holds(self, fact: str) -> bool:
        match fact.split():
            case ["timer-triggered", _]:
                return True
            case ["goal", name, value]:
                return self._value(name) == self._value(value)
            case ["up-compare-goal", name, how, value]:
                left, right = self._value(name), self._value(value)
                kind = how.partition(":")[2] or how
                found = {
                    "<": left < right,
                    ">": left > right,
                    "<=": left <= right,
                    "!=": left != right,
                    ">=": left >= right,
                }
                return found[kind]
            case ["up-set-target-object", _, _, index]:
                self.picked = self._value(index)
                return self.picked < len(self.remote)
            case _ if fact.startswith("or "):
                return any(self._holds(str(each[1])) for each in re.finditer(r"\(([^()]*)\)", fact))
            case _:
                raise AssertionError(fact)

    def _act(self, actions: str) -> None:
        for found in re.finditer(r"\(([^()]*)\)", actions.partition("(defconst")[0]):
            words = str(found[1]).split()
            if words[0] in {"set-goal", "up-modify-goal", "up-copy-point", "up-get-point", "up-get-point-distance"}:
                self._keep(words)
            else:
                self._search(words)

    def _keep(self, words: list[str]) -> None:
        match words:
            case ["set-goal", name, value]:
                self.goals[name] = self._value(value)
            case ["up-modify-goal", name, how, value]:
                old, new = self._value(name), self._value(value)
                self.goals[name] = {"=": new, "+": old + new}[how.partition(":")[2]]
            case ["up-copy-point", name, other]:
                self.goals[name], self.goals[name[:-1] + "y"] = self._point(other)
            case ["up-get-point", "12", name]:
                self.goals[name], self.goals[name[:-1] + "y"] = self.remote[self.picked]
            case ["up-get-point-distance", one, other, out]:
                self.goals[out] = int(math.dist(self._point(one), self._point(other)))
            case _:
                raise AssertionError(words)

    def _point(self, name: str) -> Place:
        return self._value(name), self._value(name[:-1] + "y")

    def _ships(self, words: list[str]) -> None:
        match words:
            case ["up-find-local", "c:", "922", *_]:
                self.local = list(self.ships)
            case ["up-remove-objects", _, "44", "c:<=", far]:
                self.local = [each for each in self.local if math.dist(each[0], self.at) > self._value(far)]
            case ["up-remove-objects", _, "73", "==", "wave"]:  # His ships here are out with no wave.
                pass
            case ["up-remove-objects", _, "5", "!=", action]:
                self.local = [each for each in self.local if each[1] == self._value(action)]
            case _:
                raise AssertionError(words)

    def _search(self, words: list[str]) -> None:
        match words:
            case ["up-full-reset-search"]:
                self.remote, self.local, self.within = [], [], 999
            case ["up-set-target-point", name]:
                self.at = self._point(name)
            case ["up-filter-distance", "c:", "-1", "c:", far]:
                self.within = self._value(far)
            case ["up-find-remote", "c:", "903", *_]:
                self.remote += [each for each in self.yours if math.dist(each, self.at) <= self.within]
            case ["up-clean-search", "2", *_]:
                self.remote.sort(key=lambda each: math.dist(each, self.at))
            case ["up-find-local" | "up-remove-objects", *_]:
                self._ships(words)
            case ["up-get-search-state", _]:
                self.goals["gl-found"], self.goals["gl-found-others"] = len(self.local), len(self.remote)
            case ["up-target-point", name, "19", *_]:
                self.orders.append(self._point(name))
                self.ordered.append(self.local)
            case ["up-find-remote" | "up-clean-search" | "disable-self", *_]:
                pass
            case _:
                raise AssertionError(words)


def test_the_escort_waits_off_the_beach_while_it_knows_of_nothing_and_is_ordered_once() -> None:
    harbour = Harbour()
    for _ in range(3):
        harbour.turn()
    assert harbour.orders == [(46, 86)]


def test_the_escort_goes_to_the_water_nearest_to_your_town_center() -> None:
    harbour = Harbour()
    harbour.turn()
    harbour.yours = [TOWN_CENTER]
    for _ in range(3):
        harbour.turn()
    assert len(harbour.orders) == 2  # Once, so that it does not swing while it shoots.
    place = harbour.orders[-1]
    assert math.dist(place, TOWN_CENTER) <= 14
    assert min(math.dist(place, beach) for beach in BEACHES) >= 5  # A hull there leaves the beach and the men free.


def test_the_next_voyage_gives_the_order_again() -> None:
    harbour = Harbour()
    harbour.turn()
    harbour.goals["gl-landing-step"] = 0
    harbour.turn()
    harbour.goals["gl-landing-step"] = 4
    harbour.turn()
    assert harbour.orders == [(46, 86), (46, 86)]
