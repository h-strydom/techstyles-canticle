"""Hands the person the buildings of nobody that wait for him, with the people who stand there.

The game gives him single soldiers and villagers of nobody when he finds them, as far as we know, and maybe no
building (rules/README.md, "Gaia"). So a trigger gives him each camp of nobody with a building, as one whole, when
something of his comes near. A wall can stand around a town, so the area covers all of the camp. What the game has
given him before is not nobody's any more, and the trigger leaves it alone.
"""

from ror_missions.camps import BUILDINGS, camps, gaia, place
from ror_missions.conversion import left_out
from ror_missions.goals import you
from ror_missions.names import object_name
from ror_missions.originals import Original
from scenarios.library import Scenario, new_trigger

NEAR = 4  # Tiles around the camp. A soldier of nobody joins from 4 tiles away (suite/gaia.py).


def hand_over(scenario: Scenario, original: Original, numbers: dict[int, int]) -> None:
    """Write one trigger for each camp of nobody that has a building."""
    person, last = you(original).number, original.width - 1
    for camp in camps(gaia(original.neutral)[0]):
        if not any(object_name(thing.kind) in BUILDINGS for thing in camp):
            continue
        across, down = [int(thing.x) for thing in camp], [int(thing.y) for thing in camp]
        found = new_trigger(scenario, f"you come to what belongs to nobody at {place(camp[0])}")
        _ = found.new_condition.objects_in_area(
            quantity=1,
            source_player=person,
            area_x1=max(0, min(across) - NEAR),
            area_y1=max(0, min(down) - NEAR),
            area_x2=min(last, max(across) + NEAR),
            area_y2=min(last, max(down) + NEAR),
        )
        _ = found.new_effect.change_ownership(
            source_player=0,
            target_player=person,
            selected_object_ids=[numbers[thing.id] for thing in camp if not left_out(thing.kind)],
            flash_object=0,
        )
