"""Lets you see the Wonder of an enemy and the ground around it, from its foundation on.

The owner, 2026-12-29: "you also need to give us vision of the building wonder". A Map Revealer is made for you, and
taken away when the Wonder is gone. A Wonder that stands from the start gets it there. So does one that a script builds
at a set place, from the moment the script says that it is begun: at version 982 no condition showed the foundation of
Nineveh. Where a script builds its Wonder wherever it finds room, no trigger knows the place, so triggers search the map
for it: first the large squares, then the small ones of the square in which it is.

Two Wonders can be near each other, and the revealers of both are yours. So whatever takes those of one away then has
those of every other one made again.

Nobody gets sight of your Wonder. Ships go for what their owner has seen (seeing.py), so it would change his attacks.
"""

from collections.abc import Callable
from dataclasses import dataclass
from itertools import permutations, product

from ror_missions.allowed import WONDER
from ror_missions.conversion import switched
from ror_missions.goals import label, you
from ror_missions.names import object_name
from ror_missions.originals import Original, Player
from ror_missions.seeing import REVEALER
from ror_missions.settings import all_settings
from ror_missions.signals import keep_begun, unused_variable
from scenarios.library import Scenario, Trigger, new_trigger

BLOCK, CELL = 40, 10  # Tiles of a side of the squares that are searched.
OFFSETS = (-6, 0, 6)  # Of the revealers around the middle. Each sees 4 tiles, and a Wonder may lie at an edge.
SETTLED = 2  # Seconds, as for all that a trigger does at the start.
FOUNDATION, FINISHED = 0, 2  # The states of a building that still goes up, and of one that stands.
EQUAL = 0  # How a variable is compared.

type Area = tuple[int, int, int, int]  # From x and y, to x and y.
type Ask = Callable[[Trigger], None]  # Puts conditions on a trigger.


@dataclass(frozen=True)
class Sight:
    """The sight of the Wonder of one opponent."""

    again: Trigger  # Makes the revealers anew, when his Wonder still stands.
    removals: list[Trigger]  # Each takes revealers away.


def _spots(original: Original, middle: tuple[int, int]) -> list[tuple[int, int]]:
    """Give the places of the revealers around a place, all on the map."""
    xs, ys = (
        sorted({min(max(at + offset, 0), size - 1) for offset in OFFSETS})
        for at, size in zip(middle, (original.width, original.height), strict=True)
    )
    return list(product(xs, ys))


def _squares(area: Area, side: int) -> list[Area]:
    x1, y1, x2, y2 = area
    return [
        (x, y, min(x + side - 1, x2), min(y + side - 1, y2))
        for x, y in product(range(x1, x2 + 1, side), range(y1, y2 + 1, side))
    ]


def _make(trigger: Trigger, person: int, spots: list[tuple[int, int]]) -> None:
    for x, y in spots:
        _ = trigger.new_effect.create_object(
            object_list_unit_id=REVEALER, source_player=person, location_x=x, location_y=y
        )


def _take(trigger: Trigger, person: int, spots: list[tuple[int, int]]) -> None:
    xs, ys = [x for x, _ in spots], [y for _, y in spots]
    _ = trigger.new_effect.remove_object(
        object_list_unit_id=REVEALER,
        source_player=person,
        area_x1=min(xs),
        area_y1=min(ys),
        area_x2=max(xs),
        area_y2=max(ys),
    )


def _disabled(scenario: Scenario, name: str) -> Trigger:
    trigger = new_trigger(scenario, name)
    trigger.enabled = False
    return trigger


def _stands(trigger: Trigger, number: int, area: Area, *, gone: bool = False, after: int = 0) -> None:
    """Ask whether a Wonder of his is in the area, going up or finished, or whether none is.

    `after` seconds of the game must have passed, too.
    """
    (wonder,) = switched((WONDER,), "buildings")
    x1, y1, x2, y2 = area
    for place, state in enumerate((FOUNDATION, FINISHED)):
        if place and not gone:  # One of the two is enough, and each side of an `or` needs all that goes with it.
            _ = trigger.new_condition.or_()
        if after and (not place or not gone):
            _ = trigger.new_condition.timer(timer=after)
        _ = trigger.new_condition.objects_in_area(
            quantity=1,
            object_list=wonder,
            source_player=number,
            object_state=state,
            area_x1=x1,
            area_y1=y1,
            area_x2=x2,
            area_y2=y2,
            inverted=int(gone),
        )


