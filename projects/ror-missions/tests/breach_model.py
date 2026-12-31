"""A model of one wave before a wall, which runs the rules of a script that are about it (breach.per).

With them run fight.per, which sends a wave at a soldier within 7 tiles, and the older order of march.per onto a
target within 8: both stand in the same pass and set `gl-order` to 0. A model that left them out was green while no wave
in the game began a breach (#4335).

What it takes for granted, and what was seen of that in the game on 2026-12-31 (try 121, walled_ways.py):
- seen: a search finds wall pieces; a default order at the piece chosen last is an attack, and men keep to it while
  they are shot at; the hit points of a piece and what a man does can be read.
- not seen: that the later of two orders in one pass holds; that a list sorted by distance starts with the nearest;
  that men before a wall stay within a few tiles of where they stood; `sn-wall-targeting-mode` set in mid-game.
"""

import math
import operator
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import cache
from typing import cast

from rule_facts import of_goals

from ror_missions.opponents import script_of
from ror_missions.our_scripts import script
from ror_missions.walled import made

INFANTRY, ARCHER, WALL, TOWER, VILLAGER, HOUSE, SIEGE = 906, 900, 927, 952, 904, 903, 913
SLINGER = 923
FOE = 0  # What a man is told by fight.per: to attack-move onto a soldier.
HITPOINTS = "10"
COMPARED: dict[str, Callable[[int, int], bool]] = {"g:<": operator.lt, "g:>": operator.gt, "g:>=": operator.ge}
type Spot = tuple[int, int]


@dataclass
class Man:
    kind: int
    at: Spot


@cache
def _script() -> str:
    original, his = made("plain")
    return script_of(original, "walled-town", 2, his)


def _bodies(text: str) -> list[str]:
    """Give the rules, without the line that the whole script adds to leave out who was converted."""
    plain = re.sub(r"\n\s*\(up-remove-objects 1 20 != \d+\)", "", text)
    return [rule.split("\n)")[0] for rule in plain.split("(defrule")[1:]]


def _rules() -> list[tuple[list[str], list[str]]]:
    """Give the rules of the parts that are about a wave before a wall, in the order of the whole script."""
    text = _script()
    passes = cast("list[str]", re.findall(r"\(defconst breach-passes (\d+)\)", text))
    parts = {
        body
        for name in ("breach-hold", "fight", "breach", "breach-strike")
        for body in _bodies(script(f"general/{name}"))
    }
    found: list[tuple[list[str], list[str]]] = []
    for body in _bodies(text):
        near = "(goal gl-order 2)" in body and "gl-distance <= 8" in body
        if near or body in parts:
            sides = body.replace("c:>= breach-passes", f"c:>= {passes[0]}").split("=>")
            facts, actions = (cast("list[str]", re.findall(r"^\s*\((.*)\)\s*$", side, re.MULTILINE)) for side in sides)
            found.append((facts, actions))
    assert parts <= set(_bodies(text))  # A part that the script words otherwise would be left out in silence.
    return found


