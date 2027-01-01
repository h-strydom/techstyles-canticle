"""Known Lands: the ground around the player's first Town Center that he has explored when the battle starts.

As in the old Crucible: map revealers of his stand there for the first seconds, and what they saw stays explored.
"""

import math

from AoE2ScenarioParser.datasets.other import OtherInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.players import PlayerId  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.battle import Battle
from crucible.field import YOU, Field, Thing
from scenarios.library import Scenario, new_trigger

EFFECT = "explore"
TOWN_SIGHT, SIGHT = 8, 4  # tiles that a Town Center and a map revealer see
_SECONDS = 3


def spots(start: Thing, size: int, reach: int) -> list[tuple[float, float]]:
    """Give where the map revealers stand, to show so many tiles more than the Town Center sees."""
    far, step = TOWN_SIGHT + reach - SIGHT / 2, SIGHT * 1.4
    span = range(-int(far / step) - 1, int(far / step) + 2)
    places = ((start.x + i * step, start.y + j * step) for i in span for j in span)
    return [
        (int(x) + 0.5, int(y) + 0.5)
        for x, y in places
        if TOWN_SIGHT - SIGHT < math.dist((x, y), (start.x, start.y)) <= far and 0 <= x < size and 0 <= y < size
    ]


def add(scenario: Scenario, battle: Battle, field: Field) -> None:
    """Show the ground in a battle that gives it."""
    reach = int(sum(each.value or 0 for each in battle.players[0].effects if each.do == EFFECT))
    if not reach:
        return
    for x, y in spots(field.start(YOU), field.size, reach):
        _ = scenario.unit_manager.add_unit(PlayerId(YOU), unit_const=OtherInfo.MAP_REVEALER.ID, x=x, y=y)
    ends = new_trigger(scenario, "Crucible: the first look ends")
    _ = ends.new_condition.timer(timer=_SECONDS)
    _ = ends.new_effect.remove_object(object_list_unit_id=OtherInfo.MAP_REVEALER.ID, source_player=YOU)
