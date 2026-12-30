"""A wave before a closed wall breaks it: the user, 2026-12-30: "destroy the walls then the towers ... Archers should
focus the towers or units behind the walls. If they can path through to get to the towers they should" (#4335).

The rules of a script run here on a model of one wave, the wall that it sees and the way that it makes.
"""

import math
import re
from dataclasses import dataclass, field
from functools import cache
from typing import cast

from rule_facts import of_goals

from ror_missions.opponents import script_of
from ror_missions.walled import made

INFANTRY, ARCHER, WALL, TOWER, VILLAGER = 906, 900, 927, 952, 904
NAMES = {"gl-order": 0, "gl-left": 0}
type Spot = tuple[int, int]


@cache
def _script(variant: str = "plain") -> str:
    original, his = made(variant)
    return script_of(original, "walled-town", 2, his)


def _rules(text: str) -> list[tuple[list[str], list[str]]]:
    pairs = cast("list[tuple[str, str]]", re.findall(r"\(defconst (gl-[\w-]+) (\d+)\)", text))
    constants = dict(pairs)
    found: list[tuple[list[str], list[str]]] = []
    for rule in text.split("(defrule")[1:]:
        body = rule.split("\n)")[0]
        if "gl-breach" not in body:
            continue
        for name in sorted(constants, key=len, reverse=True):
            if not name.startswith("gl-breach") and name not in {"gl-order", "gl-left"}:
                body = re.sub(rf"{name}(?![\w-])", name, body)
        facts, actions = (
            cast("list[str]", re.findall(r"^\s*\((.*)\)\s*$", part, re.MULTILINE)) for part in body.split("=>")
        )
        found.append((facts, actions))
    return found


@dataclass
class _Wave:
    """The wave, where its first man stands, and what there is to see."""

    at: Spot = (60, 60)
    goal: Spot = (90, 60)
    walls: set[Spot] = field(default_factory=set)
    towers: set[Spot] = field(default_factory=set)
    villagers: set[Spot] = field(default_factory=set)
    men: tuple[int, ...] = (INFANTRY, ARCHER)
    goals: dict[str, int] = field(default_factory=dict)
    local: list[int] = field(default_factory=list)
    remote: list[tuple[int, Spot]] = field(default_factory=list)
    radius: int = 999
    centre: Spot = (0, 0)
    moved: int = 0
    numbers: dict[Spot, int] = field(default_factory=dict)  # Each thing that was seen has a number of its own.
    off: set[int] = field(default_factory=set)
    # Of each pass: who was ordered at what.
    orders: list[tuple[int, int]] = field(default_factory=list)  # The class of the man and of what he was sent at.

    def _value(self, word: str) -> int:
        fixed = {"gl-moved": self.moved, "gl-distance": int(math.dist(self.at, self.goal))}
        if word in fixed:
            return fixed[word]
        return self.goals.get(word, 0) if word.startswith("gl-") else int(word)

    def _place(self, name: str) -> Spot:
        fixed = {"gl-own-x": self.at, "gl-goal-x": self.goal}
        if name in fixed:
            return fixed[name]
        return self.goals.get(name, 0), self.goals.get(f"{name}-y", 0)

    def _true(self, fact: str) -> bool:
        words = fact.split()
        if (held := of_goals(words, self._value)) is not None:
            return held
        match words:
            case ["timer-triggered", _]:
                return True
            case ["up-set-target-object", "2", "c:", "0"]:
                return bool(self.remote)
            case ["up-group-size", *_]:
                return True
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
            case ["up-find-remote", "c:", kind, "c:", _]:
                self._find(int(kind))
            case ["up-clean-search", "2", *_]:
                self.remote.sort(key=lambda each: math.dist(each[1], self.centre))
            case ["up-remove-objects", *rest]:
                self._remove(rest)
            case ["up-get-search-state", "gl-found"]:
                self.goals["gl-found"], self.goals["gl-found-others"] = len(self.local), len(self.remote)
            case _:
                raise ValueError(words)

    def _find(self, kind: int) -> None:
        things = {WALL: self.walls, TOWER: self.towers, VILLAGER: self.villagers}.get(kind, set())
        near = sorted(each for each in things if math.dist(each, self.centre) <= self.radius)
        self.remote += [(kind, each) for each in near]
        for each in near:
            _ = self.numbers.setdefault(each, len(self.numbers) + 1)

    def _remove(self, words: list[str]) -> None:
        match words:
            case ["1", "20", "!=", _]:  # Nobody was converted.
                pass
            case ["1", "2", "==", kind]:
                self.local = [each for each in self.local if str(each) != kind]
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
                self.goals[name], self.goals[f"{name}-y"] = self.remote[0][1]
            case ["up-get-object-data", "0", name]:
                self.goals[name] = self.numbers[self.remote[0][1]]
            case ["up-get-point-distance", one, other, name]:
                self.goals[name] = int(math.dist(self._place(one), self._place(other)))
            case _:
                raise ValueError(words)

    def _do(self, action: str, rule: int) -> None:
        words = action.split()
        match words:
            case ["disable-self"]:
                self.off.add(rule)
            case ["up-target-objects", *_]:
                if self.remote:
                    self.orders += [(man, self.remote[0][0]) for man in self.local]
            case ["set-goal" | "up-modify-goal" | "up-get-point" | "up-get-point-distance" | "up-get-object-data", *_]:
                self._set(words)
            case _:
                self._search(words)

    def passes(self, count: int, *, variant: str = "plain") -> list[tuple[int, int]]:
        """Give the orders of so many passes of the order timer."""
        rules = _rules(_script(variant))
        assert rules
        self.orders = []
        for _ in range(count):
            self.goals["gl-order"] = 1
            for place, (facts, actions) in enumerate(rules):
                if place not in self.off and all(self._true(fact) for fact in facts):
                    for action in actions:
                        self._do(action, place)
        return self.orders


def _closed() -> _Wave:
    """Stand a wave before a wall with a tower and a villager behind it."""
    return _Wave(at=(66, 60), walls={(70, y) for y in range(50, 71)}, towers={(73, 62)}, villagers={(74, 58)})


def test_those_who_fight_by_hand_break_the_wall_and_those_who_shoot_leave_it() -> None:
    orders = _closed().passes(6)
    assert (INFANTRY, WALL) in orders
    assert (ARCHER, TOWER) in orders
    assert (ARCHER, WALL) not in orders


def test_those_who_shoot_take_who_stands_behind_the_wall_where_no_tower_is_near() -> None:
    wave = _closed()
    wave.towers = set()
    assert (ARCHER, VILLAGER) in wave.passes(6)


def test_a_wave_that_walks_to_a_gap_leaves_the_wall_alone() -> None:
    wave = _closed()
    wave.moved = 6  # It makes its way, although for a while no nearer.
    assert not wave.passes(20)


def test_once_the_piece_is_gone_the_wave_goes_on_and_takes_the_tower() -> None:
    wave = _closed()
    _ = wave.passes(6)
    wave.walls.discard((wave.goals["gl-breach-x"], wave.goals["gl-breach-x-y"]))
    wave.moved, wave.at = 6, (71, 60)
    orders = wave.passes(3)
    assert not [each for each in orders if each[1] == WALL]
    assert (INFANTRY, TOWER) in orders


def test_a_wave_that_sees_no_wall_gets_no_order_of_these_rules() -> None:
    wave = _Wave(towers={(63, 60)}, villagers={(62, 60)})
    assert not wave.passes(20)
