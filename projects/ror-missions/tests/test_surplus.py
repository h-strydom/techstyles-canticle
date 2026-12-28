"""On Hard, from minute 15, a wave takes some of the soldiers who would only stand at home.

In Siege in Canaan the waves stopped growing at 16 while 55 to 77 soldiers stood at home. The owner, 2026-12-28:
only on Hard, and late in a mission. The same day, on what that gave: "Still too easy". So from minute 15, and faster.
"""

import math
import re

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings

CANAAN = "ascent-of-egypt-12"
HARD = "(difficulty <= 1)"
PICK = "(up-create-group 0 0 c: wave)"
LAST: dict[int, int] = {}  # By second: the size of the wave before. Without one it was large.


def _script(mission: str = CANAAN, number: int = 2) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


def _wave(second: int, size: int, ready: int, largest: int = 16, *, town: str = "hard") -> tuple[int, int]:
    """Run one pass. Give the size that the picking rules see, and the size that stays for the next pass."""
    goals = {
        "gl-time": second,
        "gl-wave-size": size,
        "gl-ready": ready,
        "gl-largest": largest,
        "gl-last": LAST.get(second, 40),
    }
    seen = size
    for rule in rules(_script()):
        facts, _, actions = rule.partition("=>")
        actions = actions.partition("(defconst")[0]  # What stands before the next rule is none of this one.
        if PICK in actions:
            seen = goals["gl-wave-size"]
        if (
            not re.search(r"gl-(extra|fifths)", actions)
            or (HARD in facts and town == "easier")
            or ("food-amount" in facts and town != "rich")
        ):
            continue
        due = re.search(r"up-compare-goal gl-time c:>= (\d+)", facts)
        if due and second < int(str(due[1])):
            continue
        for action in re.finditer(r"\(up-modify-goal (\S+) ([gc]):(\S+) ([\w-]+)\)", actions):
            name, kind, how, other = (str(action[place]) for place in range(1, 5))
            value = goals.get(other, 0) if kind == "g" else int(other)
            old = goals.get(name, 0)
            goals[name] = {
                "=": value,
                "+": old + value,
                "-": old - value,
                "*": old * value,
                "/": math.floor(old / max(value, 1) + 0.5),  # The game rounds to the nearest.
                "min": min(old, value),
                "max": max(old, value),
            }[how]
        for action in re.finditer(r"\(set-goal (\S+) (\d+)\)", actions):
            goals[str(action[1])] = int(str(action[2]))
    return seen, goals["gl-wave-size"]


@pytest.mark.parametrize(
    ("second", "size", "ready", "sent"),
    # In Siege in Canaan on Hard, where 52 to 59 stood at home.
    [
        (899, 14, 55, 14),
        (960, 14, 55, 15),  # From minute 15, one more soldier for every minute,
        (1500, 16, 55, 26),
        (1800, 16, 55, 31),
        (2400, 16, 55, 32),  # up to twice the largest wave,
        (2400, 16, 40, 24),  # and three in five of those who may leave at most. The others stay.
        (2400, 16, 20, 16),
        (2400, 30, 100, 40),  # A group of the game holds 40.
    ],
)
def test_a_wave_takes_more_of_those_who_would_stand_at_home_as_time_goes_by(
    second: int, size: int, ready: int, sent: int
) -> None:
    assert _wave(second, size, ready, largest=16 if size <= 16 else 30) == (sent, size)


def test_nobody_is_added_where_nobody_is_spare() -> None:
    assert _wave(2000, 16, 9) == (16, 16)


def test_the_easier_levels_are_as_they_were() -> None:
    assert _wave(2000, 16, 60, town="easier") == (16, 16)
    added = [rule for rule in rules(_script()) if "gl-extra" in rule.partition("=>")[2].partition("(defconst")[0]]
    assert added
    assert all(HARD in rule.partition("=>")[0] for rule in added)


# Whoever is weak or never attacks, whose soldiers go to sea or follow a thing, and who has no town.
LEFT_ALONE = [
    ("imperium-romanum-4", 4),
    ("voices-of-babylon-1", 3),
    ("ascent-of-egypt-7", 2),
    ("yamato-2", 2),
    ("reign-of-the-hittites-2", 4),
    ("voices-of-babylon-2", 2),
]


@pytest.mark.parametrize(("mission", "number"), LEFT_ALONE)
def test_whose_waves_are_not_made_larger(mission: str, number: int) -> None:
    assert str(number) in all_settings()[mission]
    assert "gl-extra" not in _script(mission, number)


@pytest.mark.parametrize(("mission", "number"), [("yamato-6", 2), ("ascent-of-egypt-7", 3)])
def test_who_does_not_press_is_helped_as_before(mission: str, number: int) -> None:
    """The Coup and the Trade: from minute 20, a quarter of the spare."""
    text = _script(mission, number)
    assert "(up-compare-goal gl-time c:>= 1200)" in text
    assert "(up-modify-goal gl-extra c:/ 4)" in text
    assert "gl-extra c:min 40" not in text


@pytest.mark.parametrize(("second", "ready", "sent"), [(899, 60, 16), (960, 30, 24), (960, 60, 32)])
def test_a_rich_town_sends_larger_waves_at_once(second: int, ready: int, sent: int) -> None:
    """Seen in Siege in Canaan on Hard: 2438 wood and 1592 food lay unused at minute 30."""
    assert _wave(second, 16, ready, town="rich") == (sent, 16)


def test_a_rich_town_researches_what_would_come_later_and_keeps_more_at_home() -> None:
    mine = rules(_script())
    rich = [rule for rule in mine if "(food-amount >= 800)" in rule.partition("=>")[0]]
    assert any("(research " in rule for rule in rich)
    assert any("(up-modify-goal gl-over c:+ 2)" in rule for rule in rich)
    assert all(HARD in rule.partition("=>")[0] for rule in rich)


@pytest.mark.parametrize(("last", "sent"), [(12, 18), (16, 24), (24, 32)])
def test_the_riches_grow_a_wave_by_half_at_most(last: int, sent: int, monkeypatch: pytest.MonkeyPatch) -> None:
    """From 15 to 32 at once is a wall out of nowhere."""
    monkeypatch.setitem(LAST, 970, last)
    assert _wave(970, 16, 60, town="rich") == (sent, 16)
