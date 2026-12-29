"""Hands the person the buildings of nobody that wait for him, with the people who stand there.

The game gives him single soldiers and villagers of nobody when he finds them, as far as we know, and maybe no
building (rules/README.md, "Gaia"). So a trigger gives him each camp of nobody with a building, as one whole, when
a villager, soldier or Priest of his comes within 4 tiles of anything in it. A camp is rarely square, so the trigger
looks at several areas, of which any one is enough.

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
from itertools import count, product

from ror_missions.camps import BUILDINGS, WALLS, camps, gaia, place
from ror_missions.changes import found_later, handed_over
from ror_missions.conversion import left_out, new_object
from ror_missions.goals import you
from ror_missions.grid import on_grid
from ror_missions.held import held, plant_flags
from ror_missions.joined import Screen, groups, lines, seen_at_the_start
from ror_missions.names import object_name
from ror_missions.originals import Object, Original
from ror_missions.seeing import CIVILIAN, MILITARY, PRIEST_GROUP
from ror_missions.standing import Tile, stands_up, tiles
from scenarios.library import Scenario, Trigger, new_trigger

NEAR = 4  # Tiles around each thing of the camp. A soldier of nobody joins from 4 tiles away (suite/gaia.py).


CENTER = 109  # A Town Center comes first, for the room of the people.
NOBODY = 0
CHANGES_HANDS = WALLS | {"Farm"}  # Buildings that are not made anew.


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


def _anew(scenario: Scenario, person: int, others: list[int], thing: Object, number: int) -> Trigger:
    """Write the trigger that takes a building of nobody away and makes it for the person, off at first.

    It comes where it stood: the whole tile at or before its middle gives the same place. All is read from the original,
    because the triggers are also counted on a scenario without a map (layout.triggers_of).
    """
    kind = new_object(thing.kind)
    x, y = (int(each) for each in on_grid(kind, thing.x, thing.y))
    trigger = new_trigger(scenario, f"the building at ({x}, {y}) is made anew")
    trigger.enabled = False
    _ = trigger.new_condition.destroy_object(unit_object=number, inverted=1)
    for other in others:
        _ = trigger.new_condition.capture_object(unit_object=number, source_player=other, inverted=1)
    _ = trigger.new_effect.remove_object(source_player=NOBODY, selected_object_ids=[number])
    _ = trigger.new_effect.create_object(source_player=person, object_list_unit_id=kind, location_x=x, location_y=y)
    return trigger


def _stand(
    scenario: Scenario,
    original: Original,
    found: Trigger,
    waiting: list[tuple[Object, list[Tile]]],
    numbers: dict[int, int],
) -> None:
    """Take away the flags of those who wait, and switch on the triggers that make them for the person (held.py)."""
    if not waiting:
        return
    _ = found.new_effect.remove_object(
        source_player=NOBODY, selected_object_ids=[numbers[thing.id] for thing, _ in waiting]
    )
    for thing, spots in waiting:
        players = [player.number for player in original.players]
        for made in stands_up(scenario, you(original).number, players, thing, spots):
            _ = found.new_effect.activate_trigger(trigger_id=made.trigger_id)


def _give(scenario: Scenario, original: Original, found: Trigger, there: list[Object], numbers: dict[int, int]) -> None:
    """Give the person what is in a camp, and switch on the triggers that make its buildings anew."""
    person = you(original).number
    others = [player.number for player in original.players if player.number != person]
    anew = [thing for thing in there if object_name(thing.kind) in BUILDINGS - CHANGES_HANDS]
    if rest := [numbers[thing.id] for thing in there if thing not in anew]:
        _ = found.new_effect.change_ownership(
            source_player=NOBODY, target_player=person, selected_object_ids=rest, flash_object=0
        )
    for thing in sorted(anew, key=lambda each: new_object(each.kind) != CENTER):
        made = _anew(scenario, person, others, thing, numbers[thing.id])
        _ = found.new_effect.activate_trigger(trigger_id=made.trigger_id)


def _come(found: Trigger, person: int, areas: list[_Area]) -> None:
    """Let a camp be found by a civilian, a soldier or a Priest of the person, in any of its areas.

    A flag or a building of his is no visit: two flags in Vengeance gave him his archers among the Looters at once.
    """
    kinds: tuple[dict[str, int], ...] = (
        {"object_type": CIVILIAN},
        {"object_type": MILITARY},
        {"object_group": PRIEST_GROUP},
    )
    for number, ((x1, x2, y1, y2), kind) in enumerate(product(areas, kinds)):
        if number:
            _ = found.new_condition.or_()
        _ = found.new_condition.objects_in_area(
            quantity=1, source_player=person, area_x1=x1, area_y1=y1, area_x2=x2, area_y2=y2, **kind
        )


def hand_over(screen: Screen, scenario: Scenario, original: Original, numbers: dict[int, int], mission: str) -> None:
    """Write one trigger for each camp of nobody that has a building, or that we name or have made wait for the person.

    Soldiers of nobody join by themselves, but not surely where a computer player stands as near as they (tries.md).
    """
    person = you(original).number
    places = handed_over(mission)
    off_the_map = held(original, mission)
    plant_flags(scenario, numbers, off_the_map)
    spots = tiles(original, off_the_map)
    towns = [
        camp
        for camp in camps(gaia(original.neutral)[0])
        if any(
            object_name(thing.kind) in BUILDINGS or (int(thing.x), int(thing.y)) in places or thing in off_the_map
            for thing in camp
        )
    ]
    later = [camp for camp in camps(found_later(original, mission)) if camp[0] not in [t for c in towns for t in c]]
    for camp in [*towns, *later]:
        there = [thing for thing in camp if not left_out(thing.kind)]
        found = new_trigger(scenario, f"you come to what belongs to nobody at {place(camp[0])}")
        _come(found, person, _cover(_near(there, original.width)))
        waiting = [thing for thing in there if thing in off_the_map]
        for each in _says(screen, there, numbers, mission, waiting):
            _ = found.new_effect.activate_trigger(trigger_id=each.trigger_id)
        _stand(scenario, original, found, [(thing, spots[thing.id]) for thing in waiting], numbers)
        _give(scenario, original, found, [each for each in there if each not in waiting], numbers)
    _others_say(screen, original, numbers, mission, towns)


def _says(
    screen: Screen, there: list[Object], numbers: dict[int, int], mission: str, waiting: list[Object]
) -> list[Trigger]:
    """Give the triggers of the lines of a camp that its own trigger starts.

    Where somebody waits under a flag, nothing can ask who has him, so the line is said as the camp comes. A camp with a
    building says what it is. The others are named in _others_say.
    """
    if waiting:
        return [screen.announce(lines(tuple(there), mission)[0].text)]
    if _built(there):
        return screen.say(lines(tuple(there), mission), numbers, handed=True, seen=frozenset())
    return []


def _built(camp: list[Object]) -> bool:
    return any(object_name(thing.kind) in BUILDINGS for thing in camp)


def _others_say(
    screen: Screen, original: Original, numbers: dict[int, int], mission: str, towns: list[list[Object]]
) -> None:
    """Name the men and ships of nobody who are in no camp with a building, when they become the person's."""
    off_the_map = held(original, mission)
    spoken = [camp for camp in towns if _built(camp) or any(thing in off_the_map for thing in camp)]
    inside = {thing.id for camp in spoken for thing in camp} | {thing.id for thing in off_the_map}
    later = found_later(original, mission)
    nobodys = (*gaia(original.neutral)[0], *later)
    loose = {thing.id: thing for thing in nobodys if thing.id not in inside and not left_out(thing.kind)}
    yours = [thing for thing in you(original).objects if thing not in later]  # The file has those as his.
    seen = seen_at_the_start(list(loose.values()), yours)
    for group in groups(list(loose.values())):
        _ = screen.say(lines(tuple(group), mission), numbers, handed=False, seen=seen)
