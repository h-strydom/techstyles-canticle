"""A town may not stand still: it hunts what is near, it has a soldier for its age, and no wave waits for nobody.

In the game on Hard the Akkadians stood at 230 food for ten minutes beside live gazelles, with no soldier, and the
Sumerians' first wave left four minutes late for want of one who shoots, whom no Stone Age town can train (#4310).
"""

import math
import re
from typing import cast

import pytest
from script_model.model import Model
from script_model.opponents import LEVELS, opponent
from script_model.state import Assumptions

from ror_missions.army_defaults import with_army
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings, rome_id

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
MISSION = "voices-of-babylon-1"


def _stone_age_senders() -> list[tuple[str, int]]:
    return [
        (mission, int(number))
        for mission, players in all_settings().items()
        for number, his in players.items()
        if load(MISSIONS[mission]).players[int(number) - 1].age == "Stone Age"
        and ("attack" in his or "landing" in his)
        and his.get("trains")
    ]


@pytest.mark.parametrize(("mission", "number"), _stone_age_senders())
def test_who_begins_in_the_stone_age_has_a_soldier_of_it(mission: str, number: int) -> None:
    player = load(MISSIONS[mission]).players[number - 1]
    assert "Clubman" in with_army(all_settings()[mission][str(number)], player).get("trains", {})


def test_the_akkadians_hunt_the_gazelles_beside_their_town() -> None:
    original = load(MISSIONS[MISSION])
    (town,) = [each for each in original.players[2].objects if object_name(each.kind) == "Town Center"]
    herd = sorted(
        math.dist((each.x, each.y), (town.x, town.y))
        for each in original.neutral
        if object_name(each.kind) == "Gazelle"
    )
    script = script_for(original, MISSION, 3)
    reaches = [int(each) for each in cast("list[str]", re.findall(r"sn-maximum-hunt-drop-distance (\d+)", script))]
    assert reaches
    assert min(reaches) >= herd[4]


def test_the_waves_keep_their_minutes_while_nobody_who_shoots_is_on_the_way() -> None:
    model = Model(opponent(f"{MISSION}.2"), LEVELS["hard"], Assumptions())
    model.state.trains_at[rome_id("Chariot Archer")] = 10**9  # It is of the Bronze Age.
    his = opponent(f"{MISSION}.2").numbers("hard")
    model.run(his["gl-first"] + his["gl-pause"] + 30)
    waves = [second for second, group, men in model.state.log if group == model.state.names["wave"] and men]
    assert waves[0] <= his["gl-first"] + 10
    assert waves[1] <= his["gl-first"] + his["gl-pause"] + 10
