"""A building that he raises himself sends its men on too (#4284).

Seen in Siege in Canaan on Hard: two new Archery Ranges kept 8 to 13 Bowmen each along their sides.
"""

import math
import re
from dataclasses import dataclass, field

from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.our_scripts import NUMBERS
from ror_missions.settings import rome_id

CANAAN = "ascent-of-egypt-12"
NEW = (70, 36)  # No building of the file stands here.


@dataclass
class _Man:
    at: tuple[float, float]
    sent: tuple[int, int] | None = None


def _compare(one: float, how: str, other: float) -> bool:
    signs = {"<": one < other, "<=": one <= other, ">": one > other, ">=": one >= other, "==": one == other}
    return signs.get(how, one != other)


@dataclass
class _Town:
    """One new Archery Range with idle men around it, and the rules for buildings that are raised later."""

    men: list[_Man]
    goals: dict[str, int] = field(default_factory=dict)
    local: list[object] = field(default_factory=list)
    here: tuple[float, float] = (0, 0)
    bounds: float = 999
    target: object = None

    def value(self, how: str, word: str) -> int:
        if how.startswith("g:"):
            return self.goals.get(word, 0)
        return int(word) if word.lstrip("-").isdigit() else {"gl-ashore": 0}.get(word, 0)

    def point(self, name: str) -> tuple[int, int]:
        return self.goals[name], self.goals[name.removesuffix("-x") + "-y"]

    def holds(self, words: list[str]) -> bool:
        match words:
            case ["true"]:
                return True
            case ["goal", name, value]:
                return self.goals.get(name, 0) == int(value)
            case ["up-compare-goal", name, how, value]:
                return _compare(self.goals.get(name, 0), how.rpartition(":")[2], self.value(how, value))
            case ["up-set-target-object", _, "g:", name]:
                place = self.goals.get(name, 0)
                self.target = self.local[place] if place < len(self.local) else None
                return self.target is not None
            case _:
                raise AssertionError(words)

    def does(self, words: list[str]) -> None:
        match words:
            case ["set-goal", name, value]:
                self.goals[name] = self.value("c:", value)
            case ["up-modify-goal", name, how, word]:
                new, sign = self.value(how, word), how.partition(":")[2]
                self.goals[name] = new if sign == "=" else self.goals.get(name, 0) + new
            case ["up-get-point", _, name]:
                assert self.target == "range"
                self.goals |= {name: NEW[0], name.removesuffix("-x") + "-y": NEW[1]}
            case ["up-set-target-point", name]:
                self.here = self.point(name)
            case ["up-get-point-distance", one, other, name]:
                self.goals[name] = round(math.dist(self.point(one), self.point(other)))
            case ["disable-self"]:
                pass
            case _:
                self._search(words)

    def _search(self, words: list[str]) -> None:
        match words:
            case ["up-full-reset-search"]:
                self.local, self.bounds = [], 999
            case ["up-filter-distance", _, _, _, far]:
                self.bounds = float(far)
            case ["up-find-local", _, kind, *_]:
                self._find(kind)
            case ["up-find-remote", *_]:
                pass
            case ["up-get-search-state", name]:
                self.goals |= {name: len(self.local), "gl-found-others": 0}
            case ["up-remove-objects", _, data, how, value]:
                self._leave_out(data, how, value)
            case ["up-target-point", name, *_]:
                for man in self.local:
                    if isinstance(man, _Man):
                        man.sent = self.point(name)
            case _:
                raise AssertionError(words)

    def _find(self, kind: str) -> None:
        if int(kind) == rome_id("Archery Range"):
            self.local.append("range")
        elif kind == str(NUMBERS["archery-class"]):
            self.local += [man for man in self.men if math.dist(man.at, self.here) <= self.bounds]

    def _leave_out(self, data: str, how: str, value: str) -> None:
        if data != str(NUMBERS["object-data-distance"]):
            return  # All are idle and in no group.
        kind, _, sign = how.rpartition(":")
        far = self.value(f"{kind}:", value)
        men = [man for man in self.local if isinstance(man, _Man)]
        self.local = [man for man in men if not _compare(math.dist(man.at, self.here), sign, far)]


def _later() -> list[tuple[list[list[str]], list[list[str]]]]:
    text = script_for(load(MISSIONS[CANAAN]), CANAAN, 2)
    all_rules = rules(text)
    first = next(
        place for place, rule in enumerate(all_rules) if "(set-goal gl-yard 0)" in rule and "(disable-self)" in rule
    )
    last = max(place for place, rule in enumerate(all_rules) if "gl-yard" in rule)
    found = list[tuple[list[list[str]], list[list[str]]]]()
    for rule in all_rules[first : last + 1]:
        parts = re.sub(r";[^\n]*", "", rule.split("(defconst")[0]).partition("=>")
        lines = [
            [str(each[1]).split() for each in re.finditer(r"^\s*\((.*)\)\s*$", part, re.MULTILINE)]
            for part in (parts[0], parts[2])
        ]
        found.append((lines[0], lines[1]))
    return found


def test_men_at_a_building_that_he_raised_are_sent_to_a_place() -> None:
    town = _Town([_Man((NEW[0] + 2, NEW[1])), _Man((NEW[0], NEW[1] + 2.5))])
    later = _later()
    assert later
    for _ in range(3):
        for facts, actions in later:
            if all(town.holds(words) for words in facts):
                for words in actions:
                    town.does(words)
    places = {man.sent for man in town.men}
    assert len(places) == 1
    (place,) = places
    assert place
    assert 4 < math.dist(place, NEW) <= 30
