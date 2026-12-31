"""Maps that a person plays: convert soldiers of an opponent with our script, and see that each stays with you (#4337).

Not part of the whole suite, because nothing happens on them unless somebody sends a Priest. `suite --test converted`
saves them. A converted man who walks on towards the goal of the wave, home, or to the ship still gets orders of ours.
"""

from ror_missions.landing import Landing
from ror_missions.opponents import general
from ror_missions.settings import Attack, Settings, Transport, rome_id
from ror_missions.shipping import Shipping
from ror_missions.suite.cell import Cell, Window
from ror_missions.suite.entry import PERSON, Entry, ours
from ror_missions.suite.sea import ASHORE, SHIP, SOLDIERS, strait
from ror_missions.suite.seen import owns, there
from ror_missions.waves import Leader

CLUBMAN, HOUSE, BARRACKS, LIGHT_TRANSPORT, SCOUT_SHIP = 281, 70, 12, 545, 539
HIT_POINTS, SET, STURDY = 0, 1, 2000
LOOKS = Window(30, 900)
WARBAND, CREW = ours("Warband"), ours("Crew")


def _sturdy(cell: Cell, *kinds: int) -> None:
    """Keep your Priests and your House alive among enemies."""
    order = cell.at(1, "make yours sturdy")
    for kind in kinds:
        _ = order.new_effect.modify_attribute(
            object_list_unit_id=kind,
            source_player=cell.number(PERSON),
            object_attributes=HIT_POINTS,
            operation=SET,
            quantity=STURDY,
        )


def _priests(cell: Cell, *places: tuple[int, int]) -> None:
    priest = rome_id("Priest")
    _ = cell.put(PERSON, priest, *places)
    _sturdy(cell, priest, HOUSE)


def _says(cell: Cell, text: str) -> None:
    _ = cell.at(3, "say what to do").new_effect.display_instructions(source_player=1, display_time=60, message=text)


def on_land(cell: Cell) -> None:
    """Waves leave from the west for the House in the east, and three stay on guard."""
    _ = cell.put(PERSON, HOUSE, (44, 10))
    _ = cell.put(WARBAND, CLUBMAN, *((x, y) for x in (4, 6) for y in range(6, 14)))
    _priests(cell, *((24, y) for y in (4, 6, 8, 12, 14, 16)))
    pace = Attack(first=1.5, pause=1.5, size=[5, 5])
    wishes = Settings(
        attack={**pace, "at": ["buildings"]},
        guards=3,
        levels={"standard": pace, "moderate": pace, "hard": pace},
    )
    cell.runs(WARBAND, general(wishes, Leader(cell.number(WARBAND), cell.tile(44, 10))))
    _says(cell, "Convert his men: some at home, some on the march, one who guards. Each must then stay where he is.")
    cell.needs("you converted one", LOOKS, owns(cell.number(PERSON), CLUBMAN))
    marched = there(cell.number(PERSON), CLUBMAN, cell.around(44, 10, 5))(1)
    cell.never("one of yours walked on to your House", LOOKS, marched)


def over_water(cell: Cell) -> None:
    """A transport takes soldiers over, and warships keep together as a fleet."""
    _ = strait(cell)
    _ = cell.put(CREW, BARRACKS, (2, 2))
    _ = cell.put(CREW, CLUBMAN, *SOLDIERS, (2, 16), (2, 17), (3, 16), (3, 17))
    _ = cell.put(CREW, LIGHT_TRANSPORT, SHIP)
    _ = cell.put(CREW, SCOUT_SHIP, (14, 4), (14, 14))
    _priests(cell, *((8, y) for y in (3, 6, 14, 17)))
    plan = Landing(cell.tile(*ASHORE), goal=cell.tile(36, 9), first=0, pause=0, boards=90, near=14, inland=12)
    wishes = Settings(landing=Transport(first=1.5, pause=1, size=8), fleet={"first": 0.2, "size": 2, "pause": 1})
    leads = Leader(cell.number(CREW), beaches=(cell.tile(*ASHORE),))
    cell.runs(CREW, general(wishes, leads, ships=Shipping(plan, water=cell.tile(20, 10))))
    _says(cell, "Convert a man while he walks to the ship, and a warship. Neither must go on with the others.")
    cell.needs("you converted a man", LOOKS, owns(cell.number(PERSON), CLUBMAN))
    sailed = there(cell.number(PERSON), CLUBMAN, cell.area(30, 0, 41, 19))(1)
    cell.never("one of yours is on the far shore", LOOKS, sailed)


BY_HAND = (
    Entry(
        "converted: at home, in the wave, on guard",
        "a converted man gets no order of ours",
        (50, 20),
        (PERSON, WARBAND),
        on_land,
        ((PERSON, WARBAND),),
    ),
    Entry(
        "converted: transport and fleet",
        "a converted man or ship stays with you",
        (42, 20),
        (PERSON, CREW),
        over_water,
        ((PERSON, CREW),),
    ),
)
