"""A landing of Vengeance goes to where the person is (4354).

The person, 2026-12-30: every voyage went to the wall of Babylon, and one who stayed in the west never met a soldier.
The rules that choose the shore are run here with what the script would see of him.
"""

import math
import re
from dataclasses import dataclass, field

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings

MISSION = ("voices-of-babylon-3", 4)
BABYLON, WEST = (22, 101), (12, 27)  # Where the landed march.
AT_BABYLON, IN_THE_WEST = (36, 93), (18, 41)  # The beaches.
pytestmark = pytest.mark.usefixtures("unapproved", "both_shores")


@pytest.fixture
def both_shores(monkeypatch: pytest.MonkeyPatch) -> None:
    """Turn the second shore on: the user has not yet said whether he wants it."""
    mission, number = MISSION
    monkeypatch.setitem(all_settings()[mission][str(number)].get("landing", {}), "both_shores", True)


def _script() -> list[str]:
    mission, number = MISSION
    return [r.partition("(defconst")[0] for r in rules(script_for(load(MISSIONS[mission]), mission, number))]


def _lines(part: str) -> list[list[str]]:
    """Give the words of every fact or action of a part of a rule."""
    return [found[1].split() for found in re.finditer(r"\((up-[^()]*|set-goal [^()]*|goal [^()]*|timer[^()]*)\)", part)]


@dataclass
class _Chooser:
    """The script of a landing, of which only the rules that look and name a beach are run."""

    seen: tuple[tuple[int, int], ...] = ()  # Things of the person that the script has seen.
    goals: dict[str, int] = field(default_factory=dict[str, int])
    around: tuple[int, int] = (0, 0)
    far: int = 0

    def voyage(self) -> tuple[int, int]:
        """Run one pass in which a voyage is due, let it sail, and give its beach."""
        mine = [
            r
            for r in _script()
            if "gl-sailed" in r
            or (
                "(goal gl-landing-step 0)" in r
                and re.search("gl-side|gl-seen-there|set-goal gl-inland|gl-round-until 0", r)
            )
        ]
        mine = [r for r in mine if "(true)" not in r.partition("=>")[0]]
        for step in (0, 4):
            self.goals["gl-landing-step"] = step
            for rule in mine:
                facts, _, actions = rule.partition("=>")
                if all(self._holds(words) for words in _lines(facts)):
                    for words in _lines(actions):
                        self._do(words)
        return self.goals["gl-beach-x"], self.goals["gl-beach-y"]

    def _holds(self, words: list[str]) -> bool:
        kind, name, *rest = words
        if kind == "timer-triggered" or name == "gl-time":  # A voyage is due.
            return True
        held = self.goals.get(name, 0)
        if rest[0] == "g:!=":
            return held != self.goals.get(rest[1], 0)
        against = int(rest[-1])
        if kind == "goal":
            return held == against
        assert kind == "up-compare-goal", words
        return held > against if rest[0] == ">" else held < against

    def _do(self, words: list[str]) -> None:
        match words:
            case ["set-goal", name, value]:
                self.goals[name] = int(value)
            case ["up-modify-goal", name, "g:=", other]:
                self.goals[name] = self.goals.get(other, 0)
            case ["up-modify-goal", name, "g:-", other]:
                self.goals[name] -= self.goals.get(other, 0)
            case ["up-set-target-point", name]:
                self.around = self.goals[name], self.goals[name.replace("-x", "-y")]
            case ["up-filter-distance", _, _, _, far]:
                self.far = int(far)
            case ["up-get-search-state", _]:
                there = [each for each in self.seen if math.dist(each, self.around) <= self.far]
                self.goals["gl-found-others"] = len(there)
            case _:
                pass


def test_a_player_in_the_west_is_met_there() -> None:
    chooser = _Chooser(seen=((8, 24),))
    assert [chooser.voyage() for _ in range(3)] == [IN_THE_WEST] * 3


def test_a_player_at_babylon_is_met_there() -> None:
    chooser = _Chooser(seen=((20, 105),))
    assert [chooser.voyage() for _ in range(3)] == [AT_BABYLON] * 3


def test_with_nobody_or_both_in_sight_the_voyages_take_turns() -> None:
    for seen in ((), ((8, 24), (20, 105))):
        chooser = _Chooser(seen=seen)
        assert [chooser.voyage() for _ in range(3)] == [IN_THE_WEST, AT_BABYLON, IN_THE_WEST], seen


def test_a_voyage_to_the_other_land_names_a_place_of_the_round_anew() -> None:
    """For up to a minute the idle ones on the new shore walked toward the place on the other one."""
    chooser = _Chooser(seen=((8, 24),))
    chooser.goals["gl-round-until"] = 999
    _ = chooser.voyage()  # From Babylon, where the script begins, to the west.
    assert chooser.goals["gl-round-until"] == 0
    chooser.goals["gl-round-until"] = 999
    _ = chooser.voyage()  # To the west again.
    assert chooser.goals["gl-round-until"] == 999


def test_the_landed_get_no_errand_on_the_other_land() -> None:
    mine = _script()
    (gathers,) = (r for r in mine if "(up-set-group 1 c: errand)" in r)
    assert "(up-set-target-point gl-inland-x)" in gathers
    circles = [r for r in mine if "gl-errand-off" in r]
    assert circles
    assert all("(goal gl-side " in r for r in circles)
    assert math.dist(BABYLON, WEST) > 45  # Farther apart than the errand reaches.
