"""A guard goes back to his post when no enemy is near it any more. In Greece 2 they stood where the fight was."""

import math
import re

from mission_reading import rules

from ror_missions.guards_home import home_posts
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.our_scripts import NUMBERS

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
ACROPOLIS = "glory-of-greece-2"
BACK = "up-target-point gl-back-x"


def _script() -> str:
    return script_for(load(MISSIONS[ACROPOLIS]), ACROPOLIS, 2)


def test_his_barracks_is_a_post() -> None:
    player = load(MISSIONS[ACROPOLIS]).players[1]
    (barracks,) = (thing for thing in player.objects if object_name(thing.kind) == "Barracks")
    assert any(math.dist(post, (barracks.x, barracks.y)) <= 7 for post in home_posts(player))


def _orders(enemy_until: int, seconds: int) -> list[int]:
    """Run the timing rules of one post, with an enemy near it up to a second. Give the seconds of the orders."""
    mine = rules(_script().split("(defconst gl-back-0 ")[1].split("(defconst gl-back-1 ")[0])
    goals: dict[str, int] = {}
    given = list[int]()
    for second in range(seconds):
        goals["gl-time"] = second
        for rule in mine:
            facts, _, actions = rule.partition("=>")
            if "gl-found-others > 0" in facts and second >= enemy_until:
                continue
            if (due := re.search(r"gl-quiet c:>= (\d+)", facts)) and goals.get("gl-quiet", 0) < int(str(due[1])):
                continue
            for change in re.finditer(r"up-modify-goal (\S+) g:(=|-) ([\w-]+)", actions):
                name, how, other = str(change[1]), str(change[2]), str(change[3])
                value = goals.get(other, 0)
                goals[name] = value if how == "=" else goals.get(name, 0) - value
            if BACK in actions:
                given.append(second)
    return given


def test_he_goes_back_20_to_30_seconds_after_the_last_enemy_is_gone() -> None:
    given = _orders(enemy_until=100, seconds=160)
    assert given
    assert 20 <= given[0] - 99 <= 30


def test_nobody_is_called_back_while_an_enemy_is_near() -> None:
    assert _orders(enemy_until=300, seconds=300) == []


def test_waves_and_whoever_still_fights_are_left_alone() -> None:
    text = _script()
    assert "(up-modify-group-flag 1 c: wave)" in text
    action, flag = NUMBERS["object-data-action"], NUMBERS["object-data-group-flag"]
    assert f"(up-remove-objects 1 {action} != -1)" in text
    assert f"(up-remove-objects 1 {flag} != -2)" in text
