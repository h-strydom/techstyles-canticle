"""Tests about soldiers in transports: every road by which a computer player could put them ashore (F-0013)."""

from ror_missions.landing import Landing, by_sea
from ror_missions.opponents import general
from ror_missions.settings import Attack, Settings
from ror_missions.suite.cell import Area, Cell, Step, Tile, Window
from ror_missions.suite.entry import FOE, PERSON, Entry, ours
from ror_missions.suite.seen import any_of, both, destroyed, there
from ror_missions.waves import Leader

CLUBMAN, LIGHT_TRANSPORT, BARRACKS, HOUSE, OAK = 281, 545, 12, 70, 411
WATER, BEACH = 1, 2
GARRISON, UNLOAD = 7, 9
STONE_THROWER, SCOUT_SHIP, FISHING_BOAT = 280, 539, 13
LANDER, FERRY = ours("Lander", "lander"), ours("Ferry", "ferry")
RAIDER, SEAMAN = ours("Raider"), ours("Seaman")
SIZE = (42, 20)
SOLDIERS = ((9, 7), (9, 8), (9, 9), (9, 10))
SHIP, ASHORE = (13, 8), (29, 8)


def _strait(cell: Cell) -> int:
    """Make two shores with water between them, and return the number of a House on the far one.

    Trees keep feet off the rim, so only a ship brings anybody across. The far shore is a beach, as on the maps of the
    originals. No order set anybody ashore on grass.
    """
    cell.ground(WATER, cell.area(12, 2, 27, 17))
    cell.ground(BEACH, cell.area(26, 2, 29, 17))
    _ = cell.put(None, OAK, *((x, y) for x in range(12, 28) for y in (0, 1, 18, 19)))
    (house,) = cell.put(PERSON, HOUSE, (38, 9))
    return house


def _is_in(thing: int, area: Area, *, inverted: bool = False) -> Step:
    return lambda trigger: trigger.new_condition.bring_object_to_area(
        unit_object=thing, inverted=int(inverted), **area.fields()
    )


def _aboard(ship: int, amount: int) -> Step:
    return lambda trigger: trigger.new_condition.units_garrisoned(quantity=amount, unit_object=ship)


