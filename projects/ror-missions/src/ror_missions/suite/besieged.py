"""A map that a person looks at: what his Horse Archers do to buildings, and to a soldier (comfort.md).

Not part of the whole suite. `suite --test archers` saves it. Without the added damage the Guard Tower of 240 hit
points stands for about 36 seconds against five of them, and with it for about 11.
"""

from ror_missions.against_buildings import hit_buildings_harder
from ror_missions.settings import rome_id
from ror_missions.suite.cell import Cell, Window
from ror_missions.suite.entry import FOE, PERSON, Entry
from ror_missions.suite.seen import there

DAMAGE = 5
# Seconds: when the archers get each target, in this order.
TARGETS = (("Guard Tower", (10, 6), 5), ("Small Wall", (10, 9), 40), ("House", (10, 12), 60), ("Clubman", (20, 9), 80))
TOWER_GONE = 25  # Seconds: between the two times, with room for the first arrows.


def against_buildings(cell: Cell) -> None:
    """Five Horse Archers shoot a Guard Tower, a Wall, a House and then a soldier."""
    person, foe = cell.number(PERSON), cell.number(FOE)
    archers = cell.put(PERSON, rome_id("Horse Archer"), *((5, y) for y in range(7, 12)))
    hit_buildings_harder(cell.scenario, person, DAMAGE)
    for name, place, second in TARGETS:
        (target,) = cell.put(FOE, rome_id(name), place)
        order = cell.at(second, f"shoot the {name}")
        _ = order.new_effect.task_object(
            source_player=person, selected_object_ids=archers, location_object_reference=target
        )
    text = "Click a Horse Archer and note his attack. Watch the hit points of each target, also of the Clubman."
    _ = cell.at(3, "say what to do").new_effect.display_instructions(source_player=1, display_time=60, message=text)
    tower = there(foe, rome_id("Guard Tower"), cell.whole)(1)
    cell.needs("the Guard Tower stands at first", Window(1, 4), tower)
    cell.never("the Guard Tower still stands", Window(5 + TOWER_GONE, 9 + TOWER_GONE), tower)
    for name, _, second in TARGETS[1:]:
        cell.note(
            f"the {name} still stands 18 s after the order",
            Window(second + 18, second + 20),
            there(foe, rome_id(name), cell.whole)(1),
        )


ENTRY = Entry(
    "archers: against buildings",
    "Horse Archers bring a Guard Tower down fast",
    (26, 18),
    (PERSON, FOE),
    against_buildings,
    ((PERSON, FOE),),
)
