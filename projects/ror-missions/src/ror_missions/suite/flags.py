"""Tests whether the game heeds the flag "inverted" of a condition, one kind of condition in each.

Seen on 2026-12-28: "own fewer objects" does not heed it (F-0050). Each test asks in both ways. While the thing is not
so, the flag must hold, and once it is so it must not. A flag that the game does not heed fails the first. The test of
"own fewer" has to fail: it shows that the map can.
"""

from collections.abc import Callable

from ror_missions.changes import ALLY
from ror_missions.opposite import turn_around
from ror_missions.sources import ON_LEVEL, ask_level
from ror_missions.suite.cell import Area, Cell, Step, Window
from ror_missions.suite.entry import FOE, PERSON, Entry, ours
from ror_missions.suite.players import VILLAGE
from ror_missions.suite.seen import any_of, both
from scenarios.library import Trigger

CLUBMAN, HOUSE, FLAG, VILLAGER = 281, 70, 600, 83
FOUNDATION = 0  # The state of a building that is not finished.
GOLD, SET, ADD, LESS, AT_LEAST = 3, 1, 2, 1, 4
VARIABLE = 200  # This one and the next belong to these tests.
CHANGE = 30  # The second in which the thing becomes so.

PAYEE = ours("Payee")
ONE, OTHER = ours("One"), ours("Other")
RAZED, REBUILDER = ours("Razed"), ours("Rebuilder", wood=500)


def _flagged(plain: Step) -> Step:
    def step(trigger: Trigger) -> None:
        _ = plain(trigger)
        trigger.conditions[-1].inverted = 1

    return step


def _both_ways(cell: Cell, plain: Step) -> None:
    cell.spoils("it was so before its time", Window(2, CHANGE - 2), plain)
    cell.must("the flag holds while it is not so", Window(5, CHANGE - 5), _flagged(plain))
    cell.needs("it becomes so", Window(CHANGE + 5, 80), plain)
    cell.never("the flag holds though it is so", Window(60, 80), _flagged(plain))


def in_area(cell: Cell) -> None:
    area: Area = cell.area(12, 2, 18, 8)
    person = cell.number(PERSON)
    _ = cell.put(PERSON, CLUBMAN, (3, 5))
    come = cell.at(CHANGE, "a soldier comes")
    x, y = cell.tile(15, 5)
    _ = come.new_effect.create_object(source_player=person, object_list_unit_id=CLUBMAN, location_x=x, location_y=y)
    _both_ways(
        cell,
        lambda trigger: trigger.new_condition.objects_in_area(
            quantity=1, object_list=CLUBMAN, source_player=person, **area.fields()
        ),
    )


def destroyed_thing(cell: Cell) -> None:
    house = cell.put(PERSON, HOUSE, (5, 5))
    end = cell.at(CHANGE, "the house falls")
    _ = end.new_effect.kill_object(selected_object_ids=house)
    _both_ways(cell, lambda trigger: trigger.new_condition.destroy_object(unit_object=house[0]))


def captured(cell: Cell) -> None:
    person, foe = cell.number(PERSON), cell.number(FOE)
    house = cell.put(PERSON, HOUSE, (5, 5))
    give = cell.at(CHANGE, "the house changes hands")
    _ = give.new_effect.change_ownership(source_player=person, target_player=foe, selected_object_ids=house)
    _both_ways(cell, lambda trigger: trigger.new_condition.capture_object(unit_object=house[0], source_player=foe))


def one_of_two_dead(cell: Cell) -> None:
    """Seen on 2026-12-28: a condition that asks who has a dead object spoils its whole trigger (F-0051)."""
    person = cell.number(PERSON)
    dead, alive = cell.put(PERSON, HOUSE, (4, 5), (12, 5))
    end = cell.at(10, "the first house falls")
    _ = end.new_effect.kill_object(selected_object_ids=[dead])

    def has(thing: int) -> Step:
        return lambda trigger: trigger.new_condition.capture_object(unit_object=thing, source_player=person)

    _ = cell.scenario.trigger_manager.add_variable("houses counted", VARIABLE + 2)
    for thing in (dead, alive):
        counts = cell.at(20, f"the house {thing} is counted")
        _ = has(thing)(counts)
        _ = counts.new_effect.change_variable(quantity=1, operation=ADD, variable=VARIABLE + 2)

    def counted(trigger: Trigger) -> None:
        _ = trigger.new_condition.variable_value(quantity=1, variable=VARIABLE + 2, comparison=AT_LEAST)

    cell.needs("the house that stands is yours", Window(12, 30), has(alive))
    cell.never("either of the two is yours, though one is dead", Window(20, 80), any_of([has(dead), has(alive)]))
    cell.must("a trigger for each counts the one that stands", Window(20, 80), counted)


def stock(cell: Cell) -> None:
    payee = cell.number(PAYEE)
    _ = cell.put(PAYEE, HOUSE, (5, 5))
    pay = cell.at(CHANGE, "gold comes")
    _ = pay.new_effect.modify_resource(quantity=500, tribute_list=GOLD, source_player=payee, operation=ADD)
    _both_ways(
        cell,
        lambda trigger: trigger.new_condition.accumulate_attribute(quantity=500, attribute=GOLD, source_player=payee),
    )


def _variable(cell: Cell, number: int) -> Callable[[int], Step]:
    """Make a variable that becomes 5, and give the conditions that compare it with 5."""
    _ = cell.scenario.trigger_manager.add_variable(f"flag test {number}", number)
    put = cell.at(CHANGE, "the variable is 5")
    _ = put.new_effect.change_variable(quantity=5, operation=SET, variable=number)
    return lambda how: lambda trigger: trigger.new_condition.variable_value(quantity=5, variable=number, comparison=how)


