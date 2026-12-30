"""A town may not stand still: it hunts what is near, it has a soldier for its age, and no wave waits for nobody.

In the game on Hard the Akkadians stood at their food for ten minutes, with no soldier, and the
Sumerians' first wave left four minutes late for want of one who shoots, whom no Stone Age town can train (#4310).
"""

import json
from importlib.resources import files

import pytest
from script_model.model import Model
from script_model.opponents import LEVELS, opponent
from script_model.state import Assumptions

from ror_missions.army_defaults import with_army
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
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


def test_the_waves_keep_their_minutes_while_nobody_who_shoots_is_on_the_way() -> None:
    model = Model(opponent(f"{MISSION}.2"), LEVELS["hard"], Assumptions())
    model.state.trains_at[rome_id("Chariot Archer")] = 10**9  # It is of the Bronze Age.
    his = opponent(f"{MISSION}.2").numbers("hard")
    model.run(his["gl-first"] + his["gl-pause"] + 30)
    waves = [second for second, group, men in model.state.log if group == model.state.names["wave"] and men]
    assert waves[0] <= his["gl-first"] + 10
    assert waves[1] <= his["gl-first"] + his["gl-pause"] + 10


def _waves(model: Model, until: int) -> list[int]:
    model.run(until)
    return [second for second, group, men in model.state.log if group == model.state.names["wave"] and men]


@pytest.mark.parametrize("level", ["hard", "moderate"])
def test_the_akkadians_attack_with_their_clubmen_alone(level: str) -> None:
    """Four Clubmen stood at their Barracks for eight minutes: two were guards, and a wave wants three."""
    him = opponent(f"{MISSION}.3")
    model = Model(him, LEVELS[level], Assumptions())
    model.state.trains_at[rome_id("Bowman")] = 10**9  # They are of the Tool Age.
    due = him.numbers(level)["gl-first"]
    assert _waves(model, due + 10)


def test_the_sumerians_send_their_second_wave_while_the_first_still_lives() -> None:
    """A single Axeman who stood at your Priest held the next twelve back past their minute."""
    him = opponent(f"{MISSION}.2")
    model = Model(him, LEVELS["hard"], Assumptions())
    model.dies = False
    numbers = him.numbers("hard")
    second = numbers["gl-first"] + numbers["gl-pause"]
    assert max(_waves(model, second + 10)) >= second


def test_the_akkadians_begin_with_the_food_for_their_soldiers_villagers_and_tool_age() -> None:
    """They cannot farm before the Tool Age, and they did not hunt in the game (#4310)."""
    start = json.loads(files("ror_missions").joinpath("start_differences.json").read_text(encoding="utf-8"))
    four_clubmen, eight_villagers, tool_age = 200, 400, 500
    assert start["missions"][MISSION]["3"]["food"] >= four_clubmen + eight_villagers + tool_age
