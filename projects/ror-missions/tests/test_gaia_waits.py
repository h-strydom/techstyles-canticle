"""Whoever of nobody is meant for you stands on the map from the start as himself, in every mission (#4341).

The owner, 2026-12-29: "For things like this just place gaia units". Only a building is swapped when you come.
"""

from functools import cache

import pytest
from mission_reading import MISSIONS

from ror_missions.camps import BUILDINGS, WALLS, gaia
from ror_missions.changes import found_later
from ror_missions.comfort import Comfort
from ror_missions.conversion import left_out, new_object
from ror_missions.ending import end
from ror_missions.kept import load
from ror_missions.layout import laid_out, wanted
from ror_missions.names import object_name


@cache
def _strangers(mission: str) -> list[str]:
    """Name those who are meant for you and do not stand there as themselves, as nobody's."""
    original = load(MISSIONS[mission])
    scenario, numbers = laid_out(wanted(original, mission, Comfort()), mission)
    _ = end(scenario, original, numbers, mission, Comfort())
    placed = {
        unit.reference_id: (owner, unit.unit_const)
        for owner, units in enumerate(scenario.unit_manager.units)
        for unit in units
    }
    meant = (*gaia(original.neutral)[0], *found_later(original, mission))
    return [
        f"{object_name(thing.kind)} at ({int(thing.x)}, {int(thing.y)})"
        for thing in meant
        if object_name(thing.kind) not in BUILDINGS | WALLS
        and not left_out(thing.kind)
        and placed.get(numbers[thing.id]) != (0, new_object(thing.kind))
    ]


@pytest.mark.parametrize("mission", MISSIONS)
def test_nobody_who_waits_for_you_is_off_the_map(mission: str) -> None:
    assert not _strangers(mission)
