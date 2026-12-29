"""Waves and landings mark their soldiers, and neither takes, re-marks or frees those of the other.

Babylon 4 has both. The little interpreter runs the actions of its script that find, group and mark, through one
round. It takes everybody for found where the script searches, apart from whom it leaves out by his mark.
"""

import re
from typing import final

from mission_reading import campaign_missions, rules

from ror_missions.opponents import script_for
from ror_missions.our_scripts import NUMBERS

FREE = -2  # What the reference gives for a soldier without a mark.
MARKS = {"wave": 1, "landing": 2, "guard": 3, "landed": 4, "errand": 5}
FLAG = NUMBERS["object-data-group-flag"]


def _script() -> str:
    return script_for(campaign_missions("voices-of-babylon")["4"], "voices-of-babylon-4", 2)


@final
class World:
    def __init__(self) -> None:
        self.mark = dict.fromkeys("abcd", FREE)
        self.groups: dict[str, list[str]] = {"wave": [], "landing": [], "errand": []}
        self.search: list[str] = []

    def run(self, parts: list[str], found: str = "abcd") -> None:
        for rule in parts:
            for action in re.finditer(r"\(((?:up-)[^()]*)\)", rule.partition("=>")[2]):
                self._do(str(action[1]).split(), found)

    def _do(self, words: list[str], found: str) -> None:
        match words:
            case ["up-full-reset-search"]:
                self.search = []
            case ["up-find-local", "c:", kind, *_] if kind != "920":  # 920 are the transports.
                self.search += [each for each in found if each not in self.search]
            case ["up-set-group", _, "c:", group] if group in self.groups:
                self.search = list(self.groups[group])
            case ["up-remove-objects", _, data, how, value] if data == str(FLAG):
                wanted = MARKS.get(value, FREE)
                self.search = [each for each in self.search if (self.mark[each] == wanted) != (how == "==")]
            case ["up-create-group", _, _, "c:", group]:
                self.groups[group] = list(self.search)
            case ["up-reset-group", "c:", group]:
                self.groups[group] = []
            case ["up-modify-group-flag", on, "c:", group]:
                for each in self.groups[group]:
                    self.mark[each] = MARKS[group] if on == "1" else FREE
            case _:
                pass


def _with(text: str) -> list[str]:
    return [rule for rule in rules(_script()) if text in rule]


def test_a_round_of_waves_and_landings_keeps_each_mark_to_its_own() -> None:
    (look,) = _with("(set-goal gl-landing-step 1)")
    (pick,) = _with("(up-create-group 0 0 c: landing)")
    (board,) = _with("(up-modify-group-flag 1 c: landing)")
    (sail_back,) = (rule for rule in _with("(up-modify-group-flag 0 c: landing)") if "up-target-point" in rule)
    parts = rules(_script())
    first = next(place for place, rule in enumerate(parts) if "g:>= gl-next-wave)" in rule.partition("=>")[0])
    last = next(place for place, rule in enumerate(parts) if "(up-create-group 0 0 c: wave)" in rule)
    leave = parts[first : last + 1]
    (counted,) = (rule for rule in _with("(up-modify-group-flag 1 c: wave)") if "joined" not in rule)
    home = next(rule for rule in _with("(up-modify-group-flag 0 c: wave)") if "up-target-point" in rule)
    assert "(up-target-point gl-home-x" in home
    world = World()

    world.run([look, pick], found="ab")  # Two stand at the harbour and go aboard.
    world.run([board])
    assert world.mark == {"a": 2, "b": 2, "c": FREE, "d": FREE}
    world.run(leave)
    world.run([counted])
    assert world.mark == {"a": 2, "b": 2, "c": 1, "d": 1}  # The wave leaves those who board.
    world.run([sail_back])
    assert world.mark == {"a": FREE, "b": FREE, "c": 1, "d": 1}  # Ashore, left behind or sunk: free again.

    world.run([look, pick], found="ac")  # The next voyage. One who is out with the wave stands near the harbour.
    assert world.groups["landing"] == ["a"]
    world.run([board])
    assert world.mark == {"a": 2, "b": FREE, "c": 1, "d": 1}
    world.run([sail_back])
    world.run([home])
    assert set(world.mark.values()) == {FREE}  # Whose wave ended can be called home.

    world.run(leave)  # Who was aboard before leaves with a wave now.
    world.run([counted])
    world.run([look])  # The next voyage begins. Its old group must not take the mark of the wave away.
    assert set(world.mark.values()) == {1}


def test_a_landing_does_not_pick_before_a_new_wave_is_marked() -> None:
    """The game counts a new group a pass later, and the landing stands in front of the waves."""
    (pick,) = _with("(set-goal gl-picking 1)")
    assert "(or (goal gl-left 0) (up-group-size c: wave < 1))" in pick.partition("=>")[0]
