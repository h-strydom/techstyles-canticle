"""The posts of an opponent call each other. Seen in the Canyon of Death on Hard: nobody came.

A small stand-in plays the rules of the calls, pass by pass, with his soldiers where the map has them.
"""

import math
import re
from collections.abc import Callable
from dataclasses import dataclass, field

from stand_in import COMPARE

from ror_missions.guards_home import NO_SOLDIER
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.opponents import script_for

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
IDLE, FIGHTS, ALONE = -1, 600, -2
ATTACKED, NEIGHBOUR, FAR, RELIC = (84, 35), (71, 34), (79, 3), (44, 16)  # Posts of the Mononobe.
OURS = ("gl-alarm", "gl-heard", "gl-call", "gl-post", "gl-short", "gl-spare", "gl-gave", "gl-still")

type Place = tuple[float, float]


@dataclass
class _Man:
    at: Place
    does: int = IDLE
    goes: Place | None = None  # Where an order sent him.


@dataclass
class _Canyon:
    men: list[_Man]
    text: str
    hard: bool
    start: dict[int, Place]  # Where each man stood at the start.
    foes: list[Place] = field(default_factory=list)
    goals: dict[int, float] = field(default_factory=dict)
    local: list[_Man] = field(default_factory=list)
    remote: list[Place] = field(default_factory=list)
    here: Place = (0, 0)
    reach: float = 999
    spent: set[int] = field(default_factory=set)
    names: dict[str, int] = field(init=False)
    rules: list[tuple[list[list[str]], ...]] = field(init=False)

    def __post_init__(self) -> None:
        self.names = {str(f[1]): int(f[2]) for f in re.finditer(r"\(defconst (\S+) (\d+)\)", self.text)}
        lines = (line.partition(";")[0] for line in self.text.splitlines() if not line.startswith("(defconst"))
        plain = "\n".join(lines)
        self.rules = [
            tuple(
                [str(each[1]).split() for each in re.finditer(r"^\s*\((.*)\)\s*$", part, re.MULTILINE)]
                for part in (facts, actions)
            )
            for rule in plain.split("(defrule")[1:]
            for facts, _, actions in [rule.partition("=>")]
            if any(name in rule for name in OURS)
        ]

    def number(self, name: str) -> int:
        return self.names[name]

    def value(self, word: str) -> float:
        return self.goals.get(self.names[word], -1) if word in self.names else float(word)

    def point(self, name: str) -> Place:
        first = self.number(name)
        return self.goals[first], self.goals[first + 1]

    def holds(self, words: list[str]) -> bool:
        match words:
            case ["true"]:
                return True
            case ["difficulty", "<=", "1"]:
                return self.hard
            case ["goal", name, value]:
                return self.value(name) == float(value)
            case ["up-compare-goal", name, how, value]:
                return COMPARE[how.removeprefix("c:")](self.value(name), float(value))
            case ["up-set-target-object", _, _, _]:
                return bool(self.remote)
            case _:
                raise AssertionError(words)

    def does(self, words: list[str]) -> None:
        if words[0] in {"set-goal", "up-modify-goal", "up-get-search-state", "up-get-point"}:
            self._note(words)
        elif words[0] != "disable-self":
            self._search(words)

    def _note(self, words: list[str]) -> None:
        """Keep a number in mind."""
        match words:
            case ["set-goal", name, value]:
                self.goals[self.number(name)] = float(value)
            case ["up-modify-goal", name, how, value]:
                was, by = self.goals.get(self.number(name), -1), self.value(value)
                made = {"=": by, "-": was - by, "min": min(was, by)}[how.partition(":")[2]]
                self.goals[self.number(name)] = made
            case ["up-get-search-state", name]:
                first = self.number(name)
                self.goals[first], self.goals[first + 2] = len(self.local), len(self.remote)
            case ["up-get-point", _, name]:
                first = self.number(name)
                self.goals[first], self.goals[first + 1] = self.remote[0]
            case _:
                raise AssertionError(words)

    def _search(self, words: list[str]) -> None:
        """Find people, leave some out, and send those who are left."""
        match words:
            case ["up-full-reset-search"]:
                self.local, self.remote, self.reach = [], [], 999
            case ["up-set-target-point", name]:
                self.here = self.point(name)
            case ["up-filter-distance", _, _, _, far]:
                self.reach = float(far)
            case ["up-find-local" | "up-find-remote" as side, _, kind, *_]:
                if kind == "906":  # Here all the people are of one kind.
                    self._find(side)
            case ["up-remove-objects", _, data, how, value]:
                self._leave_out(data, how, value)
            case ["up-target-point", name, *_]:
                for man in self.local:
                    man.goes, man.does = self.point(name), FIGHTS
            case _:
                raise AssertionError(words)

    def _find(self, side: str) -> None:
        if side == "up-find-local":
            self.local += [man for man in self.men if math.dist(man.at, self.here) <= self.reach]
        else:
            self.remote += [foe for foe in self.foes if math.dist(foe, self.here) <= self.reach]

    def _leave_out(self, data: str, how: str, value: str) -> None:
        kind, _, rest = how.rpartition(":")
        asked = self.value(value) if kind == "g" else float(value)
        of: dict[str, Callable[[int, _Man], float]] = {
            "5": lambda _, man: man.does,
            "73": lambda _, __: ALONE,
            "-1": lambda index, _: index,
            "44": lambda _, man: math.dist(man.at, self.here),
        }
        self.local = [man for index, man in enumerate(self.local) if not COMPARE[rest](of[data](index, man), asked)]

    def passes(self, time: int) -> None:
        self.goals[self.number("gl-time")] = time
        for place, (facts, actions) in enumerate(self.rules):
            if place not in self.spent and all(self.holds(words) for words in facts):
                for words in actions:
                    self.does(words)
                if ["disable-self"] in actions:
                    self.spent.add(place)

    def sent(self, post: Place) -> list[bool]:
        """Say of the men who started at a post whether an order has sent them somewhere."""
        return [man.goes is not None for man in self.men if math.dist(self.start[id(man)], post) <= 3]


