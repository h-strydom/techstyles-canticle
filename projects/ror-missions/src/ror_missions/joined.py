"""Says on the screen what has joined the person, when something of nobody becomes his.

The owner, 2026-12-28: "Never in normal chat, make it a notification - a message in the middle of the screen." It goes
on the middle panel, so that it does not replace an objective, a demand or the version, which all stand on the top one.
Only the line is written here: nobody is handed over by it.

A camp with a building that a trigger hands over says it once, started by that trigger (handover.py). All other men and
ships of nobody say it when they become the person's, by the game's own way or by a trigger. Those who stand together
are one group, and a group says one line, once: however many join later, it is not said again.

A line names no number, because some of a group may be lost before the person comes. It says more than one only while
he has two of them, which is why one group can have several triggers, of which the first that holds ends the others.
"""

import math
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import combinations

from ror_missions.camps import BUILDINGS, camps
from ror_missions.conversion import new_object
from ror_missions.grid import on_grid
from ror_missions.names import object_name
from ror_missions.originals import Object
from ror_missions.reach import footprint
from scenarios.library import Scenario, Trigger, new_trigger

MIDDLE = 1  # The panel between the top of the screen and its centre.
SHOWN = 10  # Seconds.
LATE = 2  # Seconds. So long one line waits for a second one to join, or for a building to be made.
OVER = 5  # Seconds. After this a camp says nothing any more, so that nothing built later on its ground does.
TOUCHING = 10  # Tiles. Men who are no further apart are one group: the areas from which they are found touch.
VILLAGE = 3  # So many Houses without a Town Center are a village.
FEW = 3  # So many different things are named one by one.
SHIPS = frozenset(
    {"Scout Ship", "War Galley", "Trireme", "Catapult Trireme", "Juggernaught", "Light Transport", "Heavy Transport"}
)
# Where the sheet of a mission calls a place otherwise than its Houses would.
CALLED = {"voices-of-babylon-5": "A camp has joined you"}


@dataclass(frozen=True)
class Line:
    """One text, and what of a group must be the person's for it."""

    text: str
    things: tuple[Object, ...]
    needs: int  # So many of them: 1, 2, or all, which is their number.
    late: bool = False  # Whether it waits for others to join.


def _a(name: str) -> str:
    return f"{'an' if name[0] in 'AEIOU' else 'a'} {name}"


def _one(name: str) -> str:
    said = _a("Cavalryman" if name == "Cavalry" else name)  # One of them is no "Cavalry".
    return f"{said[0].upper()}{said[1:]} has joined you"


def _plural(name: str) -> str:
    if name == "Cavalry":
        return name
    return f"{name.removesuffix('man')}men" if name.endswith("man") else f"{name}s"


def _mixed(there: tuple[Object, ...], names: list[str]) -> list[Line]:
    """Name a few different things one by one, and else say what they are together."""
    built = any(name in BUILDINGS for name in names)
    if len(there) <= FEW and len(set(names)) == len(names):
        ordered = sorted(names, key=lambda name: (name not in BUILDINGS, name))
        *first, last = (_a(name) for name in ordered)
        together = f"{', '.join(first)} and {last} have joined you"
        found = [Line(together[0].upper() + together[1:], there, len(there))]
        if len(there) == 2:  # noqa: PLR2004 A pair names the one who is left.
            return [*found, *(Line(_one(object_name(each.kind)), (each,), 1, late=True) for each in there)]
        return [*found, Line("A camp has joined you", there, 1, late=True)]
    if built:
        return [Line("A camp has joined you", there, 1)]
    noun = "ship" if set(names) <= SHIPS else "soldier"
    return [
        Line(f"{noun.capitalize()}s have joined you", there, 2),
        Line(f"A {noun} has joined you", there, 1, late=True),
    ]


def lines(there: tuple[Object, ...], mission: str) -> list[Line]:
    """Give the lines of a group, the one that is wanted first."""
    names = [object_name(thing.kind) for thing in there]
    found = Counter(names)
    if "Town Center" in found:
        return [Line("A town has joined you", there, 1)]
    if found["House"] >= VILLAGE:
        return [Line(CALLED.get(mission, "A village has joined you"), there, 1)]
    if len(found) > 1:
        return _mixed(there, names)
    (name,) = found
    if len(there) == 1:
        return [Line(_one(name), there, 1)]
    return [Line(f"{_plural(name)} have joined you", there, 2), Line(_one(name), there, 1, late=True)]


def groups(things: Sequence[Object]) -> list[list[Object]]:
    """Put together those who stand so near that they are found almost in one go."""
    return camps(things, near=TOUCHING)


def _mine(trigger: Trigger, person: int, thing: Object, number: int) -> None:
    """Ask for one thing: by its number what changes hands, and by its ground a building that is made anew."""
    kind = new_object(thing.kind)
    size = footprint(kind) if object_name(thing.kind) in BUILDINGS else None
    if size is None:  # A Farm too: it changes hands.
        _ = trigger.new_condition.capture_object(unit_object=number, source_player=person)
        return
    x, y = on_grid(kind, thing.x, thing.y)
    _ = trigger.new_condition.objects_in_area(
        quantity=1,
        source_player=person,
        object_type=2,  # A building.
        area_x1=math.floor(x - size[0]),
        area_y1=math.floor(y - size[1]),
        area_x2=math.ceil(x + size[0]) - 1,
        area_y2=math.ceil(y + size[1]) - 1,
    )


def _asks(trigger: Trigger, person: int, line: Line, numbers: dict[int, int]) -> None:
    for place, enough in enumerate(combinations(line.things, line.needs)):
        if place:
            _ = trigger.new_condition.or_()
        if line.late:
            _ = trigger.new_condition.timer(timer=LATE)
        for thing in enough:
            _mine(trigger, person, thing, numbers[thing.id])


def say(scenario: Scenario, person: int, group: list[Line], numbers: dict[int, int], *, handed: bool) -> list[Trigger]:
    """Write the triggers of the lines of a group, and return them.

    With `handed` they are off, for the trigger that hands a camp over to start, and end a little later. Without it
    they watch from the start, and a late one is started when the first of the group is the person's.
    """
    there = group[0].things
    where = f"({int(there[0].x)}, {int(there[0].y)})"
    said = [new_trigger(scenario, f"joined: {line.text} {where}") for line in group]
    late = [trigger for trigger, line in zip(said, group, strict=True) if line.late]
    others = list[Trigger]()
    if late and not handed:
        watch = new_trigger(scenario, f"joining at {where}")
        _asks(watch, person, Line("", there, 1), numbers)
        for trigger in late:
            _ = watch.new_effect.activate_trigger(trigger_id=trigger.trigger_id)
        others.append(watch)
    for trigger, line in zip(said, group, strict=True):
        trigger.enabled = not (handed or line.late)
        _asks(trigger, person, line, numbers)
        _ = trigger.new_effect.display_instructions(
            source_player=person, display_time=SHOWN, instruction_panel_position=MIDDLE, message=line.text
        )
        for other in (*said, *others):
            if other is not trigger:
                _ = trigger.new_effect.deactivate_trigger(trigger_id=other.trigger_id)
    if handed:
        over = new_trigger(scenario, f"no more: {where}")
        over.enabled = False
        _ = over.new_condition.timer(timer=OVER)
        for trigger in said:
            _ = over.new_effect.deactivate_trigger(trigger_id=trigger.trigger_id)
        others.append(over)
    return [*said, *others]
