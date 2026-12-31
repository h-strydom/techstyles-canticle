"""The siege weapons of a wave before a wall. Seen in Jinshin War: two Stone Throwers stood still once their riders
were dead, 10 tiles from a wall.

A small stand-in plays the orders of a wave for one round: what each of its people does, and the walls of the other.
"""

import math
import re
from dataclasses import dataclass, field

from rule_facts import of_goals
from stand_in import COMPARE
from wave_passes import Passes

from ror_missions.marching import march
from ror_missions.our_scripts import NUMBERS, script
from ror_missions.ranges import RANGES

IDLE, ATTACKS = -1, 600
SLINGER = 923
THROWER, RIDER = NUMBERS["siege-weapon-class"], NUMBERS["cavalry-class"]
WALL = (20, 0)


@dataclass
class _Man:
    kind: int
    does: int
    at: tuple[int, int] = (10, 0)
    wall: bool = False  # Told to attack the wall.


@dataclass
class _Round:
    wave: list[_Man]
    goals: dict[str, float] = field(default_factory=dict)
    points: dict[str, tuple[int, int]] = field(default_factory=lambda: {"gl-last-x": (10, 0), "gl-camp-x": (60, 0)})
    local: list[_Man] = field(default_factory=list)
    walls: list[tuple[int, int]] = field(default_factory=list)
    here: tuple[int, int] = (0, 0)
    reach: int = 99

    def _value(self, word: str) -> int:
        known = {"breach-passes": 20}
        return int(self.goals.get(word, 0)) if word.startswith("gl-") else known.get(word) or int(word)

    def holds(self, words: list[str]) -> bool:
        if (held := of_goals(words, self._value)) is not None:
            return held
        match words:
            case ["timer-triggered", _]:
                return True
            case ["up-group-size", _, _, how, value]:
                return COMPARE[how](len(self.wave), int(value))
            case ["up-set-target-object", side, _, _]:
                return bool(self.local if side == str(NUMBERS["search-local"]) else self.walls)
            case _:
                raise AssertionError(words)

    def does(self, words: list[str]) -> None:
        orders = {
            "up-target-point",
            "up-modify-group-flag",
            "up-reset-group",
            "up-get-object-data",
            "set-strategic-number",
        }
        if words[0] in {*orders, "disable-timer", "enable-timer", "disable-self"}:
            return
        if words[0] in {
            "up-modify-goal",
            "set-goal",
            "up-get-point",
            "up-set-target-point",
            "up-copy-point",
            "up-get-point-distance",
        }:
            self._note(words)
        else:
            self._search(words)

    def _note(self, words: list[str]) -> None:
        """Keep a number or a place in mind."""
        match words:
            case ["set-goal", name, value]:
                self.goals[name] = int(value)
            case ["up-modify-goal", name, how, value]:
                step = {"c:+": 1, "c:-": -1}.get(how)
                self.goals[name] = self._value(value) if step is None else self._value(name) + step * self._value(value)
            case ["up-get-point", _, name]:
                self.points[name] = self.local[0].at
            case ["up-set-target-point", name]:
                self.here = self.points.get(name, (0, 0))
            case ["up-copy-point", name, other]:
                self.points[name] = self.points.get(other, (0, 0))
            case ["up-get-point-distance", one, other, name]:
                self.goals[name] = math.dist(self.points.get(one, (0, 0)), self.points.get(other, (0, 0)))
            case _:
                raise AssertionError(words)

    def _leave_out(self, data: str, how: str, value: float) -> None:
        kind = data == str(NUMBERS["object-data-class"])
        asked = [float(man.kind if kind else man.does) for man in self.local]
        pairs = zip(self.local, asked, strict=True)
        self.local = [man for man, what in pairs if not COMPARE[how](what, value)]

    def _search(self, words: list[str]) -> None:
        """Find things, leave some out, and give an order to those who are left."""
        match words:
            case ["up-full-reset-search"]:
                self.local, self.walls, self.reach = [], [], 99
            case ["up-reset-search", *_]:
                self.walls = []
            case ["up-set-group", *_]:
                self.local = list(self.wave)
            case ["up-remove-objects", "2", *_]:  # The one piece of a breach among those found around it.
                pass
            case ["up-remove-objects", _, data, how, value]:
                # The game knows this word itself, so the script keeps it. No man here is of that kind.
                self._leave_out(data, how, float(SLINGER if value == "slinger-class" else value))
            case ["up-get-search-state", _]:
                self.goals |= {"gl-found": len(self.local), "gl-found-others": len(self.walls)}
            case ["up-target-objects", *_]:
                for man in self.local:
                    man.wall = True
            case ["up-clean-search", *_]:
                pass
            case _:
                self._far(words)

    def _far(self, words: list[str]) -> None:
        """Look for the walls of the other, so far from here."""
        match words:
            case ["up-filter-distance", _, _, _, far]:
                self.reach = 99 if far == "-1" else int(far)
            case ["up-find-remote", _, kind, *_]:
                if kind == str(NUMBERS["wall-class"]) and math.dist(self.here, WALL) <= self.reach:
                    self.walls.append(WALL)
            case _:
                raise AssertionError(words)


def _told(*wave: _Man) -> list[bool]:
    """Play one round of the orders of a wave with siege weapons, and say who is told to attack the wall."""
    play = _Round(list(wave))
    orders = march({}, siege=True, breaches=True).replace(
        script("general/stuck") + "\n", ""
    )  # Who stands goes home: not played here.
    text = "\n".join(line.partition(";")[0] for line in orders.splitlines())
    for rule in text.split("(defrule")[1:]:
        facts, _, actions = rule.partition("=>")
        lines = [
            [str(each[1]).split() for each in re.finditer(r"^\s*\((.*)\)\s*$", part, re.MULTILINE)]
            for part in (facts, actions)
        ]
        if all(play.holds(words) for words in lines[0]):
            for words in lines[1]:
                play.does(words)
    return [man.wall for man in wave]


def test_throwers_whose_riders_are_dead_attack_the_wall() -> None:
    assert _told(_Man(THROWER, IDLE), _Man(THROWER, IDLE)) == [True, True]
    assert math.dist((10, 0), WALL) > max(RANGES["Slinger"], 6)


def test_only_a_thrower_that_does_nothing_gets_a_new_target() -> None:
    """One that shoots and riders who fight a tower stand still too, and keep what they have."""
    assert _told(_Man(RIDER, ATTACKS), _Man(THROWER, ATTACKS)) == [False, False]
    assert _told(_Man(RIDER, ATTACKS), _Man(THROWER, IDLE), _Man(RIDER, IDLE)) == [False, True, False]


def test_a_wave_without_siege_weapons_has_the_orders_of_before() -> None:
    before = script("general/march").replace("; siege-at-walls\n", "")
    assert march({}, siege=False) == before.replace("; stuck\n", script("general/stuck") + "\n")
    assert march({}, siege=False).count("up-find-remote c: 927") == 1


def test_a_new_wave_gets_its_whole_minute_after_one_that_stood() -> None:
    play = Passes("ave-caesar-2", 3, "gl-stuck", gl_order=1, gl_moved=0, gl_distance=0)
    minute = play.constants["stuck-passes"]
    play.run(picks=True)
    for _ in range(minute - 2):  # The first wave stands, one pass short of going home.
        play.run()
    assert not play.sent_home
    play.run(picks=True)
    for _ in range(minute - 2):
        play.run()
    assert not play.sent_home
    play.run()
    assert play.sent_home
