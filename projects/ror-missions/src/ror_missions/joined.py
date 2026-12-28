"""Says on the screen what has joined the person, when something of nobody becomes his.

The owner, 2026-12-28: "Never in normal chat, make it a notification - a message in the middle of the screen." It goes
on the middle panel, so that it does not replace an objective, a demand or the version, which all stand on the top one.
Only the line is written here: nobody is handed over by it.

A camp with a building that a trigger hands over says it once, started by that trigger (handover.py). All other men and
ships of nobody say it when they become the person's, by the game's own way or by a trigger. Those who stand together
are one group, and a group says one line, once: however many join later, it is not said again.

A line names no number, because some of a group may be lost before the person comes. It says more than one only while
he has two of them, which is why one group can have several triggers, of which the first that holds ends the others.

A condition that asks who has a dead object spoils its whole trigger, also where it stands in one branch of an OR (seen
on 2026-12-28). So an OR only looks at ground, one condition in each branch because a long list of pairs never came true
(tries.md), and whoever is counted has a trigger of his own that counts him into a
variable. So are those of a small camp. A large one says its line only when a building of it comes.

The panel shows one message, so a line waits until the one before it has stood its time: every line asks for a free
screen and takes it, and one trigger counts the seconds down.
"""

import math
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass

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
OVER = 120  # Seconds. After this a camp says nothing any more, so that nothing built later on its ground does.
SET, ADD, SUBTRACT = 1, 2, 3  # Operations on a variable.
EQUAL, AT_LEAST = 0, 4  # Comparisons of a variable.
TOUCHING = 10  # Tiles. Men who are no further apart are one group: the areas from which they are found touch.
VILLAGE = 3  # So many Houses without a Town Center are a village.
FEW = 3  # So many different things are named one by one.
FARM = (1.5, 1.5)  # Half its size. It blocks nothing, so the table of what blocks has none.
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
    name = object_name(thing.kind)
    size = (footprint(kind) or FARM) if name in BUILDINGS else None
    if size is None:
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


@dataclass
class _Group:
    """What the triggers of the lines of one group ask about."""

    there: tuple[Object, ...]
    numbers: dict[int, int]
    handed: bool  # A trigger hands a camp over and starts its lines.
    count: int = -1  # The variable that holds how many of the group have become the person's, when one is needed.


class Screen:
    """Writes the lines of a mission, which stand on one panel one after the other."""

    def __init__(self, scenario: Scenario, person: int, variable: Callable[[], int]) -> None:
        self._scenario: Scenario = scenario
        self._person: int = person
        self._variable: Callable[[], int] = variable
        self._taken: int | None = None  # The variable with the seconds for which the line on the screen still stands.

    def say(self, group: list[Line], numbers: dict[int, int], *, handed: bool) -> list[Trigger]:
        """Write the triggers of the lines of a group, and return those that are to be started.

        With `handed` all are off, for the trigger that hands a camp over, and end a little later. Without it they watch
        from the start, and a late one is started when the first of the group is the person's.
        """
        taken = self._screen()
        there = group[0].things
        about = _Group(there, numbers, handed)
        where = f"({int(there[0].x)}, {int(there[0].y)})"
        counted = not handed or len(there) <= FEW or any(1 < line.needs < len(there) for line in group)
        if counted and len(there) > 1:
            about.count = self._count(about, where)
        written = [self._write(line, about, where, taken) for line in group]
        late = [triggers[0] for triggers, line in zip(written, group, strict=True) if line.late]
        others = list[Trigger]()
        if late and not handed:
            watch = new_trigger(self._scenario, f"joining at {where}")
            _ = watch.new_condition.variable_value(quantity=1, variable=about.count, comparison=AT_LEAST)
            for trigger in late:
                _ = watch.new_effect.activate_trigger(trigger_id=trigger.trigger_id)
            others.append(watch)
        for triggers, line in zip(written, group, strict=True):
            triggers[0].enabled = not (handed or line.late)
        every = [each for triggers in written for each in triggers]
        for triggers in written:
            for other in (*every, *others):
                if other not in triggers:
                    _ = triggers[-1].new_effect.deactivate_trigger(trigger_id=other.trigger_id)
        if handed:
            over = new_trigger(self._scenario, f"no more: {where}")
            over.enabled = False
            _ = over.new_condition.timer(timer=OVER)
            for trigger in every:
                _ = over.new_effect.deactivate_trigger(trigger_id=trigger.trigger_id)
            others.append(over)
        # Those that begin a line: the trigger that shows it, or the one that looks and then starts that.
        return [*(triggers[0] for triggers in written), *others]

    def _write(self, line: Line, about: _Group, where: str, taken: int) -> list[Trigger]:
        """Write the trigger that shows a line, and before it one that looks, when any one of several is enough.

        The one that shows asks for a free screen. An OR cannot ask that too, so it has a trigger of its own.
        """
        looks = None
        if line.needs < len(line.things) and about.count < 0:
            looks = new_trigger(self._scenario, f"looks for: {line.text} {where}")
            built = (each for each in line.things if object_name(each.kind) in BUILDINGS)
            for place, thing in enumerate(built):
                if place:
                    _ = looks.new_condition.or_()
                _mine(looks, self._person, thing, about.numbers[thing.id])
        shows = new_trigger(self._scenario, f"joined: {line.text} {where}")
        _ = shows.new_condition.variable_value(quantity=0, variable=taken, comparison=EQUAL)
        if line.late:
            _ = shows.new_condition.timer(timer=LATE)
        if looks is not None:
            shows.enabled = False
            _ = looks.new_effect.activate_trigger(trigger_id=shows.trigger_id)
        elif line.needs < len(line.things):
            _ = shows.new_condition.variable_value(quantity=line.needs, variable=about.count, comparison=AT_LEAST)
        else:
            for thing in line.things:
                _mine(shows, self._person, thing, about.numbers[thing.id])
        _ = shows.new_effect.display_instructions(
            source_player=self._person, display_time=SHOWN, instruction_panel_position=MIDDLE, message=line.text
        )
        _ = shows.new_effect.change_variable(quantity=SHOWN, operation=SET, variable=taken)
        return [shows] if looks is None else [looks, shows]

    def _screen(self) -> int:
        """Give the variable of the screen, and write the trigger that counts its seconds down before the first line."""
        if self._taken is None:
            self._taken = self._variable()
            _ = self._scenario.trigger_manager.add_variable("Seconds that the line on the screen stands", self._taken)
            tick = new_trigger(self._scenario, "the screen is free again")
            tick.looping = True
            _ = tick.new_condition.timer(timer=1)
            _ = tick.new_condition.variable_value(quantity=1, variable=self._taken, comparison=AT_LEAST)
            _ = tick.new_effect.change_variable(quantity=1, operation=SUBTRACT, variable=self._taken)
        return self._taken

    def _count(self, about: _Group, where: str) -> int:
        """Write a trigger for each thing of a group that counts it, and return the variable."""
        count = self._variable()
        _ = self._scenario.trigger_manager.add_variable(f"Joined at {where}", count)
        for thing in about.there:
            trigger = new_trigger(self._scenario, f"counts for joined at {where}")
            _mine(trigger, self._person, thing, about.numbers[thing.id])
            _ = trigger.new_effect.change_variable(quantity=1, operation=ADD, variable=count)
        return count