def _watch(scenario: Scenario, original: Original, person: int, player: Player) -> Sight:
    """Return the sight of a Wonder that a script builds wherever it finds room, which the map is searched for."""
    starts, removals = list[Trigger](), list[Trigger]()
    for block in _squares((0, 0, original.width - 1, original.height - 1), BLOCK):
        looks = new_trigger(scenario, f"sight of {label(player)}: in the square at {block[0]}, {block[1]}?")
        _stands(looks, player.number, block)
        starts.append(looks)
        for cell in _squares(block, CELL):
            found = _disabled(scenario, f"sight of {label(player)}: at {cell[0]}, {cell[1]}")
            gone = _disabled(scenario, f"sight of {label(player)}: gone from {cell[0]}, {cell[1]}")
            _stands(found, player.number, cell)
            _stands(gone, player.number, cell, gone=True)
            spots = _spots(original, (cell[0] + CELL // 2, cell[1] + CELL // 2))
            _make(found, person, spots)
            _take(gone, person, spots)
            removals.append(gone)
            _ = found.new_effect.activate_trigger(trigger_id=gone.trigger_id)
            _ = looks.new_effect.activate_trigger(trigger_id=found.trigger_id)
            _ = gone.new_effect.activate_trigger(trigger_id=looks.trigger_id)
    return Sight(_again(scenario, player, starts), removals)


def _placed(player: Player) -> list[tuple[int, int]]:
    """Give where his Wonder stands from the start."""
    return [(int(each.x), int(each.y)) for each in player.objects if object_name(each.kind) == WONDER]


def _set_at(
    scenario: Scenario, original: Original, player: Player, place: tuple[int, int], asks: tuple[Ask, Ask]
) -> tuple[Trigger, Trigger]:
    """Return the triggers that make the revealers at a known place, and take them away again.

    `asks` puts the conditions for "it is there" and for "it is gone" on them.
    """
    person = you(original).number
    sees = new_trigger(scenario, f"sight of {label(player)} at {place[0]}, {place[1]}")
    gone = _disabled(scenario, f"sight of {label(player)}: gone from {place[0]}, {place[1]}")
    there, away = asks
    there(sees)
    away(gone)
    _make(sees, person, _spots(original, place))
    _take(gone, person, _spots(original, place))
    _ = sees.new_effect.activate_trigger(trigger_id=gone.trigger_id)
    _ = gone.new_effect.activate_trigger(trigger_id=sees.trigger_id)
    return sees, gone


def _standing(original: Original, player: Player) -> tuple[Ask, Ask]:
    """Ask the map whether a Wonder of his is anywhere."""
    whole = (0, 0, original.width - 1, original.height - 1)
    return (
        lambda trigger: _stands(trigger, player.number, whole, after=SETTLED),
        lambda trigger: _stands(trigger, player.number, whole, gone=True),
    )


def _told(scenario: Scenario, player: Player) -> tuple[Ask, Ask]:
    """Ask what his script has said of the Wonder that it builds."""
    variable = unused_variable(scenario)
    _ = scenario.trigger_manager.add_variable(f"Wonder of player {player.number} ordered", variable)
    keep_begun(scenario, player.number, variable)

    def says(value: int) -> Ask:
        def ask(trigger: Trigger) -> None:
            _ = trigger.new_condition.variable_value(quantity=value, variable=variable, comparison=EQUAL)

        return ask

    return says(1), says(0)


def _again(scenario: Scenario, player: Player, starts: list[Trigger]) -> Trigger:
    again = _disabled(scenario, f"sight of {label(player)}: set again")
    for start in starts:
        _ = again.new_effect.activate_trigger(trigger_id=start.trigger_id)
    return again


def see_wonder(scenario: Scenario, original: Original, mission: str, player: Player) -> Sight | None:
    """Show you his Wonder from the moment its foundation lies there, until it is gone."""
    person = you(original).number
    if player.number == person:
        return None
    town = all_settings().get(mission, {}).get(str(player.number), {}).get("town", {})
    made = [_set_at(scenario, original, player, place, _standing(original, player)) for place in _placed(player)]
    if monument := town.get("monument"):
        place = (monument["x"], monument["y"])
        made.append(_set_at(scenario, original, player, place, _told(scenario, player)))
    if made:
        return Sight(_again(scenario, player, [sees for sees, _ in made]), [gone for _, gone in made])
    return _watch(scenario, original, person, player) if "wonder" in town else None


def set_again(sights: list[Sight]) -> None:
    """After each removal of one, have every other one made again."""
    for one, other in permutations(sights, 2):
        for removal in one.removals:
            _ = removal.new_effect.activate_trigger(trigger_id=other.again.trigger_id)
