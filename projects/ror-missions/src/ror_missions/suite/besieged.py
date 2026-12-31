"""A map that a person looks at: how long one Horse Archer takes for each building, and for a soldier (comfort.md).

Not part of the whole suite. `suite --test archers` saves it. All targets have the same hit points and each has its own
archer, who cannot fall. So the seconds on the screen say what an arrow takes. The soldier waits on an islet: on open
ground he walks to his archer before the count starts.
"""

from dataclasses import dataclass

from ror_missions.against_buildings import hit_buildings_harder
from ror_missions.settings import rome_id
from ror_missions.suite.cell import Cell, Window
from ror_missions.suite.entry import FOE, PERSON, Entry
from ror_missions.suite.seen import there
from scenarios.library import FOREVER, Trigger, new_trigger

DAMAGE = 5
HIT_POINTS, MAX_RANGE = 0, 12  # Attributes of a unit.
SET, ADD = 1, 2
TARGET_HIT_POINTS, STURDY = 100, 2000
ORDER = 5  # Seconds: when every archer gets his target.
LATE = 45  # Seconds after that: by then each has fallen, unless an arrow takes much less.
GRASS, WATER = 0, 1  # Terrains.
APART = 16  # Tiles between two targets, so that no archer reaches that of another.


@dataclass(frozen=True)
class _Target:
    name: str
    seconds: int  # About what it took in the game, with the trigger doing what it says.
    early: int = 12  # Seconds after the order: before that, an arrow takes far too much.


TARGETS = (
    *(_Target("Guard Tower", 19), _Target("Small Wall", 25), _Target("House", 19), _Target("Town Center", 19)),
    *(_Target("Dock", 19), _Target("Wonder", 19), _Target("Clubman", 18)),
)


def against_buildings(cell: Cell) -> None:
    """One Horse Archer each shoots a Guard Tower, a Wall, a House, a Town Center, a Dock, a Wonder and a soldier."""
    person, foe = cell.number(PERSON), cell.number(FOE)
    hit_buildings_harder(cell.scenario, person, DAMAGE)
    setup = cell.at(1, "the same hit points, and nobody shoots back")
    _set(setup, person, "Horse Archer", HIT_POINTS, STURDY)
    _set(setup, foe, "Guard Tower", MAX_RANGE, 0)
    for number, target in enumerate(TARGETS):
        row, column = divmod(number, 4)
        x, y = 9 + APART * column, 6 + APART * row
        if target.name == "Dock":
            cell.ground(WATER, cell.area(x - 2, y - 2, x + 2, y + 2))
        if target.name == "Clubman":
            cell.ground(WATER, cell.area(x - 1, y - 1, x + 1, y + 1))
            cell.ground(GRASS, cell.area(x, y, x, y))
        _set(setup, foe, target.name, HIT_POINTS, TARGET_HIT_POINTS)
        (archer,) = cell.put(PERSON, rome_id("Horse Archer"), (x - 5, y))
        (shot,) = cell.put(FOE, rome_id(target.name), (x, y))
        order = cell.at(ORDER, f"shoot the {target.name}")
        _ = order.new_effect.task_object(
            source_player=person, selected_object_ids=[archer], location_object_reference=shot
        )
        _judge(cell, number, target, x, y)
    text = (
        "Do nothing until the seconds stand still. Then take a picture. Also click a Horse Archer and note his attack."
    )
    _ = cell.at(3, "say what to do").new_effect.display_instructions(source_player=1, display_time=60, message=text)


def _set(trigger: Trigger, player: int, name: str, attribute: int, value: int) -> None:
    _ = trigger.new_effect.modify_attribute(
        object_list_unit_id=rome_id(name),
        source_player=player,
        object_attributes=attribute,
        operation=SET,
        quantity=value,
    )


def _judge(cell: Cell, number: int, target: _Target, x: int, y: int) -> None:
    """Show the seconds for which the target stands after the order, and say when they are far off."""
    variable = f"{target.name} seconds"
    _ = cell.scenario.trigger_manager.add_variable(variable, number)
    stands = there(cell.number(FOE), rome_id(target.name), cell.around(x, y, 3))(1)
    counts = new_trigger(cell.scenario, f"count the seconds of the {target.name}")
    counts.enabled, counts.looping = False, True
    _ = counts.new_condition.timer(timer=1)
    _ = stands(counts)
    _ = counts.new_effect.change_variable(quantity=1, operation=ADD, variable=number)
    _ = cell.at(ORDER, f"start to count for the {target.name}").new_effect.activate_trigger(
        trigger_id=counts.trigger_id
    )
    line = new_trigger(cell.scenario, f"the line of the {target.name}")
    line.description = line.short_description = f"{target.name}: <{variable}> s, about {target.seconds}"
    line.display_on_screen = line.display_as_objective = True
    _ = line.new_condition.timer(timer=FOREVER)
    early, late = ORDER + target.early, ORDER + LATE
    cell.must(f"the {target.name} stands for {target.early} s", Window(early, early + 2), stands)
    cell.never(f"the {target.name} still stands after {LATE} s", Window(late, late + 4), stands)


ENTRY = Entry(
    "archers: against buildings",
    "each building falls to one Horse Archer in about half a minute",
    (16 * 4, 16 * 2),
    (PERSON, FOE),
    against_buildings,
    ((PERSON, FOE),),
)