def _board(cell: Cell, seconds: int, who: list[int], ship: int) -> None:
    order = cell.at(seconds, "go aboard")
    _ = order.new_effect.task_object(
        source_player=cell.number(FOE), selected_object_ids=who, location_object_reference=ship, action_type=GARRISON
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
    _ = _strait(cell)
    far = there(cell.number(FOE), CLUBMAN, cell.area(26, 0, 41, 19))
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
    _ = _strait(cell)
    _ = cell.put(LANDER, CLUBMAN, *SOLDIERS)
    _ = cell.put(LANDER, BARRACKS, (4, 9))
    (ship,) = cell.put(LANDER, LIGHT_TRANSPORT, SHIP)
    cell.note("somebody goes aboard", Window(30, 480), _aboard(ship, 1))
    far = there(cell.number(LANDER), CLUBMAN, cell.area(26, 0, 41, 19))
    cell.must("somebody is on the far shore", Window(30, 480), far(1))


def again_and_again(cell: Cell) -> None:
    """The part that the missions would use: one ship carries 5, then the next 4 with whom it left behind."""
    house = _strait(cell)
    _ = cell.put(RAIDER, CLUBMAN, *((x, y) for x in (8, 9) for y in range(7, 11)))
    (thrower,) = cell.put(RAIDER, STONE_THROWER, (6, 8))
    (ship,) = cell.put(RAIDER, LIGHT_TRANSPORT, SHIP)
    number = cell.number(RAIDER)
    plan = Landing(
        cell.tile(*ASHORE), goal=cell.tile(36, 9), first=10, pause=20, siege=1, boards=60, near=14, inland=12
    )
    cell.runs(RAIDER, f"{general(Settings(), Leader(number))}\n{by_sea(plan)}")
    shore = cell.area(26, 0, 41, 19)
    cell.needs("5 are aboard", Window(10, 90), _aboard(ship, 5))
    cell.must("the Stone Thrower is ashore", Window(60, 700), _is_in(thrower, shore))
    cell.note("they attack the House of the person", Window(60, 700), destroyed(house))
    cell.must("the first ones are on the far shore", Window(60, 300), there(number, CLUBMAN, shore)(4))
    cell.must("all 8 Clubmen are on the far shore", Window(60, 700), there(number, CLUBMAN, shore)(8))


def fleet(cell: Cell) -> None:
    """Warships leave like an army on land, and one stays as a guard. The boats of the person cannot fight."""
    cell.ground(WATER, cell.area(1, 1, 40, 14))  # Grass closes it, so no ship leaves the cell.
    boats = cell.put(PERSON, FISHING_BOAT, (36, 6), (37, 9))
    _ = cell.put(SEAMAN, SCOUT_SHIP, (4, 5), (4, 8), (4, 11), (6, 8))
    number = cell.number(SEAMAN)
    pace = Attack(first=0.5, pause=5, size=[3, 3])  # The same on every level.
    wishes = Settings(
        guards=1, attack={**pace, "at": ["boats"], "how": "ships"}, levels={"standard": pace, "hard": pace}
    )
    cell.runs(SEAMAN, general(wishes, Leader(number, cell.tile(34, 8))))
    cell.must("3 ships leave", Window(30, 300), there(number, SCOUT_SHIP, cell.area(21, 0, 41, 15))(3))
    cell.must("a Fishing Boat sinks", Window(30, 300), any_of([destroyed(each) for each in boats]))
    cell.must("a ship stays at home", Window(140, 142), there(number, SCOUT_SHIP, cell.area(0, 0, 12, 15))(1))


def by_ferry(cell: Cell) -> None:
    """Our script names the ship in its orders: go aboard, sail, unload."""
    _ = _strait(cell)
    _ = cell.put(FERRY, CLUBMAN, *SOLDIERS)
    (ship,) = cell.put(FERRY, LIGHT_TRANSPORT, SHIP)
    cell.needs("4 are aboard", Window(10, 60), _aboard(ship, 4))
    cell.must(
        "4 are on the far shore", Window(60, 240), there(cell.number(FERRY), CLUBMAN, cell.area(26, 0, 41, 19))(4)
    )


def _set_ashore(cell: Cell, ship: int, crew: list[int], at: Tile) -> None:
    """The way around it: when the ship touches the shore, make as many soldiers there as it holds.

    Then its passengers vanish. A ship that was sunk brings nobody.
    """
    area = cell.around(25, at[1], 3)

    # Who was aboard? Whoever is where the ship is, or nowhere on the map. One of the two is how the game counts a
    # passenger, and we do not know which. A man who stayed at home is neither.
    gone = [
        cell.when(what, seen)
        for man in crew
        for what, seen in (
            ("a passenger at the shore is gone", _is_in(man, area)),
            ("a passenger from nowhere is gone", _is_in(man, cell.map, inverted=True)),
        )
    ]
    for trigger, man in zip(gone, (man for man in crew for _ in range(2)), strict=True):
        trigger.enabled = False
        _ = trigger.new_condition.timer(timer=2)
        _ = trigger.new_effect.remove_object(source_player=cell.number(FOE), selected_object_ids=[man])
    for number in range(1, len(crew) + 1):
        land = cell.when(f"{number} are aboard at the shore", both(_is_in(ship, area), _aboard(ship, number)))
        x, y = cell.tile(at[0], at[1] + number)
        _ = land.new_effect.create_object(
            source_player=cell.number(FOE), object_list_unit_id=CLUBMAN, location_x=x, location_y=y
        )
        for trigger in gone:
            _ = land.new_effect.activate_trigger(trigger_id=trigger.trigger_id)


def by_substitute(cell: Cell) -> None:
    """Of the first crew one stays behind. The second ship is sunk on its way."""
    _ = _strait(cell)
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
    cell.exactly("3 are ashore from the first ship", 120, 3, there(foe, CLUBMAN, cell.area(26, 0, 41, 9)))
    cell.exactly("nobody comes from the sunk ship", 120, 0, there(foe, CLUBMAN, cell.area(26, 10, 41, 19)))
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
    Entry("landing, by orders", "Our script lands soldiers with orders for the ship", SIZE, (PERSON, FERRY), by_ferry),
    Entry(
        "landing, substitute",
        "Triggers set ashore as many as the ship holds, and nobody from a sunk one",
        SIZE,
        (FOE, PERSON),
        by_substitute,
    ),
)

# Parts of the mission scripts, on the maps behind the older tests, so that those keep their numbers.
FLEETS = (
    Entry(
        "landing, again and again",
        "The part for the missions lands 8 soldiers and a Stone Thrower, more than one ship holds",
        SIZE,
        (PERSON, RAIDER),
        again_and_again,
        ((PERSON, RAIDER),),
    ),
    Entry(
        "fleet",
        "Warships of our script leave as a wave and sink a boat, and one stays at home",
        (42, 16),
        (PERSON, SEAMAN),
        fleet,
        ((PERSON, SEAMAN),),
    ),
)
