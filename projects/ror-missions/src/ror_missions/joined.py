"""Says on the screen what has joined the person, when a trigger hands it to him.

The owner, 2026-12-28: "Never in normal chat, make it a notification - a message in the middle of the screen." One line
for each camp, on the middle panel, so that it does not replace an objective, a demand or the version, which all stand
on the top one. What joins by the game's own way has no line.
"""

from collections import Counter

from ror_missions.conversion import new_object
from ror_missions.grid import on_grid
from ror_missions.names import object_name
from ror_missions.originals import Object
from scenarios.library import Scenario, Trigger, new_trigger

MIDDLE = 1  # The panel between the top of the screen and its centre.
SHOWN = 10  # Seconds.
SOON = 3  # Seconds. So late all that comes has come.
BUILDING = 2  # The type of an object, as a condition asks for it.
VILLAGE = 3  # So many Houses without a Town Center are a village.
NUMBERS = ("Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve")


def _plural(name: str) -> str:
    if name == "Cavalry":
        return name
    return f"{name.removesuffix('man')}men" if name.endswith("man") else f"{name}s"


def line(there: list[Object]) -> str:
    """Name what joins: a town, a village, one kind of thing with its number, or else a camp."""
    found = Counter(object_name(thing.kind) for thing in there)
    if "Town Center" in found:
        return "A town has joined you"
    if found["House"] >= VILLAGE:
        return "A village has joined you"
    if len(found) > 1:
        return "A camp has joined you"
    ((name, number),) = found.items()
    if number == 1:
        return f"{'An' if name[0] in 'AEIOU' else 'A'} {name} has joined you"
    many = NUMBERS[number - 2] if number - 2 < len(NUMBERS) else str(number)
    return f"{many} {_plural(name)} have joined you"


def say(
    scenario: Scenario, person: int, there: list[Object], anew: list[Object], numbers: dict[int, int]
) -> list[Trigger]:
    """Write the line of a camp, and what ends it when nothing has come. Both are off, for the camp's trigger to start.

    The line comes when one thing of the camp is the person's: by its number what changes hands, and by its place a
    building that is made anew, which gets a new number.
    """
    text = line(there)
    where = f"({int(there[0].x)}, {int(there[0].y)})"
    says = new_trigger(scenario, f"joined: {text} {where}")
    says.enabled = False
    for place, thing in enumerate(there):
        if place:
            _ = says.new_condition.or_()
        if thing in anew:
            x, y = (int(each) for each in on_grid(new_object(thing.kind), thing.x, thing.y))
            _ = says.new_condition.objects_in_area(
                quantity=1, source_player=person, object_type=BUILDING, area_x1=x, area_y1=y, area_x2=x, area_y2=y
            )
        else:
            _ = says.new_condition.capture_object(unit_object=numbers[thing.id], source_player=person)
    _ = says.new_effect.display_instructions(
        source_player=person, display_time=SHOWN, instruction_panel_position=MIDDLE, message=text
    )
    over = new_trigger(scenario, f"no more: {text} {where}")
    over.enabled = False
    _ = over.new_condition.timer(timer=SOON)
    _ = over.new_effect.deactivate_trigger(trigger_id=says.trigger_id)
    return [says, over]