def variable(cell: Cell) -> None:
    _both_ways(cell, _variable(cell, VARIABLE)(AT_LEAST))


def variable_less(cell: Cell) -> None:
    """The way without the flag: the comparison "less"."""
    less = _variable(cell, VARIABLE + 1)(LESS)
    cell.must("less than 5 holds at first", Window(5, CHANGE - 5), less)
    cell.never("less than 5 holds though it is 5", Window(60, 80), less)


def brought_to_area(cell: Cell) -> None:
    area: Area = cell.area(14, 3, 18, 7)
    man = cell.put(PERSON, CLUBMAN, (3, 5))
    cell.send(CHANGE, PERSON, man, (16, 5), fight=False)
    _both_ways(cell, lambda trigger: trigger.new_condition.bring_object_to_area(unit_object=man[0], **area.fields()))


def brought_to_object(cell: Cell) -> None:
    (flag,) = cell.put(None, FLAG, (16, 5))
    man = cell.put(PERSON, CLUBMAN, (3, 5))
    cell.send(CHANGE, PERSON, man, (16, 5), fight=False)
    _both_ways(cell, lambda trigger: trigger.new_condition.bring_object_to_object(unit_object=man[0], next_object=flag))


def stance(cell: Cell) -> None:
    one, other = cell.number(ONE), cell.number(OTHER)
    _ = cell.put(ONE, HOUSE, (4, 5))
    _ = cell.put(OTHER, HOUSE, (16, 5))
    friends = cell.at(CHANGE, "they become allies")
    _ = friends.new_effect.change_diplomacy(diplomacy=ALLY, source_player=one, target_player=other)
    _both_ways(
        cell,
        lambda trigger: trigger.new_condition.diplomacy_state(quantity=ALLY, source_player=one, target_player=other),
    )


def fewer(cell: Cell) -> None:
    """The one that has to fail."""
    owner = cell.number(RAZED)
    house = cell.put(RAZED, HOUSE, (5, 5))
    _ = cell.put(RAZED, CLUBMAN, (12, 5))
    end = cell.at(CHANGE, "the house falls")
    _ = end.new_effect.kill_object(selected_object_ids=house)
    _both_ways(
        cell,
        lambda trigger: trigger.new_condition.own_fewer_objects(quantity=0, object_list=HOUSE, source_player=owner),
    )


def one_again(cell: Cell) -> None:
    """What the missions say in place of the flag: "own objects, 1". A villager builds the lost Barracks again."""
    owner, barracks = cell.number(REBUILDER), VILLAGE["Barracks"]
    first = cell.put(REBUILDER, barracks, (4, 5))
    builder = cell.put(REBUILDER, VILLAGER, (12, 5))
    end = cell.at(10, "the barracks fall")
    _ = end.new_effect.kill_object(selected_object_ids=first)
    x, y = cell.tile(16, 5)
    order = cell.at(20, "build")
    _ = order.new_effect.build_object(
        source_player=owner, selected_object_ids=builder, building_list=barracks, location_x=x, location_y=y
    )

    def again(trigger: Trigger) -> None:
        _ = trigger.new_condition.own_fewer_objects(quantity=0, object_list=barracks, source_player=owner)
        turn_around(trigger, len(trigger.conditions) - 1)

    def begun(trigger: Trigger) -> None:
        _ = trigger.new_condition.objects_in_area(
            quantity=1, object_list=barracks, source_player=owner, object_state=FOUNDATION, **cell.whole.fields()
        )

    cell.needs("he has one at first", Window(2, 8), again)
    cell.never("it holds though none stands", Window(13, 19), again)
    cell.needs("the building begins", Window(22, 40), begun)
    cell.never("it holds for a foundation", Window(22, 34), again)
    cell.must("it holds for the rebuilt one", Window(38, 150), again)


def difficulty(cell: Cell) -> None:
    """Each level, with and without the flag: one of the two holds, and never both."""
    for number, _ in ON_LEVEL["hard"][0]:

        def plain(trigger: Trigger, number: int = number) -> None:
            ask_level(trigger, ((number, 0),))

        def flagged(trigger: Trigger, number: int = number) -> None:
            ask_level(trigger, ((number, 1),))

        cell.must(f"level {number} is so or is not", Window(5, 20), any_of([plain, flagged]))
        cell.never(f"level {number} is so and is not", Window(5, 20), both(plain, flagged))


def _entry(name: str, build: Callable[[Cell], None], *others: object, claim: str = "", broken: bool = False) -> Entry:
    parts = (PERSON, *(part for part in (FOE, PAYEE, ONE, OTHER, RAZED, REBUILDER) if part in others))
    said = claim or f"the flag inverted works on {name}"
    return Entry(f"flag: {name}", said, (20, 10), parts, build, broken=broken)


FLAGS = (
    _entry("objects in area", in_area),
    _entry("destroy object", destroyed_thing),
    _entry("capture object", captured, FOE),
    _entry("one of two is dead", one_of_two_dead, claim="a condition on a dead object spoils the whole trigger"),
    _entry("accumulate attribute", stock, PAYEE),
    _entry("variable value", variable),
    _entry("variable less, without the flag", variable_less, claim="a variable can be asked whether it is less"),
    _entry("bring object to area", brought_to_area),
    _entry("bring object to object", brought_to_object),
    _entry("diplomacy state", stance, ONE, OTHER),
    _entry("difficulty level", difficulty),
    _entry("one again", one_again, REBUILDER, claim="own objects 1 holds for a rebuilt building and not before"),
    _entry("own fewer (must FAIL)", fewer, RAZED, claim="the flag inverted works on own fewer", broken=True),
)
