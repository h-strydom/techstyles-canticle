"""A wave that has just left stays out, whatever else the script does in the passes around it.

The rules of the script run in order, as in the game. A goal begins with -1, and the game counts a new group only when
the script runs again.
"""

import operator
import re
from collections.abc import Callable

import pytest

from ror_missions.comfort import switched_on
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.opponents import script_for

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
# Ships of Naval Warfare, soldiers of Siege in Canaan, and the soldiers who take turns at the farms of the slaves.
SENDERS = [("ascent-of-egypt-10", 2), ("ascent-of-egypt-12", 2), ("enemies-of-rome-3", 2)]
BUILDERS = SENDERS[:2]  # The third has no builder who writes while a wave leaves.
LATE, PAUSE_AT_LEAST = 3000, 60  # A time after every first wave, and less than every pause.
MODERATE, HARD = 2, 1
COMPARE: dict[str, Callable[[int, int], bool]] = {
    **{"==": operator.eq, "!=": operator.ne, ">=": operator.ge},
    **{"<=": operator.le, ">": operator.gt, "<": operator.lt},
}
CHANGE: dict[str, Callable[[int, int], int]] = {
    **{"=": lambda _, by: by, "+": operator.add, "-": operator.sub, "/": lambda value, by: value // by},
    **{"*": operator.mul, "min": min, "max": max},
}
# What a builder of the town waits for, before he looks for a place far away.
BUILDER = ("dropsite-min-distance", "building-type-count-total", "up-pending-objects", "can-build")


def _lines(part: str) -> list[list[str]]:
    return [str(found[1]).split() for found in re.finditer(r"^\s*\((.*)\)\s*$", part, re.MULTILINE)]


class _Stand:
    def __init__(self, text: str) -> None:
        plain = "\n".join(line.partition(";")[0] for line in text.splitlines())
        self.names: dict[str, int] = {
            str(found[1]): int(found[2]) for found in re.finditer(r"\(defconst (\S+) (-?\d+)\)", plain)
        }
        self.rules: list[tuple[list[list[str]], list[list[str]]]] = [
            (_lines(facts), _lines(actions))
            for facts, _, actions in (rule.partition("=>") for rule in plain.split("(defrule")[1:])
        ]
        self.goals: dict[int, int] = {}
        self.gone: set[int] = set()
        self.group: int = 0
        self.picked: int = 0  # Those whom the game counts from the next pass on.
        self.home: int = 0  # How often the wave was sent home.
        self.timer: bool = False
        self.builds: bool = False  # Whether a builder of the town finds his reason.
        self.out: bool = False  # Whether the search holds only those who are out with a wave.
        self.sees: bool = False  # Whether the search holds something of the person.
        self.time: int = 0
        self.level: int = MODERATE

    def value(self, word: str) -> int:
        return self.names.get(word, int(word) if word.lstrip("-").isdigit() else 0)

    def goal(self, word: str) -> int:
        return self.goals.get(self.value(word), -1)

    def holds(self, fact: list[str]) -> bool:
        match fact:
            case ["true"]:
                found = True
            case ["difficulty", how, level]:
                found = COMPARE[how](self.level, int(level))
            case ["goal", name, other]:
                found = self.goal(name) == self.value(other)
            case ["up-compare-goal", name, how, other]:
                by = self.goal(other) if how.startswith("g:") else self.value(other)
                found = COMPARE[how.removeprefix("g:").removeprefix("c:")](self.goal(name), by)
            case ["timer-triggered", "2"]:
                found = self.timer
            case ["up-group-size", "c:", "wave", how, size]:
                found = COMPARE[how](self.group, int(size))
            case [word, *_]:
                found = self.builds and word in BUILDER
            case _:
                found = False
        return found

    def do(self, action: list[str]) -> None:
        match action:
            case ["set-goal", name, value]:
                self.goals[self.value(name)] = self.value(value)
            case ["up-modify-goal", name, how, other]:
                kind, _, sign = how.partition(":")
                by = self.goal(other) if kind == "g" else self.value(other)
                self.goals[self.value(name)] = CHANGE[sign](self.goal(name), by)
            case ["up-get-fact", "game-time", _, name]:
                self.goals[self.value(name)] = self.time
            case ["up-get-search-state", name]:
                found = self.group if self.out else 30  # 30 of our own are there, and 30 of the person once looked for.
                for place, value in enumerate((found, found, 30 * self.sees, 30 * self.sees)):
                    self.goals[self.value(name) + place] = value
            case ["up-full-reset-search"] | ["up-remove-objects", _, _, "!=", "wave"] | ["up-find-remote", *_]:
                self._searches(action[0])
            case ["up-create-group", _, _, "c:", "wave"]:
                self.picked = 3
            case ["up-reset-group", "c:", "wave"]:
                self.group = self.picked = 0
            case ["up-target-point", "gl-home-x", *_] if self.group:
                self.home += 1
            case _:
                pass

    def _searches(self, word: str) -> None:
        self.sees = word == "up-find-remote" or (self.sees and word == "up-remove-objects")
        self.out = word == "up-remove-objects"

    def turn(self, *, timer: bool = False, builds: bool = False) -> None:
        self.timer, self.builds = timer, builds
        self.group, self.picked = self.group or self.picked, 0
        for place, (facts, actions) in enumerate(self.rules):
            if place not in self.gone and all(self.holds(fact) for fact in facts):
                for action in actions:
                    if action == ["disable-self"]:
                        self.gone.add(place)
                    else:
                        self.do(action)


def _script_of(mission: str, number: int) -> str:
    return script_for(wanted(load(MISSIONS[mission]), mission, switched_on()), mission, number)


def _begun(mission: str, number: int) -> _Stand:
    """Run a script through its first passes, and then on to a time after every first wave."""
    stand = _Stand(_script_of(mission, number))
    for _ in range(3):
        stand.turn()
    stand.time = LATE
    return stand


def _picks(stand: _Stand, *, timer: bool = False) -> _Stand:
    for _ in range(4):
        stand.turn(timer=timer)
        if stand.picked:
            return stand
    raise AssertionError("No wave was picked.")


def _stays_out(stand: _Stand, *, timer: bool = False, builds: bool = False) -> None:
    for _ in range(3):
        stand.turn(timer=timer, builds=builds)
    assert stand.group
    assert not stand.home
    assert stand.goal("gl-next-wave") >= LATE + PAUSE_AT_LEAST  # The pause counts, so the next one is not at once.


@pytest.mark.parametrize(("mission", "number"), SENDERS)
def test_a_wave_stays_out_when_nothing_else_happens(mission: str, number: int) -> None:
    _stays_out(_picks(_begun(mission, number)))


@pytest.mark.parametrize(("mission", "number"), BUILDERS)
def test_a_wave_stays_out_when_a_builder_is_busy_in_the_next_pass(mission: str, number: int) -> None:
    """The one who puts a Storage Pit beside far gold used the goal by which a wave says that it has left."""
    _stays_out(_picks(_begun(mission, number)), builds=True)


@pytest.mark.parametrize(("mission", "number"), SENDERS)
def test_a_wave_stays_out_when_the_timer_of_the_orders_runs_out_as_it_leaves(mission: str, number: int) -> None:
    _stays_out(_picks(_begun(mission, number), timer=True))


def test_mounted_archers_are_counted_before_new_ones_join_them() -> None:
    """They may be joined while they are out. Picked again in every pass, they were never counted, and got no order."""
    _stays_out(_picks(_begun("reign-of-the-hittites-2", 4)))


def test_survivors_do_not_hold_up_the_next_wave_for_long() -> None:
    """One wave left 15 minutes after the last, because a few of that one stood in the town of the person."""
    stand = _picks(_begun("ascent-of-egypt-12", 2))
    _stays_out(stand)
    due = stand.goal("gl-next-wave")
    for stand.time in (due, due + 30):  # They may still be fighting, so the next one waits a little.
        stand.turn()
        stand.turn()
        assert not stand.picked, stand.time
    stand.time = due + 90
    _ = _picks(stand)
    assert not stand.home  # Nobody was called back from a fight.
    _stays_out(stand)


def test_on_hard_the_next_wave_hardly_waits_for_survivors() -> None:
    """A few who stay in the town of the person are the normal case, and the pause is two and a half minutes."""
    stand = _Stand(_script_of("ascent-of-egypt-12", 2))
    stand.level = HARD
    for _ in range(3):
        stand.turn()
    stand.time = LATE
    _stays_out(_picks(stand))
    due = stand.goal("gl-next-wave")
    stand.time = due
    _ = _picks(stand)
    assert not stand.home
