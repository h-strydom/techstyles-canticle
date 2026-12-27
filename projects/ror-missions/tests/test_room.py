"""Whoever trains has room for one more person at the start: 4 for each House and Town Center, and what we add.

Nineveh had 111 people and room for 108, so its one villager built its Wonder and no second one could be trained.
"""

import pytest
from mission_reading import ended

from ror_missions.camps import BUILDINGS, CAPTURED, SCENERY, WALLS
from ror_missions.comfort import Comfort
from ror_missions.conversion import left_out
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.names import object_name
from ror_missions.settings import all_settings

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
ROOM = 4  # The resource of a trigger: room for people.
TRAINERS = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if his.get("trains") or his.get("town", {}).get("villagers")
]


@pytest.mark.parametrize(("mission", "number"), TRAINERS)
def test_whoever_trains_starts_with_room_for_one_more(mission: str, number: int) -> None:
    original = load(MISSIONS[mission])
    things = wanted(original, mission, Comfort()).players[number - 1].objects
    names = [object_name(thing.kind) for thing in things if not left_out(thing.kind)]
    people = sum(name not in BUILDINGS | WALLS | SCENERY | CAPTURED for name in names)
    room = 4 * sum(name in ("House", "Town Center") for name in names)
    scenario, _ = ended(mission, original)
    added = sum(
        effect.quantity
        for trigger in scenario.trigger_manager.triggers
        for effect in trigger.effects
        if effect.tribute_list == ROOM and effect.source_player == number
    )
    assert room + added > people


def test_nineveh_has_two_villagers_side_by_side_from_the_start() -> None:
    """The owner saw two go to the Wonder at once."""
    name = "voices-of-babylon-8"
    theirs = wanted(load(MISSIONS[name]), name, Comfort()).players[1].objects
    one, two = (thing for thing in theirs if object_name(thing.kind) == "Villager")
    assert max(abs(one.x - two.x), abs(one.y - two.y)) <= 1
