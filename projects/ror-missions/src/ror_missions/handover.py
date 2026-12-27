"""Hands the person the buildings of nobody that wait for him, with the people who stand there.

The game gives him single soldiers and villagers of nobody when he finds them, as far as we know, and maybe no
building (rules/README.md, "Gaia"). So a trigger gives him each camp of nobody with a building, as one whole, when
something of his comes within 4 tiles of anything in it. A camp is rarely square, so the trigger looks at several
areas, of which any one is enough. What the game has given him before is not nobody's any more, and the trigger leaves
it alone.

A building keeps its look when it changes hands. So nobody has the person's architecture, and his age from the first
moment. The age comes by research, which keeps the id of each building: one of a later id has no buttons.
"""

from collections import defaultdict
from itertools import count

from ror_missions.camps import BUILDINGS, camps, gaia, place
from ror_missions.conversion import civilization, left_out
from ror_missions.goals import you
from ror_missions.names import object_name
from ror_missions.originals import AGES, Object, Original
from scenarios.library import Scenario, new_trigger

NEAR = 4  # Tiles around each thing of the camp. A soldier of nobody joins from 4 tiles away (suite/gaia.py).


FIRST_AGE = 2  # As the file counts the Stone Age.
AGE_TECHNOLOGIES = (101, 102, 103)  # Tool, Bronze and Iron Age.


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


def _looks_like_yours(scenario: Scenario, original: Original) -> None:
    """Give nobody the architecture and the age of the person."""
    person = you(original)
    age = AGES.index(person.age)
    nobody = scenario.player_manager.players[0]
    nobody.architecture_set = civilization(person.civilization)
    nobody.starting_age = FIRST_AGE + age
    if not (technologies := AGE_TECHNOLOGIES[:age]):
        return
    grows = new_trigger(scenario, "what belongs to nobody is of your age")  # Also if the file's field does nothing.
    for technology in technologies:
        _ = grows.new_effect.research_technology(source_player=0, technology=technology, force_research_technology=1)


def hand_over(scenario: Scenario, original: Original, numbers: dict[int, int]) -> None:
    """Write one trigger for each camp of nobody that has a building."""
    person = you(original).number
    towns = [
        camp for camp in camps(gaia(original.neutral)[0]) if any(object_name(thing.kind) in BUILDINGS for thing in camp)
    ]
    if towns:
        _looks_like_yours(scenario, original)  # In front of the triggers that hand them over.
    for camp in towns:
        there = [thing for thing in camp if not left_out(thing.kind)]
        found = new_trigger(scenario, f"you come to what belongs to nobody at {place(camp[0])}")
        for number, (x1, x2, y1, y2) in enumerate(_cover(_near(there, original.width))):
            if number:
                _ = found.new_condition.or_()
            _ = found.new_condition.objects_in_area(
                quantity=1, source_player=person, area_x1=x1, area_y1=y1, area_x2=x2, area_y2=y2
            )
        _ = found.new_effect.change_ownership(
            source_player=0,
            target_player=person,
            selected_object_ids=[numbers[thing.id] for thing in there],
            flash_object=0,
        )
