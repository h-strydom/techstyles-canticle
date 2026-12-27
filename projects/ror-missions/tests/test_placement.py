"""Every script that orders a building also clears a placement that hangs (F-0049).

The game keeps such an order without a place for ever, and `can-build` of that kind is false for as long. The little
interpreter runs the rules that clear it, second by second.
"""

import re

import pytest
from mission_reading import rules

from ror_missions import opponents
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
OPPONENTS = [(mission, int(number)) for mission, players in all_settings().items() for number in players]
HOUSE = 70


def _script(mission: str, number: int) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


def _ordered(text: str) -> set[int]:
    """Give the id of every kind of building that the script orders."""
    names = {str(found[1]): str(found[2]) for found in re.finditer(r"\(defconst (\S+) (\d+)\)", text)}
    orders = (str(found[1]) for found in re.finditer(r"\((?:build|up-build [^()]*? c:) ([\w-]+)\)", text))
    return {int(names.get(kind, kind)) for kind in orders}


@pytest.mark.parametrize(("mission", "number"), OPPONENTS)
def test_every_kind_that_is_ordered_is_cleared_when_it_hangs(mission: str, number: int) -> None:
    text = _script(mission, number)
    cleared = {int(str(found[1])) for found in re.finditer(r"\(up-reset-placement c: (\d+)\)", text)}
    assert cleared == _ordered(text)


def _resets(pending: list[tuple[int, int]], seconds: int) -> list[int]:
    """Run the rules of the House while its placement waits in these spans, and give the seconds of the resets."""
    mine = [rule for rule in rules(_script("ascent-of-egypt-10", 2)) if "gl-placing-70" in rule or "gl-hung" in rule]
    mine = [rule for rule in mine if "(defconst" not in rule.partition("=>")[0]]
    goals: dict[str, int] = {}
    found = list[int]()
    waits = False
    for second in range(seconds):
        goals["gl-time"] = second
        waits = any(start <= second < end for start, end in pending) and not (found and found[-1] == second - 1)
        for rule in mine:
            facts, _, actions = rule.partition("=>")
            holds = True
            if "(up-pending-placement" in facts:
                holds = waits != ("(not " in facts)
            if match := re.search(r"up-compare-goal gl-hung c:>= (\d+)", facts):
                holds = holds and goals.get("gl-hung", 0) >= int(str(match[1]))
            if not holds:
                continue
            for change in re.finditer(r"up-modify-goal (\S+) g:(=|-) ([\w-]+)", actions):
                name, how, other = str(change[1]), str(change[2]), str(change[3])
                value = goals.get(other, 0)
                goals[name] = value if how == "=" else goals.get(name, 0) - value
            if f"(up-reset-placement c: {HOUSE})" in actions:
                found.append(second)
    return found


def test_an_order_is_left_alone_while_it_has_not_waited_long() -> None:
    assert _resets([(100, 125), (200, 228)], 300) == []


def test_an_order_that_hangs_is_cleared_after_30_seconds() -> None:
    assert _resets([(100, 140)], 300) == [129]


def test_it_is_cleared_again_when_it_hangs_again() -> None:
    first, second = _resets([(100, 1000)], 180)[:2]
    assert second - first >= 30


def test_the_town_size_is_one_setting_and_is_left_to_the_game(monkeypatch: pytest.MonkeyPatch) -> None:
    assert "sn-maximum-town-size" not in _script("ascent-of-egypt-10", 2)
    monkeypatch.setattr(opponents, "TOWN_SIZE", 30)
    assert "(set-strategic-number sn-maximum-town-size 30)" in _script("ascent-of-egypt-10", 2)
