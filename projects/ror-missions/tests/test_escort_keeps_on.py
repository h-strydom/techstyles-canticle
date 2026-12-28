"""The escort goes on to the next thing when one is out of reach, shuts no river, and takes new ships along.

Read from the maps: with a house of yours at (66, 92), nearer to the beach than the Town Center at (69, 82) and more
than 14 tiles from all water of the escort, it never went for the Town Center. In Coup a ship at (56, 70) closes the
river between the harbour of the Soga and their beaches.
"""

import math
import re

import pytest
from mission_reading import MISSIONS
from test_escort_attacks import TOWN_CENTER, Harbour
from test_landed import LANDINGS

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.reach import Ground, pieces
from ror_missions.settings import all_settings
from ror_missions.shores import boarding

HOUSE = (66, 92)
ESCORTS = [(m, n) for m, n in LANDINGS if all_settings()[m][str(n)].get("landing", {}).get("escort")]
type Place = tuple[int, int]


def test_the_escort_goes_on_to_the_next_thing_when_one_is_out_of_reach() -> None:
    harbour = Harbour()
    harbour.yours = [HOUSE, TOWN_CENTER]
    for _ in range(4):
        harbour.turn()
    assert math.dist(harbour.orders[-1], TOWN_CENTER) <= 14
    orders = len(harbour.orders)
    for _ in range(4):
        harbour.turn()
    assert len(harbour.orders) == orders  # And stays with it.


@pytest.mark.parametrize(("mission", "number"), ESCORTS)
def test_no_ship_that_rests_at_a_place_shuts_the_water(mission: str, number: int) -> None:
    original = load(MISSIONS[mission])
    text = script_for(original, mission, number)

    def said(name: str) -> list[Place]:
        across, down = ([int(str(f[1])) for f in re.finditer(rf"set-goal {name}-{axis} (\d+)", text)] for axis in "xy")
        return list(zip(across, down, strict=True))

    size = original.width
    things = [*original.neutral, *(each for one in original.players for each in one.objects)]
    numbers = pieces(Ground("original", size, original.terrain, [(t.kind, t.x, t.y) for t in things]), "ship")
    water = {(place % size, place // size) for place, number_ in enumerate(numbers) if number_ >= 0}
    plan = all_settings()[mission][str(number)].get("landing", {})
    named = (harbour[0], harbour[1]) if (harbour := plan.get("harbour")) else None
    at = boarding(original.players[number - 1], named)
    assert at
    start = min(water, key=lambda tile: math.dist(tile, at))
    # A ship waits off one beach while the other is not in use.
    waiting = [([beach], place) for beach, place in zip(said("gl-beach"), said("gl-water"), strict=True)]
    places = [*((said("gl-beach"), place) for place in said("gl-aim-place")), *waiting]
    assert waiting
    for beaches, (x, y) in places:
        hull = {(x + across, y + down) for across in (-1, 0, 1) for down in (-1, 0, 1)}
        seen, todo = {start}, [start]
        while todo:
            here = todo.pop()
            for step in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                there = here[0] + step[0], here[1] + step[1]
                if there in water and there not in seen and there not in hull:
                    seen.add(there)
                    todo.append(there)
        for beach in beaches:
            assert any(math.dist(tile, beach) <= 1.5 for tile in seen), ((x, y), beach)


def test_a_warship_that_comes_after_the_order_gets_it_too() -> None:
    harbour = Harbour()
    harbour.turn()
    at_the_dock, resting, fighting = (57, 22), (47, 86), (60, 40)
    harbour.ships = [(at_the_dock, -1), (resting, -1), (fighting, 600)]
    harbour.ordered = []
    harbour.turn()
    assert harbour.ordered == [[(at_the_dock, -1)]]
