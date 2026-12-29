"""Babylon of the Raid on Babylon gets a small income, trains, and raids late (#4308).

The player: "Red should get a small trickle to train army with, they shouldn't be a threat until later in the mission."
"""

import math
import re

from mission_reading import MISSIONS, ended, rules

from ror_missions.comfort import Comfort
from ror_missions.kept import load
from ror_missions.layout import wanted
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.rally import places
from ror_missions.settings import all_settings, rome_id
from ror_missions.shores import MAKERS
from ror_missions.trickle import gift

MISSION, BABYLON = "reign-of-the-hittites-2", 2
HIS = all_settings()[MISSION][str(BABYLON)]


def _script() -> str:
    return script_for(load(MISSIONS[MISSION]), MISSION, BABYLON)


def test_his_buildings_bring_resources_and_he_trains() -> None:
    original = load(MISSIONS[MISSION])
    given = gift(wanted(original, MISSION, Comfort()).players[BABYLON - 1], MISSION)
    assert given
    assert 0 < given.a_minute("moderate")[0] <= 60  # A small one.
    scenario, _ = ended(MISSION, original)
    assert any("Babylon" in t.name and "brings on moderate" in t.name for t in scenario.trigger_manager.triggers)
    text = _script()
    for name in HIS.get("trains", {}):
        assert f"(train {rome_id(name)})" in text


def test_the_first_raid_comes_late_by_the_level() -> None:
    mine = rules(_script())
    for fact, minute in (("difficulty >= 3", 35), ("difficulty == 2", 30), ("difficulty <= 1", 25)):
        (rule,) = (r for r in mine if "set-goal gl-raid-at" in r and f"({fact})" in r)
        assert f"(set-goal gl-raid-at {minute * 60})" in rule


def test_enough_stay_with_the_thing_and_a_raid_is_small() -> None:
    mine = rules(_script())
    assert any("(set-goal gl-watch-lack 8)" in rule for rule in mine)
    assert any("(up-modify-goal gl-raid-now g:- gl-watch-lack)" in rule for rule in mine)
    assert "(up-modify-goal gl-raid-size g:min gl-raid-most)" in _script()


def test_the_trained_ones_wait_inside_the_walls() -> None:
    original = load(MISSIONS[MISSION])
    found = places(original, original.players[BABYLON - 1], HIS)
    assert found
    assert "raids" in HIS
    x, y, wide = HIS["raids"]["home"]
    makers = [(t.x, t.y) for t in original.players[BABYLON - 1].objects if object_name(t.kind) in MAKERS]
    for place in found:
        assert math.dist(place, (x, y)) <= wide, place
        assert all(math.dist(place, maker) >= 5 for maker in makers), place
    assert re.search(r"up-target-point gl-door-x", _script())


def test_whoever_is_out_goes_with_the_others_once_the_thing_is_taken() -> None:
    taken = [r for r in rules(_script()) if "(goal gl-called 1)" in r and "up-reset-group c: raid" in r]
    assert len(taken) == 2
    assert all("(up-modify-group-flag 0 c: raid" in rule for rule in taken)
    assert any(
        "(goal gl-called 1)" in r and "(up-modify-goal gl-wave-size g:= gl-ready)" in r for r in rules(_script())
    )