@dataclass
class Wave:
    """The wave, and what there is to see. Its first man is the first of `men`; his target is the nearest."""

    men: list[Man]
    camp: Spot = (90, 60)
    walls: set[Spot] = field(default_factory=set)
    towers: set[Spot] = field(default_factory=set)
    villagers: set[Spot] = field(default_factory=set)
    soldiers: set[Spot] = field(default_factory=set)  # Who fights by hand, as `archers` and `slingers` do not.
    archers: set[Spot] = field(default_factory=set)
    slingers: set[Spot] = field(default_factory=set)
    houses: set[Spot] = field(default_factory=set)
    hitpoints: dict[Spot, int] = field(default_factory=dict)
    goals: dict[str, int] = field(default_factory=dict)
    points: dict[str, Spot] = field(default_factory=dict)
    local: list[Man] = field(default_factory=list)
    remote: list[tuple[int, Spot]] = field(default_factory=list)
    chosen: tuple[int, Spot] | None = None  # It stays chosen until another is, over rules and passes.
    radius: int = 999
    centre: Spot = (0, 0)
    off: set[int] = field(default_factory=set)
    home: bool = False
    auto_walls: bool = False  # sn-wall-targeting-mode
    numbers: dict[Spot, int] = field(default_factory=dict)  # Each thing that was seen has a number of its own.
    # Of the last pass: what each man was told last, by his place among the men.
    told: dict[int, int] = field(default_factory=dict)

    def _value(self, word: str) -> int:
        return self.goals.get(word, 0) if word.startswith("gl-") else int(word)

    def _place(self, name: str) -> Spot:
        return self.points.get(name, (0, 0))

    def _true(self, fact: str) -> bool:
        words = fact.split()
        if (held := of_goals(words, self._value)) is not None:
            return held
        match words:
            case ["timer-triggered", _]:
                return True
            case ["up-set-target-object", side, "c:", "0"]:
                if side == "1" and self.local:
                    self.chosen = self.local[0].kind, self.local[0].at
                if side == "2" and self.remote:
                    self.chosen = self.remote[0]
                return bool(self.local if side == "1" else self.remote)
            case ["up-group-size", "c:", _, ">", "0"]:
                return bool(self.men)
            case ["up-group-size", "c:", _, "<", "1"]:
                return not self.men
            case _:
                raise ValueError(fact)

    def _search(self, words: list[str]) -> None:
        match words:
            case ["up-full-reset-search"]:
                self.local, self.remote, self.radius = [], [], 999
            case ["up-reset-search", mine, _, theirs, _]:
                self.local = [] if mine == "1" else self.local
                self.remote, self.radius = ([], 999) if theirs == "1" else (self.remote, self.radius)
            case ["up-set-group", "1", "c:", _]:
                self.local = list(self.men)
            case ["up-set-target-point", name]:
                self.centre = self._place(name)
            case ["up-filter-distance", "c:", "-1", "c:", far]:
                self.radius = int(far)
            case ["up-find-remote", "c:", kind, "c:", most]:
                self._find(SLINGER if kind == "slinger-class" else int(kind), int(most))
            case ["up-clean-search", side, data, _]:
                self._sort(side, data)
            case ["up-remove-objects", *rest]:
                self._remove(rest)
            case ["up-get-search-state", "gl-found"]:
                self.goals["gl-found"], self.goals["gl-found-others"] = len(self.local), len(self.remote)
            case _:
                raise ValueError(words)

    def _data(self, data: str, at: Spot) -> float:
        """Give the hit points of a thing, or how far it is from the point."""
        return self.hitpoints.get(at, 100) if data == HITPOINTS else math.dist(at, self.centre)

    def _sort(self, side: str, data: str) -> None:
        """Put the nearest to the point first, or who has the fewest hit points."""
        if side == "1":
            self.local.sort(key=lambda man: self._data(data, man.at))
        else:
            self.remote.sort(key=lambda each: self._data(data, each[1]))

    def _find(self, kind: int, most: int) -> None:
        things = {WALL: self.walls, TOWER: self.towers, VILLAGER: self.villagers}
        things |= {INFANTRY: self.soldiers, ARCHER: self.archers, SLINGER: self.slingers, HOUSE: self.houses}
        # The game promises no order: a search for few can give the neighbours of the one that is meant.
        near = sorted(each for each in things.get(kind, set()) if math.dist(each, self.centre) <= self.radius)[:most]
        self.remote += [(kind, each) for each in near]
        for each in near:
            _ = self.numbers.setdefault(each, len(self.numbers) + 1)

    def _remove(self, words: list[str]) -> None:
        match words:
            case ["1", "2", "==", kind]:
                self.local = [man for man in self.local if str(man.kind) != kind]
            case ["2", data, how, name] if how in COMPARED and data != "0":
                against = COMPARED[how]
                self.remote = [e for e in self.remote if not against(int(self._data(data, e[1])), self._value(name))]
            case ["2", "0", "g:!=", name]:
                self.remote = [each for each in self.remote if self.numbers[each[1]] == self._value(name)]
            case _:
                raise ValueError(words)

    def _set(self, words: list[str]) -> None:
        match words:
            case ["set-goal", name, value] | ["up-modify-goal", name, "g:=", value]:
                self.goals[name] = self._value(value)
            case ["up-modify-goal", name, "c:=", value]:
                self.goals[name] = int(value)
            case ["up-modify-goal", name, "c:+", value]:
                self.goals[name] = self._value(name) + int(value)
            case ["up-modify-goal", name, "c:-", value]:
                self.goals[name] = self._value(name) - int(value)
            case ["up-get-point", "12", name]:
                assert self.chosen
                self.points[name] = self.chosen[1]
                self.goals[name], self.goals[f"{name}-y"] = self.chosen[1]
            case ["up-copy-point", name, other]:
                self.points[name] = self._place(other)
            case ["up-get-object-data", "0", name]:
                assert self.chosen
                self.goals[name] = self.numbers[self.chosen[1]]
            case ["up-get-object-data", data, name] if data == HITPOINTS:
                assert self.chosen
                self.goals[name] = self.hitpoints.get(self.chosen[1], 100)
            case ["up-get-point-distance", one, other, name]:
                self.goals[name] = int(math.dist(self._place(one), self._place(other)))
            case _:
                raise ValueError(words)

    def _do(self, action: str, rule: int) -> None:
        words = action.split()
        match words:
            case ["disable-self"]:
                self.off.add(rule)
            case ["up-target-objects", option, *_]:
                aims = self.remote[:1] if option == "0" else [self.chosen] if self.chosen else []
                self.told |= {self.men.index(man): kind for man in self.local for kind, _ in aims}
            case ["up-target-point", "gl-foe-x", *_]:
                self.told |= {self.men.index(man): FOE for man in self.local}
            case ["up-target-point", "gl-home-x", *_]:
                self.home = True
            case ["set-strategic-number", "262", value]:
                self.auto_walls = value == "1"
            case ["up-modify-group-flag" | "up-reset-group", *_]:
                pass
            case ["set-goal" | "up-modify-goal" | "up-get-point" | "up-get-point-distance", *_]:
                self._set(words)
            case ["up-get-object-data" | "up-copy-point", *_]:
                self._set(words)
            case _:
                self._search(words)

    def _march(self) -> None:
        """Play march.per up to its older order: the nearest target and how far it is."""
        own = self.points["gl-own-x"]
        targets = [(HOUSE, each) for each in self.houses] + [(TOWER, each) for each in self.towers]
        goal = min(targets, key=lambda each: math.dist(each[1], own), default=None)
        if self.goals["gl-order"] == 1 and goal:
            self.points["gl-goal-x"], self.chosen = goal[1], goal
            self.goals["gl-order"] = 2
        self.goals["gl-distance"] = int(math.dist(own, self.points["gl-goal-x"]))

    def _gather(self) -> None:
        """Play wave.per: the wave anew, the place of its first man, and the camp as its goal for now."""
        self.local, self.remote, self.radius = list(self.men), [], 999
        self.goals["gl-order"] = int(bool(self.men))
        if self.men:
            self.points["gl-own-x"] = self.centre = self.men[0].at
        self.points["gl-goal-x"] = self.camp

    def passes(self, count: int = 1) -> dict[int, int]:
        """Give what each man was told last, after so many passes of the order timer."""
        rules = _rules()
        for _ in range(count):
            self.told = {}
            self._gather()
            for place, (facts, actions) in enumerate(rules):
                if "gl-distance <= 8" in str(facts):
                    self._march()
                if place not in self.off and all(self._true(fact) for fact in facts):
                    for action in actions:
                        self._do(action, place)
            self.goals["gl-left"] = 0  # start.per and wave.per turn the 2 of a new wave into 0, in front.
        return self.told

    def new_wave(self) -> None:
        """Play the pass of a pick: the pick stands in front of these rules and says 2."""
        self.goals["gl-left"], self.home = 2, False
        _ = self.passes()
