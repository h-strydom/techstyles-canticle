"""Naval Warfare: the Libyans did nothing until the owner ran into them (2026-12-27).

So whoever comes over the sea sees a small spot of your water from the first seconds, and one of his ships looks there
before his first wave.
"""

import math

import pytest
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import ended, rules

from ror_missions.comfort import switched_on
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
REVEALER, SIGHT = 837, 4  # The Map Revealer of Return of Rome sees so many tiles.
BY_SEA = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if (his.get("attack", {}).get("how") == "ships" or "fleet" in his) and his.get("foe", 1) == 1
]


def _given(mission: str, number: int) -> list[tuple[int, int]]:
    """Give where a trigger places a revealer for a player."""
    scenario, _ = ended(mission, MISSIONS[mission])
    return [
        (effect.location_x, effect.location_y)
        for trigger in scenario.trigger_manager.triggers
        for effect in trigger.effects
        if effect.effect_type == EffectId.CREATE_OBJECT
        and effect.object_list_unit_id == REVEALER
        and effect.source_player == number
    ]


@pytest.mark.parametrize(("mission", "number"), BY_SEA)
def test_whoever_comes_over_the_sea_sees_a_spot_of_your_water(mission: str, number: int) -> None:
    ((x, y),) = _given(mission, number)
    docks = [thing for thing in MISSIONS[mission].players[0].objects if object_name(thing.kind) == "Dock"]
    if docks:
        assert any(math.dist((x, y), (each.x, each.y)) <= SIGHT + 1 for each in docks)


def test_the_libyans_see_your_dock_and_your_beach() -> None:
    ((x, y),) = _given("ascent-of-egypt-10", 2)
    assert math.dist((x, y), (22, 41)) <= SIGHT
    assert math.dist((x, y), (22, 44)) <= SIGHT


@pytest.mark.parametrize(("mission", "number"), BY_SEA)
def test_the_spot_goes_when_he_has_nobody_left(mission: str, number: int) -> None:
    """So it never keeps him from being defeated."""
    scenario, _ = ended(mission, MISSIONS[mission])
    (gone,) = (
        trigger
        for trigger in scenario.trigger_manager.triggers
        if any(e.effect_type == EffectId.REMOVE_OBJECT and e.object_list_unit_id == REVEALER for e in trigger.effects)
        and all(e.source_player == number for e in trigger.effects)
    )
    assert [(each.quantity, each.source_player) for each in gone.conditions] == [(0, number), (0, number)]


def test_nobody_by_land_sees_anything() -> None:
    assert not _given("reign-of-the-hittites-1", 2)


@pytest.mark.parametrize(("mission", "number"), [(m, n) for m, n in BY_SEA if "attack" in all_settings()[m][str(n)]])
def test_one_ship_looks_there_before_the_first_wave(mission: str, number: int) -> None:
    his = all_settings()[mission][str(number)]
    text = script_for(wanted(MISSIONS[mission], mission, switched_on()), mission, number)
    looks = [rule for rule in rules(text) if "gl-peek" in rule and "up-target-point gl-camp-x" in rule]
    assert len(looks) == (1 if his.get("attack", {}).get("how") == "ships" else 0)
