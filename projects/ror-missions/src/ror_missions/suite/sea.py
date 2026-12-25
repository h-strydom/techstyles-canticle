"""Tests about soldiers in transports: every road by which a computer player could put them ashore (F-0013)."""

from ror_missions.suite.cell import Cell, Step, Tile, Window
from ror_missions.suite.entry import FOE, PERSON, Entry, ours
from ror_missions.suite.seen import both, there
from scenarios.library import Trigger

CLUBMAN, LIGHT_TRANSPORT, BARRACKS, HOUSE, OAK = 281, 545, 12, 70, 411
WATER, UNLOAD = 1, 9
LANDER = ours("Lander", "lander")
SIZE = (42, 20)
SOLDIERS = ((9, 7), (9, 8), (9, 9), (9, 10))
SHIP, ASHORE = (14, 8), (30, 8)


def _strait(cell: Cell) -> None:
    """Make two shores with water between them. Trees keep feet off the rim, so only a ship brings anybody across."""
    cell.ground(WATER, cell.area(12, 2, 27, 17))
    _ = cell.put(None, OAK, *((x, y) for x in range(12, 28) for y in (0, 1, 18, 19)))
    _ = cell.put(PERSON, HOUSE, (38, 9))


def _aboard(ship: int, amount: int) -> Step:
    return lambda trigger: trigger.new_condition.units_garrisoned(quantity=amount, unit_object=ship)


def _board(cell: Cell, seconds: int, who: list[int], ship: int) -> None:
    order = cell.at(seconds, "go aboard")
    _ = order.new_effect.task_object(
        source_player=cell.number(FOE), selected_object_ids=who, location_object_reference=ship
    )


def _unload(cell: Cell, ship: int) -> None:
    x, y = cell.tile(*ASHORE)
    first = cell.at(90, "unload")
    _ = first.new_effect.unload(source_player=cell.number(FOE), selected_object_ids=[ship], location_x=x, location_y=y)
    second = cell.at(120, "unload in another way")
    _ = second.new_effect.task_object(
        source_player=cell.number(FOE), selected_object_ids=[ship], location_x=x, location_y=y, action_type=UNLOAD
    )


def by_triggers(cell: Cell) -> None:
    _strait(cell)
    far = there(cell.number(FOE), CLUBMAN, cell.area(28, 0, 41, 19))
    soldiers = cell.put(FOE, CLUBMAN, *SOLDIERS)
    (ship,) = cell.put(FOE, LIGHT_TRANSPORT, SHIP)
    _board(cell, 10, soldiers, ship)
    cell.needs("4 are aboard", Window(10, 60), _aboard(ship, 4))
    cell.send(62, FOE, [ship], (26, 8), fight=False)
    _unload(cell, ship)
    cell.note("the order Unload lands somebody", Window(90, 119), far(1))
    cell.must("4 are on the far shore", Window(90, 160), far(4))


def by_itself(cell: Cell) -> None:
    """Our script only orders an attack. The game must do the rest."""
    _strait(cell)
    _ = cell.put(LANDER, CLUBMAN, *SOLDIERS)
    _ = cell.put(LANDER, BARRACKS, (4, 9))
    (ship,) = cell.put(LANDER, LIGHT_TRANSPORT, SHIP)
    cell.note("somebody goes aboard", Window(30, 480), _aboard(ship, 1))
    far = there(cell.number(LANDER), CLUBMAN, cell.area(28, 0, 41, 19))
    cell.must("somebody is on the far shore", Window(30, 480), far(1))


def _set_ashore(cell: Cell, ship: int, crew: list[int], at: Tile) -> None:
    """The way around it: when the ship touches the shore, make as many soldiers there as it holds.

    Then its passengers vanish. A ship that was sunk brings nobody.
    """
    area = cell.around(26, at[1], 2)

    def arrived(trigger: Trigger) -> None:
        _ = trigger.new_condition.bring_object_to_area(unit_object=ship, **area.fields())

    gone = cell.at(2, "the passengers are gone")
    gone.enabled = False
    _ = gone.new_effect.remove_object(source_player=cell.number(FOE), selected_object_ids=crew)
    for number in range(1, len(crew) + 1):
        land = cell.when(f"{number} are aboard at the shore", both(arrived, _aboard(ship, number)))
        x, y = cell.tile(at[0], at[1] + number)
        _ = land.new_effect.create_object(
            source_player=cell.number(FOE), object_list_unit_id=CLUBMAN, location_x=x, location_y=y
        )
        _ = land.new_effect.activate_trigger(trigger_id=gone.trigger_id)


def by_substitute(cell: Cell) -> None:
    """Of the first crew one stays behind. The second ship is sunk on its way."""
    _strait(cell)
    foe = cell.number(FOE)
    crews = [cell.put(FOE, CLUBMAN, *((9, y + each) for each in range(4))) for y in (4, 12)]
    ships = cell.put(FOE, LIGHT_TRANSPORT, (14, 5), (14, 14))
    _board(cell, 10, crews[0][:3], ships[0])
    _board(cell, 10, crews[1], ships[1])
    cell.needs("3 are aboard of the first ship", Window(10, 60), _aboard(ships[0], 3))
    cell.needs("4 are aboard of the second ship", Window(10, 60), _aboard(ships[1], 4))
    for ship, crew, y in ((ships[0], crews[0], 5), (ships[1], crews[1], 14)):
        cell.send(62, FOE, [ship], (26, y), fight=False)
        _set_ashore(cell, ship, crew, (30, y - 3))
    sunk = cell.at(65, "the second ship sinks")
    _ = sunk.new_effect.kill_object(source_player=foe, selected_object_ids=[ships[1]])
    cell.exactly("3 are ashore from the first ship", 120, 3, there(foe, CLUBMAN, cell.area(28, 0, 41, 9)))
    cell.exactly("nobody comes from the sunk ship", 120, 0, there(foe, CLUBMAN, cell.area(28, 10, 41, 19)))
    cell.exactly("the first crew is 4 men again", 122, 4, there(foe, CLUBMAN, cell.whole))


SEA = (
    Entry("landing, by triggers", "Triggers load, sail and unload a transport", SIZE, (PERSON, FOE), by_triggers),
    Entry(
        "landing, by itself",
        "A computer player with our script lands soldiers without an order for the ship",
        SIZE,
        (PERSON, LANDER),
        by_itself,
        ((PERSON, LANDER),),
    ),
    Entry(
        "landing, substitute",
        "Triggers set ashore as many as the ship holds, and nobody from a sunk one",
        SIZE,
        (FOE, PERSON),
        by_substitute,
    ),
)
