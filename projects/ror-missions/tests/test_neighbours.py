"""The posts of an opponent call each other. Seen in the Canyon of Death on Hard: nobody came.

A small stand-in plays the rules of the calls, one pass in a second, with his soldiers where the map has them. They walk
a tile in a second. As in the game, a group is counted one pass after it is made.
"""

import math
import re
from collections.abc import Callable
from dataclasses import dataclass, field

import pytest
from stand_in import COMPARE

from ror_missions.guards_home import NO_SOLDIER, home_posts
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.opponents import script_for

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
IDLE, FIGHTS, UNMARKED = -1, 600, -2
SIGHT = 6
NEIGHBOUR, FAR, RELIC = (71, 34), (79, 3), (44, 16)  # Posts of the Mononobe.
CLEARED, SOUTH = (84, 35), (28, 87)
VISITS = ((71, 34), (41, 70), (60, 60), (43, 42))
OURS = ("gl-alarm", "gl-over", "gl-step", "gl-due", "gl-next", "gl-call", "gl-post")

type Place = tuple[float, float]


@dataclass(eq=False)
class _Man:
    at: Place
    home: Place
    does: int = IDLE
    goes: Place | None = None  # Where an order sent him.
    mark: int = UNMARKED
    ordered: int = 0


@dataclass
class _Canyon:
    men: list[_Man]
    text: str
    hard: bool
    foes: list[Place] = field(default_factory=list)
    goals: dict[int, float] = field(default_factory=dict)
    local: list[_Man] = field(default_factory=list)
    remote: list[Place] = field(default_factory=list)
    here: Place = (0, 0)
    reach: float = 999
    time: int = 0
    groups: dict[int, list[_Man]] = field(default_factory=dict)
    made: dict[int, list[_Man]] = field(default_factory=dict)  # Counted in the next pass.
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

    def value(self, word: str) -> float:
        return self.goals.get(self.names[word], -1) if word in self.names else float(word)

    def point(self, name: str) -> Place:
        first = self.names[name]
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
                return COMPARE[how.rpartition(":")[2]](self.value(name), self.value(value))
            case ["up-set-target-object", _, _, _]:
                return bool(self.remote)
            case _:
                raise AssertionError(words)

    def does(self, words: list[str]) -> None:
        if words[0] in {"set-goal", "up-modify-goal", "up-get-search-state", "up-get-point"}:
            self._note(words)
        elif words[0] in {"up-create-group", "up-modify-group-flag"}:
            self._group(words)
        elif words[0] != "disable-self":
            self._search(words)

    def _group(self, words: list[str]) -> None:
        match words:
            case ["up-create-group", _, _, _, number]:
                self.made[int(number)] = list(self.local)
            case ["up-modify-group-flag", "1", _, number]:
                for man in self.groups[int(number)]:
                    man.mark = int(number)
            case _:
                raise AssertionError(words)

    def _note(self, words: list[str]) -> None:
        """Keep a number in mind."""
        match words:
            case ["set-goal", name, value]:
                self.goals[self.names[name]] = float(value)
            case ["up-modify-goal", name, how, value]:
                was, by = self.goals.get(self.names[name], -1), self.value(value)
                self.goals[self.names[name]] = {"=": by, "-": was - by, "+": was + by, "max": max(was, by)}[
                    how.partition(":")[2]
                ]
            case ["up-get-search-state", name]:
                first = self.names[name]
                self.goals[first], self.goals[first + 2] = len(self.local), len(self.remote)
            case ["up-get-point", _, name]:
                first = self.names[name]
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
                    man.goes, man.ordered = self.point(name), man.ordered + 1
            case _:
                raise AssertionError(words)

    def _find(self, side: str) -> None:
        if side == "up-find-local":
            self.local += [man for man in self.men if math.dist(man.at, self.here) <= self.reach]
        else:
            self.remote += [foe for foe in self.foes if math.dist(foe, self.here) <= self.reach]

    def _leave_out(self, data: str, how: str, value: str) -> None:
        compare, asked = COMPARE[how.rpartition(":")[2]], self.value(value)
        of: dict[str, Callable[[_Man], float]] = {
            "5": lambda man: man.does,
            "73": lambda man: man.mark,
            "44": lambda man: int(math.dist(man.at, self.here)),
        }
        self.local = [man for man in self.local if not compare(of[data](man), asked)]

    def _walk(self) -> None:
        for man in self.men:
            if any(math.dist(man.at, foe) <= SIGHT for foe in self.foes):
                man.does, man.goes = FIGHTS, None
            elif man.goes is None:
                man.does = IDLE
            elif (far := math.dist(man.at, man.goes)) <= 1:
                man.goes, man.does = None, IDLE
            else:
                x, y = man.at
                man.at, man.does = (x + (man.goes[0] - x) / far, y + (man.goes[1] - y) / far), FIGHTS

    def play(self, seconds: int, foes: list[Place]) -> None:
        for _ in range(seconds):
            self.time += 1
            self.foes = foes
            self._walk()
            self.goals[self.names["gl-time"]] = self.time
            self.groups |= self.made
            self.made = {}
            for place, (facts, actions) in enumerate(self.rules):
                if place not in self.spent and all(self.holds(words) for words in facts):
                    for words in actions:
                        self.does(words)
                    if ["disable-self"] in actions:
                        self.spent.add(place)

    def strayed(self) -> list[tuple[Place, Place]]:
        """Give the home and the place of each man who is not at his post."""
        return [(man.home, man.at) for man in self.men if math.dist(man.at, man.home) > 10]


