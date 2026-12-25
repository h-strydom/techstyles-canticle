"""A small map that measures itself. Triggers count at a set time, and the numbers stand on the screen."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from importlib.resources import files

from scenarios.library import Scenario, Trigger, new_line, new_trigger
from scenarios.rome import Seat, Spot, for_rome, place

# Return of Rome shows no variable of a trigger in a text, but it showed this resource of a player. So each player has
# one number, which holds up to five readings, one digit each: 1, then the readings, then a last digit that is not ours,
# because the game may count captured things in the same resource.
SHOWN = "Relics Captured"
RESOURCE = 7
PLACES = (100_000, 10_000, 1_000, 100, 10)  # What a reading of 1 adds, for the first to the fifth.
SET, ADD, SUBTRACT = 1, 2, 3
NOT_MEASURED = 9
START = 1_999_990  # Every reading begins as "not measured".
MOST = 8  # A count stops here.
LOOK_SECONDS = 2


@dataclass(frozen=True)
class Area:
    """A rectangle of tiles, with its edges."""

    x1: int
    y1: int
    x2: int
    y2: int


@dataclass(frozen=True)
class Way:
    """From everywhere in an area to one tile."""

    start: Area
    goal: tuple[int, int]


def around(x: int, y: int, reach: int) -> Area:
    return Area(x - reach, y - reach, x + reach, y + reach)


def script(name: str) -> str:
    return files("ror_missions").joinpath("scripts", f"{name}.per").read_text(encoding="utf-8")


class Board:
    """A flat map of grass with players on it."""

    def __init__(self, size: int, seats: Sequence[Seat], friends: Sequence[tuple[int, int]] = ()) -> None:
        self.scenario: Scenario = for_rome(size, seats, friends)
        self.whole: Area = Area(0, 0, size - 1, size - 1)
        self.readings: dict[int, tuple[str, ...]] = {}

    def put(self, player: int, kind: int, *places: tuple[float, float]) -> list[int]:
        """Put one object on each place, and return their numbers."""
        return [place(self.scenario, player, kind, Spot(x + 0.5, y + 0.5)) for x, y in places]

    def show(self, player: int, *names: str) -> None:
        """Show the number of a player on the screen. The names say what its readings are, in their order."""
        if len(names) > len(PLACES):
            raise ValueError(f"A number holds {len(PLACES)} readings, and not {len(names)}.")
        self.readings[player] = names
        start = new_trigger(self.scenario, f"Number of player {player}: nothing measured")
        _ = start.new_condition.timer(timer=1)
        _ = start.new_effect.modify_resource(quantity=START, tribute_list=RESOURCE, source_player=player, operation=SET)
        new_line(self.scenario, f"<{SHOWN}, {player}> = 1, {', '.join(names)}, 0")

    def reading(self, name: str, opens: int, closes: int | None, steps: Sequence[Callable[[Trigger], object]]) -> None:
        """Measure from one time to another. It is 9 before, and each step adds 1 when its condition comes true."""
        player, digit = next((player, names.index(name)) for player, names in self.readings.items() if name in names)
        value = PLACES[digit]

        def change(trigger: Trigger, quantity: int, operation: int) -> None:
            _ = trigger.new_effect.modify_resource(
                quantity=quantity, tribute_list=RESOURCE, source_player=player, operation=operation
            )

        opener = new_trigger(self.scenario, f"{name}: look")
        _ = opener.new_condition.timer(timer=opens)
        change(opener, NOT_MEASURED * value, SUBTRACT)
        added = [new_trigger(self.scenario, f"{name}: {number}") for number in range(1, len(steps) + 1)]
        for trigger, condition in zip(added, steps, strict=True):
            trigger.enabled = False
            _ = condition(trigger)
            change(trigger, value, ADD)
            _ = opener.new_effect.activate_trigger(trigger_id=trigger.trigger_id)
        if closes is not None:
            closer = new_trigger(self.scenario, f"{name}: stop looking")
            _ = closer.new_condition.timer(timer=closes)
            for trigger in added:
                _ = closer.new_effect.deactivate_trigger(trigger_id=trigger.trigger_id)

    def count(self, name: str, seconds: int, player: int, kind: int, area: Area) -> None:
        """Count the objects of a player in an area once, at this time."""

        def at_least(amount: int) -> Callable[[Trigger], object]:
            return lambda trigger: trigger.new_condition.objects_in_area(
                quantity=amount,
                object_list=kind,
                source_player=player,
                area_x1=area.x1,
                area_y1=area.y1,
                area_x2=area.x2,
                area_y2=area.y2,
            )

        self.reading(name, seconds, seconds + LOOK_SECONDS, [at_least(amount) for amount in range(1, MOST + 1)])

    def send(self, seconds: int, player: int, kind: int, way: Way, most: int | None = None) -> None:
        """Send soldiers of one kind on their way, once: all, or at most a number. They fight on the way."""
        home, goal = way.start, way.goal
        order = new_trigger(self.scenario, f"At {seconds}: go to {goal}")
        _ = order.new_condition.timer(timer=seconds)
        _ = order.new_effect.attack_move(
            object_list_unit_id=kind,
            source_player=player,
            area_x1=home.x1,
            area_y1=home.y1,
            area_x2=home.x2,
            area_y2=home.y2,
            location_x=goal[0],
            location_y=goal[1],
            max_units_affected=most,
        )

    def say(self, seconds: int, text: str) -> None:
        """Show a message at this time, for a minute."""
        speaker = new_trigger(self.scenario, f"At {seconds}: say")
        _ = speaker.new_condition.timer(timer=seconds)
        _ = speaker.new_effect.display_instructions(source_player=1, display_time=60, message=text)