def _canyon(*, hard: bool = True) -> _Canyon:
    mononobe = load(MISSIONS["yamato-5"]).players[1]
    men = [_Man((thing.x, thing.y)) for thing in mononobe.objects if _a_soldier(thing.kind)]
    text = script_for(load(MISSIONS["yamato-5"]), "yamato-5", 2)
    return _Canyon(men, text, hard, {id(man): man.at for man in men})


def _a_soldier(kind: int) -> bool:
    return object_name(kind) not in NO_SOLDIER


def test_an_attack_on_a_post_calls_its_neighbours_once_on_hard() -> None:
    canyon = _canyon()
    canyon.foes = [(86, 34)]
    canyon.passes(40)
    assert canyon.sent(NEIGHBOUR)
    assert all(canyon.sent(NEIGHBOUR))
    assert not any(canyon.sent(FAR))
    called = [man for man in canyon.men if man.goes]
    assert 0 < len(called) <= 20  # Of 75: you still pick your fights.
    assert all(man.goes == (86, 34) for man in called)
    for man in called:
        man.goes, man.does = None, IDLE
    canyon.passes(42)
    assert not [man for man in canyon.men if man.goes]  # Once for each alarm.


def test_nobody_is_called_below_hard() -> None:
    canyon = _canyon(hard=False)
    canyon.foes = [(86, 34)]
    canyon.passes(40)
    assert not [man for man in canyon.men if man.goes]


def test_the_guard_of_the_relic_stays() -> None:
    canyon = _canyon()
    canyon.foes = [(62, 14)]
    canyon.passes(40)
    assert not any(canyon.sent(RELIC))


def test_after_the_alarm_as_many_go_back_as_a_post_is_short() -> None:
    canyon = _canyon()
    canyon.foes = [(86, 34)]
    canyon.passes(40)
    called = [man for man in canyon.men if man.goes]
    for man in called:  # They have walked to the post that called, and the person is gone.
        man.at, man.goes, man.does = ATTACKED, None, IDLE
    canyon.foes = []
    for time in range(42, 130, 2):
        canyon.passes(time)
        for man in canyon.men:
            if man.goes:
                man.at, man.goes, man.does = man.goes, None, IDLE
    at_home = [man for man in canyon.men if math.dist(man.at, NEIGHBOUR) <= 10]
    before = [man for man in canyon.men if math.dist(canyon.start[id(man)], NEIGHBOUR) <= 10]
    assert len(at_home) >= len(before)