def _canyon(*, hard: bool = True) -> _Canyon:
    mononobe = load(MISSIONS["yamato-5"]).players[1]
    posts = home_posts(mononobe)
    places = [(thing.x, thing.y) for thing in mononobe.objects if object_name(thing.kind) not in NO_SOLDIER]
    men = [_Man(at, min(posts, key=lambda post: math.dist(at, post))) for at in places]
    canyon = _Canyon(men, script_for(load(MISSIONS["yamato-5"]), "yamato-5", 2), hard)
    canyon.play(20, [])
    return canyon


def _from(canyon: _Canyon, post: Place) -> list[_Man]:
    return [man for man in canyon.men if man.home == post]


def test_who_may_be_called_gets_a_number_of_his_post_at_the_start() -> None:
    canyon = _canyon()
    marked = [man for man in canyon.men if man.mark != UNMARKED]
    assert all(7 <= man.mark <= 19 for man in marked)
    assert all(man.mark == UNMARKED for man in _from(canyon, RELIC))
    assert len({(man.mark, man.home) for man in marked}) == len({man.mark for man in marked})  # One post, one number.
    for home in {man.home for man in marked}:
        assert len({man.mark for man in _from(canyon, home)}) == 1, home
    assert not [man for man in canyon.men if man.ordered]


def test_an_attack_on_a_post_calls_its_neighbours_once_on_hard() -> None:
    canyon = _canyon()
    canyon.play(1, [(86, 34)])
    called = [man for man in canyon.men if man.goes]
    assert 0 < len(called) <= 20  # Of 75: you still pick your fights.
    assert all(man.goes == (86, 34) for man in called)
    assert set(_from(canyon, NEIGHBOUR)) <= set(called)
    assert not set(_from(canyon, FAR)) & set(called)
    canyon.play(40, [(86, 34)])
    assert max(man.ordered for man in canyon.men) == 1  # Once for each alarm.


def test_nobody_is_called_below_hard() -> None:
    canyon = _canyon(hard=False)
    canyon.play(5, [(86, 34)])
    assert not [man for man in canyon.men if man.ordered or man.mark != UNMARKED]


def test_after_visits_without_a_kill_every_man_is_at_his_post_again() -> None:
    canyon = _canyon()
    for x, y in VISITS:
        canyon.play(45, [(x + 2, y)])
        canyon.play(130, [])
    assert not canyon.strayed()


@pytest.mark.parametrize("dead", [5, 12, 30])
def test_losses_never_lead_to_an_order_that_repeats(dead: int) -> None:
    canyon = _canyon()
    canyon.play(48, [(62, 60)])
    canyon.men.sort(key=lambda man: math.dist(man.at, (60, 60)))
    del canyon.men[:dead]
    canyon.play(350, [])
    assert not canyon.strayed()
    given = [man.ordered for man in canyon.men]
    canyon.play(100, [])
    assert [man.ordered for man in canyon.men] == given


def test_an_enemy_who_stays_at_one_post_does_not_hold_the_others_away() -> None:
    canyon = _canyon()
    canyon.men = [man for man in canyon.men if man.home != CLEARED]
    stays = (86, 35)
    canyon.play(45, [(43, 70), stays])
    canyon.play(200, [stays])
    # Only who may be at the cleared post is still there.
    assert {home for home, _ in canyon.strayed()} <= {NEIGHBOUR}
    assert all(man.ordered == 1 for man in _from(canyon, NEIGHBOUR))  # Not sent home from an enemy.


def test_the_two_men_in_the_south_are_never_called() -> None:
    canyon = _canyon()
    canyon.play(5, [(31, 76)])
    assert all(man.mark == UNMARKED and not man.ordered for man in _from(canyon, SOUTH))


def test_the_relic_draws_nobody_from_other_land() -> None:
    canyon = _canyon()
    canyon.play(45, [(46, 16)])
    assert not [man for man in canyon.men if man.ordered]


def test_the_canyon_stays_well_below_the_most_rules() -> None:
    assert _canyon().text.count("(defrule") < 850
