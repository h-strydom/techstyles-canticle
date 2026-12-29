"""Whoever of nobody is meant for you lives until you come, where an opponent hits an area (handover.py, #4321).

Seen on 2026-12-29: the four captives of Raid on Babylon were gone when a wave with Stone Throwers had walked by.
"""

from functools import cache

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.camps import BUILDINGS, WALLS, gaia
from ror_missions.changes import found_later
from ror_missions.comfort import Comfort
from ror_missions.conversion import left_out, new_object
from ror_missions.ending import end
from ror_missions.goals import you
from ror_missions.grid import on_grid
from ror_missions.joined import groups, seen_at_the_start
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import laid_out, short_name, wanted
from ror_missions.names import object_name
from ror_missions.originals import Object, Original
from ror_missions.settings import all_settings
from ror_missions.standing import ROCK
from scenarios.library import Scenario, Trigger

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
AREA = frozenset({"Stone Thrower", "Catapult", "Heavy Catapult", "Catapult Trireme", "Juggernaught"})
SHIPS = frozenset(
    {"Scout Ship", "War Galley", "Trireme", "Catapult Trireme", "Juggernaught", "Light Transport", "Heavy Transport"}
)


def _splash(original: Original, mission: str) -> bool:
    """Say whether a computer player has, or trains, something that hits an area."""
    start = {object_name(thing.kind) for player in original.players[1:] for thing in player.objects}
    trained = {name for each in all_settings().get(mission, {}).values() for name in each.get("trains", {})}
    return bool(AREA & (start | trained))


def _men(original: Original, mission: str) -> list[Object]:
    """Give the people and machines of nobody on land who are meant for you."""
    meant = (*gaia(original.neutral)[0], *found_later(original, mission))
    spared = BUILDINGS | WALLS | SHIPS
    mine = [thing for thing in you(original).objects if thing not in found_later(original, mission)]
    near = seen_at_the_start(meant, mine)  # Who stands with one of these is yours within seconds.
    seen = {thing.id for group in groups(meant) if near.intersection(t.id for t in group) for thing in group}
    return [t for t in meant if object_name(t.kind) not in spared and not left_out(t.kind) and t.id not in seen]


DANGER = sorted(name for name, original in MISSIONS.items() if _splash(original, name) and _men(original, name))


@cache
def _made(mission: str) -> tuple[Scenario, dict[int, int], list[Trigger]]:
    original = wanted(MISSIONS[mission], mission, Comfort())
    scenario, numbers = laid_out(original, mission)
    _ = end(scenario, MISSIONS[mission], numbers, mission, Comfort())
    return scenario, numbers, list(scenario.trigger_manager.triggers)


def test_the_raid_is_one_of_them() -> None:
    assert "reign-of-the-hittites-2" in DANGER


@pytest.mark.parametrize("mission", DANGER)
def test_nobody_of_yours_stands_in_the_open(mission: str) -> None:
    scenario, numbers, _ = _made(mission)
    placed = {unit.reference_id: unit.unit_const for units in scenario.unit_manager.units for unit in units}
    open_ = [
        (object_name(thing.kind), int(thing.x), int(thing.y))
        for thing in _men(MISSIONS[mission], mission)
        if placed.get(numbers[thing.id]) == new_object(thing.kind)
    ]
    assert not open_


@pytest.mark.parametrize("mission", DANGER)
def test_a_trigger_makes_each_of_them_yours_on_his_tile(mission: str) -> None:
    _, _, triggers = _made(mission)
    person = you(MISSIONS[mission]).number
    made = {
        (effect.object_list_unit_id, effect.location_x, effect.location_y)
        for trigger in triggers
        for effect in trigger.effects
        if effect.effect_type == EffectId.CREATE_OBJECT and effect.source_player == person
    }
    for thing in _men(MISSIONS[mission], mission):
        x, y = (int(each) for each in on_grid(new_object(thing.kind), thing.x, thing.y))
        rocks = any(
            (int(each.x), int(each.y)) == (x, y) and not left_out(each.kind) and new_object(each.kind) == ROCK
            for each in MISSIONS[mission].neutral
        )
        reach = 1 if rocks else 0  # Nobody is made on rocks (standing.py).
        near = [
            (a, b) for kind, a, b in made if kind == new_object(thing.kind) and max(abs(a - x), abs(b - y)) <= reach
        ]
        assert near, f"{object_name(thing.kind)} at ({x}, {y})"


@pytest.mark.parametrize("mission", DANGER)
def test_no_condition_asks_for_one_who_is_not_there_yet(mission: str) -> None:
    """A condition on an object that is gone spoils its whole trigger (F-0051)."""
    _, numbers, triggers = _made(mission)
    gone = {numbers[thing.id] for thing in _men(MISSIONS[mission], mission)}
    asked = [
        trigger.name
        for trigger in triggers
        for each in trigger.conditions
        if each.condition_type != ConditionId.OR and each.unit_object in gone
    ]
    assert not asked


def made_triggers(mission: str) -> list[Trigger]:
    return _made(mission)[2]
