"""Hands the person the buildings of nobody that wait for him, with the people who stand there.

The game gives him single soldiers and villagers of nobody when he finds them, as far as we know, and maybe no
building (rules/README.md, "Gaia"). So a trigger gives him each camp of nobody with a building, as one whole, when
something of his comes within 4 tiles of anything in it. A camp is rarely square, so the trigger looks at several
areas, of which any one is enough.

A building that changes hands keeps the flat look of nobody for ever, whatever architecture, age or research nobody
has. So the trigger removes each building and makes it anew for the person, which gives it the look of his people, and
it changes with his ages (measured in the game, 2026-12-27). People and goods change hands. So do:

- Farms, which look the same for everybody,
- walls.

A Dock comes anew only with a beach among its nine tiles: the one of Crete did, one on water alone was removed and none
came. Every Dock of these camps has a beach (test_handover.py).

Each building has a trigger of its own, which the camp's trigger switches on. It acts only while the building stands, so
that one destroyed from afar does not come back, and while no opponent has it, so that his is not taken or doubled. One
that the game has given the person already is made anew as well, at the price of what it was doing: a building that
changed hands keeps the look of nobody for ever, and one stands after it (measured).

A creation also succeeds where a soldier stands, and shuts him in. Nobody can stand inside a building, and none of the
file stands on the ground of one, so that does not happen here (test_handover.py).
"""

from collections import defaultdict
from collections.abc import Sequence
from itertools import count
from typing import Protocol

from ror_missions.camps import BUILDINGS, WALLS, camps, gaia, place
from ror_missions.conversion import left_out
from ror_missions.goals import you
from ror_missions.names import object_name
from ror_missions.originals import Object, Original
from scenarios.library import Scenario, Trigger, new_trigger

NEAR = 4  # Tiles around each thing of the camp. A soldier of nobody joins from 4 tiles away (suite/gaia.py).


CENTER = 109  # A Town Center comes first, for the room of the people.
NOBODY = 0
CHANGES_HANDS = WALLS | {"Farm"}  # Buildings that are not made anew.


class _Standing(Protocol):
    """What is read of a thing in the built scenario."""

    reference_id: int
    unit_const: int
    x: float
    y: float


type _Tile = tuple[int, int]
type _Area = tuple[int, int, int, int]  # The first and last column, then the first and last row.


def _rows(tiles: set[_Tile]) -> dict[int, set[int]]:
    rows: defaultdict[int, set[int]] = defaultdict(set)
    for x, y in tiles:
        rows[y].add(x)
    return rows


def _rectangles(tiles: set[_Tile]) -> set[_Area]:
    """Give the rectangles that lie in these tiles and are as high as their columns allow."""
    rows, found = _rows(tiles), set[_Area]()
    for top, columns in rows.items():
        shared, bottom = columns, top
        while shared:
            below = shared & rows.get(bottom + 1, set())
            for x in shared:
                if x - 1 not in shared:
                    last = next(end for end in count(x) if end + 1 not in shared)
                    found.add((x, last, top, bottom))
            shared, bottom = below, bottom + 1
    return found


def _tiles(area: _Area) -> set[_Tile]:
    x1, x2, y1, y2 = area
    return {(x, y) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1)}


def _cover(tiles: set[_Tile]) -> list[_Area]:
    """Cover the tiles with few rectangles: each time the one with the most tiles that are still open."""
    choices = {area: _tiles(area) for area in sorted(_rectangles(tiles))}
    left, found = set(tiles), list[_Area]()
    while left:
        best = max(choices, key=lambda area: len(choices[area] & left))
        found.append(best)
        left -= choices[best]
    return found


def _near(camp: list[Object], size: int) -> set[_Tile]:
    """Give the tiles of the map that are within reach of something of the camp."""
    on_map, reach = range(size), range(-NEAR, NEAR + 1)
    return {
        (x, y)
        for thing in camp
        for x in (int(thing.x) + step for step in reach)
        for y in (int(thing.y) + step for step in reach)
        if x in on_map and y in on_map
    }


def _make(trigger: Trigger, person: int, building: _Standing) -> None:
    """Make a building of the person where one stood. The whole tile at or before its middle gives the same place."""
    _ = trigger.new_effect.create_object(
        source_player=person,
        object_list_unit_id=building.unit_const,
        location_x=int(building.x),
        location_y=int(building.y),
    )


def _anew(scenario: Scenario, person: int, others: list[int], building: _Standing) -> Trigger:
    """Write the trigger that takes a building of nobody away and makes it for the person, off at first."""
    trigger = new_trigger(scenario, f"the building at ({int(building.x)}, {int(building.y)}) is made anew")
    trigger.enabled = False
    _ = trigger.new_condition.destroy_object(unit_object=building.reference_id, inverted=1)
    for other in others:
        _ = trigger.new_condition.capture_object(unit_object=building.reference_id, source_player=other, inverted=1)
    _ = trigger.new_effect.remove_object(source_player=NOBODY, selected_object_ids=[building.reference_id])
    _make(trigger, person, building)
    return trigger


def _give(scenario: Scenario, original: Original, found: Trigger, there: list[Object], numbers: dict[int, int]) -> None:
    """Give the person what is in a camp, and switch on the triggers that make its buildings anew."""
    person = you(original).number
    others = [player.number for player in original.players if player.number != person]
    anew = {numbers[thing.id] for thing in there if object_name(thing.kind) in BUILDINGS - CHANGES_HANDS}
    if rest := [numbers[thing.id] for thing in there if numbers[thing.id] not in anew]:
        _ = found.new_effect.change_ownership(
            source_player=NOBODY, target_player=person, selected_object_ids=rest, flash_object=0
        )
    placed: Sequence[_Standing] = scenario.unit_manager.units[NOBODY]
    standing = [each for each in placed if each.reference_id in anew]
    for building in sorted(standing, key=lambda each: each.unit_const != CENTER):
        _ = found.new_effect.activate_trigger(trigger_id=_anew(scenario, person, others, building).trigger_id)


def hand_over(scenario: Scenario, original: Original, numbers: dict[int, int]) -> None:
    """Write one trigger for each camp of nobody that has a building."""
    person = you(original).number
    towns = [
        camp for camp in camps(gaia(original.neutral)[0]) if any(object_name(thing.kind) in BUILDINGS for thing in camp)
    ]
    for camp in towns:
        there = [thing for thing in camp if not left_out(thing.kind)]
        found = new_trigger(scenario, f"you come to what belongs to nobody at {place(camp[0])}")
        for number, (x1, x2, y1, y2) in enumerate(_cover(_near(there, original.width))):
            if number:
                _ = found.new_condition.or_()
            _ = found.new_condition.objects_in_area(
                quantity=1, source_player=person, area_x1=x1, area_y1=y1, area_x2=x2, area_y2=y2
            )
        _give(scenario, original, found, there, numbers)
