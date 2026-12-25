"""A small map that measures itself. Triggers count at a set time, and the numbers stand on the screen."""

from collections.abc import Sequence
from dataclasses import dataclass
from importlib.resources import files

from scenarios.library import Scenario, new_line, new_number, new_trigger
from scenarios.rome import Seat, for_rome, place

SET = 1  # Change Variable: put this number in it.
MOST = 10  # A count stops here.
LOOK_SECONDS = 2


@dataclass(frozen=True)
class Area:
    """A rectangle of tiles, with its edges."""

    x1: int
    y1: int
    x2: int
    y2: int


def around(x: int, y: int, reach: int) -> Area:
    return Area(x - reach, y - reach, x + reach, y + reach)


def script(name: str) -> str:
    return files("ror_missions").joinpath("scripts", f"{name}.per").read_text(encoding="utf-8")


class Board:
    """A flat map of grass with players on it."""

    def __init__(self, size: int, seats: Sequence[Seat], friends: Sequence[tuple[int, int]] = ()) -> None:
        self.scenario: Scenario = for_rome(size, seats, friends)
        self.whole: Area = Area(0, 0, size - 1, size - 1)

    def put(self, player: int, kind: int, *places: tuple[float, float]) -> list[int]:
        """Put one object on each place, and return their numbers."""
        return [place(self.scenario, player, kind, x + 0.5, y + 0.5) for x, y in places]

    def line(self, text: str) -> None:
        new_line(self.scenario, text)

    def count(self, name: str, seconds: int, player: int, kind: int, area: Area) -> None:
        """Count the objects of a player in an area once, at this time, into a variable with this name."""
        variable = new_number(self.scenario, name)
        opener = new_trigger(self.scenario, f"{name}: look")
        closer = new_trigger(self.scenario, f"{name}: stop looking")
        _ = opener.new_condition.timer(timer=seconds)
        _ = closer.new_condition.timer(timer=seconds + LOOK_SECONDS)
        for amount in range(1, MOST + 1):
            step = new_trigger(self.scenario, f"{name}: {amount}")
            step.enabled = False
            _ = step.new_condition.objects_in_area(
                quantity=amount,
                object_list=kind,
                source_player=player,
                area_x1=area.x1,
                area_y1=area.y1,
                area_x2=area.x2,
                area_y2=area.y2,
            )
            _ = step.new_effect.change_variable(quantity=amount, operation=SET, variable=variable)
            _ = opener.new_effect.activate_trigger(trigger_id=step.trigger_id)
            _ = closer.new_effect.deactivate_trigger(trigger_id=step.trigger_id)

    def send(self, seconds: int, player: int, kind: int, home: Area, goal: tuple[int, int]) -> None:
        """Send the soldiers of one kind that are in an area to a place, once. They fight on their way."""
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
        )

    def say(self, seconds: int, text: str) -> None:
        """Show a message at this time, for a minute."""
        speaker = new_trigger(self.scenario, f"At {seconds}: say")
        _ = speaker.new_condition.timer(timer=seconds)
        _ = speaker.new_effect.display_instructions(source_player=1, display_time=60, message=text)
