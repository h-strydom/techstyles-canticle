"""A wave before a closed wall breaks it: the user, 2026-12-30: "destroy the walls then the towers ... Archers should
focus the towers or units behind the walls. If they can path through to get to the towers they should" (#4335).

The rules of a script run here on a model of one wave, the wall that it sees and the way that it makes.
"""

import math
import re
from dataclasses import dataclass, field
from functools import cache
from typing import cast

import pytest
from rule_facts import of_goals

from ror_missions.opponents import script_of
from ror_missions.walled import made

INFANTRY, ARCHER, WALL, TOWER, VILLAGER, BUILDING, SIEGE = 906, 900, 927, 952, 904, 903, 913
HITPOINTS = "10"
type Spot = tuple[int, int]


@cache
def _script(variant: str = "plain") -> str:
    original, his = made(variant)
    return script_of(original, "walled-town", 2, his)


def _rules(text: str) -> list[tuple[list[str], list[str]]]:
    """Give the rules of the breach, which stand in one piece in front of the older order onto a wall."""
    part = text[text.index("(defconst gl-breach-x") : text.index("; The first ability")]
    found: list[tuple[list[str], list[str]]] = []
    passes = cast("list[str]", re.findall(r"\(defconst breach-passes (\d+)\)", part))
    for rule in part.replace("c:>= breach-passes", f"c:>= {passes[0]}").split("(defrule")[1:]:
        facts, actions = (
            cast("list[str]", re.findall(r"^\s*\((.*)\)\s*$", side, re.MULTILINE))
            for side in rule.split("\n)")[0].split("=>")
        )
        found.append((facts, actions))
    return found


@dataclass
class _Wave:
    """The wave, where its first man stands, and what there is to see.

    `up-target-objects 1` sends at what `up-set-target-object` chose last, and 0 at the list of the search.
    """

    at: Spot = (60, 60)
    goal: Spot = (90, 60)
    walls: set[Spot] = field(default_factory=set)
    towers: set[Spot] = field(default_factory=set)
    villagers: set[Spot] = field(default_factory=set)
    soldiers: set[Spot] = field(default_factory=set)
    houses: set[Spot] = field(default_factory=set)
    busy: set[int] = field(default_factory=set)  # The classes of the wave that do something.
    hitpoints: dict[Spot, int] = field(default_factory=dict)
    chosen: tuple[int, Spot] | None = None  # It stays chosen until another is, over rules and passes.
    home: bool = False
    left: int = 0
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
        if word == "gl-left":
            return self.left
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
                if self.remote:
                    self.chosen = self.remote[0]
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
            case ["up-find-remote", "c:", kind, "c:", most]:
                self._find(int(kind), int(most))
            case ["up-clean-search", "2", *_]:
                self.remote.sort(key=lambda each: math.dist(each[1], self.centre))
            case ["up-remove-objects", *rest]:
                self._remove(rest)
            case ["up-get-search-state", "gl-found"]:
                self.goals["gl-found"], self.goals["gl-found-others"] = len(self.local), len(self.remote)
            case _:
                raise ValueError(words)

    def _find(self, kind: int, most: int) -> None:
        things = {WALL: self.walls, TOWER: self.towers, VILLAGER: self.villagers}
        things |= {INFANTRY: self.soldiers, BUILDING: self.houses}
        # The game promises no order: a search for few can give the neighbours of the one that is meant.
        near = sorted(each for each in things.get(kind, set()) if math.dist(each, self.centre) <= self.radius)[:most]
        self.remote += [(kind, each) for each in near]
        for each in near:
            _ = self.numbers.setdefault(each, len(self.numbers) + 1)

    def _remove(self, words: list[str]) -> None:
        match words:
            case ["1", "20", "!=", _]:  # Nobody was converted.
                pass
            case ["1", "2", "==", kind]:
                self.local = [each for each in self.local if str(each) != kind]
            case ["1", "2", "!=", kind]:
                self.local = [each for each in self.local if str(each) == kind]
            case ["1", "5", "==", "-1"]:
                self.local = [each for each in self.local if each in self.busy]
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
                self.orders += [(man, kind) for man in self.local for kind, _ in aims]
            case ["up-target-point", "gl-home-x", *_]:
                self.home = True
            case ["up-modify-group-flag" | "up-reset-group", *_]:
                pass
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
            # In the pass after a pick, start.per turns the 2 into 1 and wave.per turns that into 0, both in front.
            self.left = 0
            self._pass(rules)
        return self.orders

    def new_wave(self, *, variant: str = "plain") -> None:
        """Play the pass of a pick: the pick stands in front of these rules and says 2."""
        self.left, self.home, self.orders = 2, False, []
        self._pass(_rules(_script(variant)))

    def _pass(self, rules: list[tuple[list[str], list[str]]]) -> None:
        self.goals["gl-order"] = 1
        for place, (facts, actions) in enumerate(rules):
            if place not in self.off and all(self._true(fact) for fact in facts):
                for action in actions:
                    self._do(action, place)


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


def test_a_new_wave_knows_nothing_of_the_wall_that_the_last_one_broke() -> None:
    wave = _closed()
    _ = wave.passes(6)
    wave.walls.clear()
    _ = wave.passes(3)
    wave.new_wave()
    assert not wave.passes(20)


def test_a_wave_before_a_wall_that_it_cannot_reach_goes_home_after_about_two_minutes() -> None:
    wave = _closed()
    _ = wave.passes(15)
    assert not wave.home
    _ = wave.passes(15)
    assert wave.home


def test_a_wave_that_is_bringing_a_piece_down_stays() -> None:
    wave = _closed()
    for left in range(60, 0, -1):
        wave.hitpoints = dict.fromkeys(wave.walls, left)
        _ = wave.passes(1)
    assert not wave.home


def test_a_wave_that_stops_now_and_then_on_its_way_breaks_nothing() -> None:
    wave = _closed()
    for moved in (0, 6, 0, 0, 6, 0, 0, 0, 6, 0, 0, 6):
        wave.moved = moved
        assert not wave.passes(1)


@pytest.mark.parametrize(
    "fight",
    [
        {"soldiers": {(67, 60)}},  # Beside an open road.
        {"villagers": {(66, 62)}},
        {"houses": {(66, 58)}},
        {"men": (SIEGE, INFANTRY), "busy": {SIEGE}},  # A thrower shoots at what is farther off.
    ],
)
def test_a_wave_that_stands_to_fight_beside_a_wall_leaves_the_wall_alone(fight: dict[str, object]) -> None:
    wave = _closed()
    for name, value in fight.items():
        setattr(wave, name, value)
    assert not [each for each in wave.passes(20) if each[1] == WALL]
