"""The place of one test on the large map: it puts things there, gives orders, and says what counts as good.

All times are seconds of the game, and all places count from the corner of the cell.
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field

from scenarios.library import FOREVER, Scenario, Trigger, new_trigger
from scenarios.rome import Spot, give_script, place

LOOK = 2  # Seconds that a count at one moment takes.
GOOD, FAILED, VOID, WAITING = "good", "FAILED", "not measured", "not measured yet"

type Step = Callable[[Trigger], object]
type Tile = tuple[int, int]
type Player = object  # A part of the test, or None for nobody.


@dataclass(frozen=True)
class Area:
    """A rectangle of tiles, with its edges."""

    x1: int
    y1: int
    x2: int
    y2: int

    def fields(self) -> dict[str, int]:
        return {"area_x1": self.x1, "area_y1": self.y1, "area_x2": self.x2, "area_y2": self.y2}


@dataclass(frozen=True)
class Window:
    """From one time to another."""

    opens: int
    closes: int


@dataclass
class _Verdict:
    """The triggers of one test that name its result. Whichever comes first switches the others off."""

    waiting: Trigger
    ends: list[Trigger] = field(default_factory=list)
    openers: list[Trigger] = field(default_factory=list)  # Those that switch an end on.
    last: int = 0


class Cell:
    """What the build function of a test works with."""

    def __init__(self, scenario: Scenario, title: str, corner: Area, seats: Mapping[object, int]) -> None:
        self.scenario: Scenario = scenario
        self._title: str = title
        self._corner: Area = corner
        self._seats: Mapping[object, int] = seats
        self._verdict: _Verdict = _Verdict(self._line(WAITING, shown=True))

    def number(self, player: Player) -> int:
        return 0 if player is None else self._seats[player]

    def tile(self, x: int, y: int) -> Tile:
        width, height = self._corner.x2 - self._corner.x1, self._corner.y2 - self._corner.y1
        if not (0 <= x <= width and 0 <= y <= height):
            raise ValueError(f"({x}, {y}) is outside of the cell of {self._title}.")
        return self._corner.x1 + x, self._corner.y1 + y

    def area(self, x1: int, y1: int, x2: int, y2: int) -> Area:
        return Area(*self.tile(x1, y1), *self.tile(x2, y2))

    def around(self, x: int, y: int, reach: int) -> Area:
        """Take the tiles near a place, as far as the cell goes."""
        middle, edge = self.tile(x, y), self._corner
        return Area(
            max(edge.x1, middle[0] - reach),
            max(edge.y1, middle[1] - reach),
            min(edge.x2, middle[0] + reach),
            min(edge.y2, middle[1] + reach),
        )

    @property
    def whole(self) -> Area:
        return self._corner

    @property
    def map(self) -> Area:
        last = self.scenario.map_manager.map_size - 1
        return Area(0, 0, last, last)

    def put(self, player: Player, kind: int, *places: Tile) -> list[int]:
        """Put one object on each tile, and return their numbers."""
        found: list[int] = []
        for x, y in places:
            tile = self.tile(x, y)
            found.append(place(self.scenario, self.number(player), kind, Spot(tile[0] + 0.5, tile[1] + 0.5)))
        return found

    def runs(self, player: Player, script: str) -> None:
        """Give a computer player his script here, because it names places, and only the cell knows where it lies."""
        name = self.scenario.player_manager.players[self.number(player)].tribe_name
        give_script(self.scenario, self.number(player), name or "", script)

    def ground(self, kind: int, area: Area) -> None:
        for y in range(area.y1, area.y2 + 1):
            for x in range(area.x1, area.x2 + 1):
                self.scenario.map_manager.terrain[y * self.scenario.map_manager.map_size + x].terrain_id = kind

    def at(self, seconds: int, what: str) -> Trigger:
        """Start a trigger that runs once, at this time. The test adds its effects."""
        trigger = new_trigger(self.scenario, f"{self._title}: {what}")
        _ = trigger.new_condition.timer(timer=seconds)
        return trigger

    def when(self, what: str, seen: Step) -> Trigger:
        """Start a trigger that runs once, when this comes true. The test adds its effects."""
        trigger = new_trigger(self.scenario, f"{self._title}: when {what}")
        _ = seen(trigger)
        return trigger

    def send(self, seconds: int, player: Player, who: Sequence[int], goal: Tile, *, fight: bool = True) -> None:
        """Send objects to a tile. Those who fight attack what they meet."""
        order = self.at(seconds, f"go to {goal}")
        x, y = self.tile(*goal)
        effect = order.new_effect.attack_move if fight else order.new_effect.task_object
        _ = effect(source_player=self.number(player), selected_object_ids=list(who), location_x=x, location_y=y)

    # What counts as good

    def needs(self, what: str, when: Window, seen: Step) -> None:
        """Without this the test says nothing: something came before the question that we did not want."""
        self._expect(VOID, what, when, seen)

    def must(self, what: str, when: Window, seen: Step) -> None:
        """Demand that this comes true at some moment of the window."""
        self._expect(FAILED, what, when, seen)

    def never(self, what: str, when: Window, seen: Step) -> None:
        """Demand that this does not come true at any moment of the window."""
        self._forbid(FAILED, what, when, seen)

    def spoils(self, what: str, when: Window, seen: Step) -> None:
        """When this comes true, the test says nothing."""
        self._forbid(VOID, what, when, seen)

    def exactly(self, what: str, seconds: int, amount: int, counted: Callable[[int], Step]) -> None:
        """Count once."""
        when = Window(seconds, seconds + LOOK)
        if amount:
            self.must(what, when, counted(amount))
        self.never(what, when, counted(amount + 1))

    def note(self, what: str, when: Window, seen: Step) -> None:
        """Show a line of its own when this comes true. It does not touch the result."""
        line = self._line(what, shown=False)
        look = new_trigger(self.scenario, f"{self._title}: note {what}")
        look.enabled = False
        _ = seen(look)
        _ = look.new_effect.activate_trigger(trigger_id=line.trigger_id)
        _ = self._watch(look, when)

    def finish(self) -> int:
        """Add the good end. Return when the test is over."""
        verdict = self._verdict
        if not verdict.ends:
            raise ValueError(f"{self._title} says nothing about what is good.")
        end = self._end(GOOD, "")
        _ = end.new_condition.timer(timer=verdict.last + LOOK)
        for one in verdict.ends:
            for other in verdict.ends:
                if one is not other:
                    _ = one.new_effect.deactivate_trigger(trigger_id=other.trigger_id)
            for opener in verdict.openers:
                _ = one.new_effect.deactivate_trigger(trigger_id=opener.trigger_id)
        return verdict.last + LOOK

    def _line(self, result: str, *, shown: bool) -> Trigger:
        text = f"{self._title}: {result}"
        line = new_trigger(self.scenario, text)
        line.description = line.short_description = text
        line.display_on_screen = line.display_as_objective = True
        line.enabled = shown
        _ = line.new_condition.timer(timer=FOREVER)  # Without a condition it would be done at once.
        return line

    def _end(self, result: str, what: str) -> Trigger:
        """Make a trigger that shows a result in place of the line that waits."""
        text = f"{result}, {what}" if what else result
        line = self._line(text, shown=False)
        end = new_trigger(self.scenario, f"{self._title}: end, {text}")
        _ = end.new_effect.deactivate_trigger(trigger_id=self._verdict.waiting.trigger_id)
        _ = end.new_effect.activate_trigger(trigger_id=line.trigger_id)
        self._verdict.ends.append(end)
        return end

    def _forbid(self, result: str, what: str, when: Window, seen: Step) -> None:
        end = self._end(result, what)
        end.enabled = False
        _ = seen(end)
        self._verdict.openers.append(self._watch(end, when))

    def _expect(self, otherwise: str, what: str, when: Window, seen: Step) -> None:
        end = self._end(otherwise, what)
        _ = end.new_condition.timer(timer=when.closes)
        look = new_trigger(self.scenario, f"{self._title}: see {what}")
        look.enabled = False
        _ = seen(look)
        _ = look.new_effect.deactivate_trigger(trigger_id=end.trigger_id)
        _ = self._watch(look, when)

    def _watch(self, look: Trigger, when: Window) -> Trigger:
        """Let a trigger look only in the window. Return the one that opens it."""
        if not when.opens < when.closes:
            raise ValueError(f"{self._title}: a window from {when.opens} to {when.closes} is never open.")
        opener = self.at(when.opens, "look")
        _ = opener.new_effect.activate_trigger(trigger_id=look.trigger_id)
        closer = self.at(when.closes, "stop looking")
        _ = closer.new_effect.deactivate_trigger(trigger_id=look.trigger_id)
        self._verdict.last = max(self._verdict.last, when.closes)
        return opener
