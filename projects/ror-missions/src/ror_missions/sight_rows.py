"""One map of rows, each with one ally of you and one way to hold him (sight_ways.py).

In the west of a row are his House and a man who walks, which you see only by his sight. Far from them a man of yours
stands beside one of his, to show whether they fight.
"""

from collections.abc import Callable
from dataclasses import dataclass

from ror_missions.our_scripts import script
from scenarios.library import FOREVER, Scenario, Trigger, new_trigger
from scenarios.rome import COLOURS, Seat, Spot, for_rome, lay, place, set_stance

ALLY, NEUTRAL = 0, 1
STONE_AGE, BRONZE_AGE, IRON_AGE = 0, 2, 3
CLUBMAN, HOUSE, TOWN_CENTER = 281, 70, 109
DEEP_WATER, GRASS = 22, 0
NO_ATTACK = 3  # A stance of a unit.
SIZE = 168
FIRST_ROW, APART = 14, 22  # Tiles. Far enough that nothing of one row sees another.
HOUSE_AT, MEETING = 16, 90  # Tiles from the west. A man sees 4 tiles.
STEP = 6  # Seconds that the walking man has for one way of his walk.
SEEN_BY = 30  # Seconds: when the lines say how he counts.

type Doing = Callable[[Scenario, int, int], None]  # With your number and his.


@dataclass(frozen=True)
class Way:
    name: str
    what: str
    yours: int = ALLY  # How you see him, in the file.
    his: int = ALLY  # How he sees you, in the file.
    does: Doing | None = None
    calm: bool = False  # Neither man of the meeting attacks.
    victory: bool = False  # His "allied victory" in the file.
    age: int = STONE_AGE


@dataclass(frozen=True)
class RowMap:
    name: str
    ways: tuple[Way, ...]
    your_age: int = STONE_AGE


def row_of(number: int) -> int:
    """Give the height of the row of a player. The first ally is player 2."""
    return FIRST_ROW + APART * (number - 2)


def _walk(scenario: Scenario, number: int, man: int, row: int) -> None:
    """Send him to and fro for ever."""
    for start, x in ((1, HOUSE_AT + 5), (1 + STEP, HOUSE_AT - 5)):
        go = new_trigger(scenario, f"player {number} walks to {x}")
        go.looping, go.enabled = True, False
        _ = go.new_condition.timer(timer=2 * STEP)
        _ = go.new_effect.task_object(source_player=number, selected_object_ids=[man], location_x=x, location_y=row + 4)
        begin = new_trigger(scenario, f"player {number} starts to {x}")
        _ = begin.new_condition.timer(timer=start)
        _ = begin.new_effect.activate_trigger(trigger_id=go.trigger_id)


def _line(scenario: Scenario, text: str, *, shown: bool) -> Trigger:
    line = new_trigger(scenario, text)
    line.description = line.short_description = text
    line.display_on_screen = line.display_as_objective = True
    line.enabled = shown
    _ = line.new_condition.timer(timer=FOREVER)
    return line


def _fight(scenario: Scenario, way: Way, number: int) -> None:
    row = row_of(number)
    look = new_trigger(scenario, f"{way.name}: a man of the meeting fell")
    _ = look.new_condition.timer(timer=3)
    for count, owner in enumerate((1, number)):
        if count:
            _ = look.new_condition.or_()
        _ = look.new_condition.objects_in_area(
            quantity=1,
            object_list=CLUBMAN,
            source_player=owner,
            area_x1=MEETING - 6,
            area_y1=row - 6,
            area_x2=MEETING + 8,
            area_y2=row + 6,
            inverted=1,
        )
    said = _line(scenario, f"{way.name}: THEY FIGHT", shown=False)
    _ = look.new_effect.activate_trigger(trigger_id=said.trigger_id)


def _counting(scenario: Scenario, way: Way, number: int) -> None:
    counts = new_trigger(scenario, f"{way.name}: how you see him")
    _ = counts.new_condition.timer(timer=SEEN_BY)
    _ = counts.new_condition.diplomacy_state(quantity=ALLY, source_player=1, target_player=number)
    said = _line(scenario, f"{way.name}: counts as your ally", shown=False)
    _ = counts.new_effect.activate_trigger(trigger_id=said.trigger_id)


def _row(scenario: Scenario, way: Way, number: int) -> None:
    row = row_of(number)
    set_stance(scenario, 1, number, way.yours)
    set_stance(scenario, number, 1, way.his)
    scenario.player_manager.players[number].allied_victory = way.victory
    _ = place(scenario, number, HOUSE, Spot(HOUSE_AT, row))
    _walk(scenario, number, place(scenario, number, CLUBMAN, Spot(HOUSE_AT - 4.5, row + 4.5)), row)
    mine = place(scenario, 1, CLUBMAN, Spot(MEETING + 0.5, row + 0.5))
    his = place(scenario, number, CLUBMAN, Spot(MEETING + 2.5, row + 0.5))
    if way.calm:
        calm = new_trigger(scenario, f"{way.name}: no man attacks")
        for owner, man in ((1, mine), (number, his)):
            _ = calm.new_effect.change_object_stance(
                source_player=owner, selected_object_ids=[man], attack_stance=NO_ATTACK
            )
    if way.does:
        way.does(scenario, 1, number)
    _ = _line(scenario, f"{way.name} ({COLOURS[number - 1]}): {way.what}", shown=True)
    _fight(scenario, way, number)
    _counting(scenario, way, number)


def built(rows: RowMap) -> Scenario:
    """Make the map. Alliances are locked, as in the missions, and nothing of it is revealed."""
    still = script("still")
    seats = [
        Seat("Person", "YAMATO-CIV", human=True, age=rows.your_age),
        *(Seat(way.name, "ASSYRIAN-CIV", script=still, age=way.age) for way in rows.ways),
    ]
    scenario = for_rome(SIZE, seats)
    ground = [DEEP_WATER] * SIZE**2
    numbers = range(2, len(rows.ways) + 2)
    for number in numbers:
        row = row_of(number)
        for x1, x2 in ((HOUSE_AT - 7, HOUSE_AT + 7), (MEETING - 5, MEETING + 7), (SIZE - 16, SIZE - 8)):
            for y in range(row - 5, row + 7):
                ground[y * SIZE + x1 : y * SIZE + x2 + 1] = [GRASS] * (x2 - x1 + 1)
    lay(scenario, ground, [1] * SIZE**2)
    for one in numbers:
        for other in numbers:
            if one != other:
                set_stance(scenario, one, other, NEUTRAL)
    _ = place(scenario, 1, TOWN_CENTER, Spot(SIZE - 12, row_of(2)))
    for number, way in enumerate(rows.ways, start=2):
        _row(scenario, way, number)
    scenario.option_manager.lock_teams = True
    return scenario
