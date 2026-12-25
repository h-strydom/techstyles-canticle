"""Tests about what belongs to nobody (Gaia): who gets it, from how far, once or again, and what stops it.

The missions need this: the person gets the soldiers, villagers and towns of nobody, and a computer player never.
"""

from collections.abc import Callable

from ror_missions.suite.cell import Cell, Window
from ror_missions.suite.entry import FOE, PERSON, Entry, Part, ours
from ror_missions.suite.fights import EMPTY, NO_AI
from ror_missions.suite.seen import there

AXEMAN, CLUBMAN, SLINGER, VILLAGER, ODYSSEUS = 531, 281, 6, 83, 169
BARRACKS, WAR_CHEST, GAZELLE = 12, 44, 22
HERO_STATUS, NOT_CONVERTED = 40, 2  # An attribute of a unit, and its flag "cannot be converted".
SET = 1

FINDER = ours("Finder", "finder")
ROOM = (22, 9)
THING, START = (15, 4), (2, 4)
ARRIVED, LATER = 60, 90

type _Test = Callable[[Cell], None]


def _comes(who: Part, kind: int, *, near: int = 1, joins: bool = True, before: _Test | None = None) -> _Test:
    """Send an Axeman of a player beside a thing of nobody, and see whose it is then."""

    def build(cell: Cell) -> None:
        _ = cell.put(None, kind, THING)
        walker = cell.put(who, AXEMAN, START)
        if before:
            before(cell)
        cell.needs("it belongs to nobody at first", Window(15, 19), there(0, kind, cell.whole)(1))
        cell.send(20, who, walker, (THING[0] - near, THING[1]), fight=False)
        his = there(cell.number(who), kind, cell.whole)(1)
        if joins:
            cell.must("it changes its owner", Window(20, ARRIVED), his)
        else:
            cell.must(
                "he arrives", Window(20, ARRIVED), there(cell.number(who), AXEMAN, cell.around(*THING, near + 1))(1)
            )
            cell.never("it changes its owner", Window(20, LATER), his)

    return build


def _two_at_once(cell: Cell) -> None:
    _ = cell.put(None, CLUBMAN, (11, 4))
    for who, start, goal in ((PERSON, (2, 4), (10, 4)), (FINDER, (20, 4), (12, 4))):
        cell.send(20, who, cell.put(who, AXEMAN, start), goal, fight=False)
    cell.must("the person has it", Window(ARRIVED, LATER), there(cell.number(PERSON), CLUBMAN, cell.whole)(1))


def _again(cell: Cell) -> None:
    """The person finds it and leaves. Then a computer player comes."""
    person = cell.number(PERSON)
    _ = cell.put(None, CLUBMAN, (11, 4))
    first, second = cell.put(PERSON, AXEMAN, (8, 2)), cell.put(FINDER, AXEMAN, (20, 4))
    cell.send(20, PERSON, first, (10, 4), fight=False)
    cell.needs("the person gets it", Window(20, 50), there(person, CLUBMAN, cell.whole)(1))
    cell.send(55, PERSON, first, (1, 1), fight=False)
    cell.send(70, FINDER, second, (12, 4), fight=False)
    cell.never("the computer player takes it", Window(70, 130), there(cell.number(FINDER), CLUBMAN, cell.whole)(1))


def _once_owned(cell: Cell) -> None:
    """Public notes say that what a trigger gives to nobody can not be taken any more."""
    (soldier,) = cell.put(FOE, CLUBMAN, THING)
    walker = cell.put(PERSON, AXEMAN, START)
    gift = cell.at(10, "give it to nobody")
    _ = gift.new_effect.change_ownership(
        source_player=cell.number(FOE), target_player=0, selected_object_ids=[soldier], flash_object=0
    )
    cell.needs("it belongs to nobody", Window(12, 19), there(0, CLUBMAN, cell.whole)(1))
    cell.send(20, PERSON, walker, (THING[0] - 1, THING[1]), fight=False)
    cell.never("the person gets it", Window(20, LATER), there(cell.number(PERSON), CLUBMAN, cell.whole)(1))


def _not_converted(cell: Cell) -> None:
    """Change the kind, because a trigger changes all of one kind. No other test uses Slingers."""
    change = cell.at(5, "it cannot be converted")
    _ = change.new_effect.modify_attribute(
        quantity=NOT_CONVERTED,
        object_list_unit_id=SLINGER,
        source_player=0,
        operation=SET,
        object_attributes=HERO_STATUS,
    )


def _by_trigger(cell: Cell) -> None:
    """The way that surely gives a town to the person only: a trigger that sees him."""
    person = cell.number(PERSON)
    (barracks,) = cell.put(None, BARRACKS, THING)
    walker = cell.put(PERSON, AXEMAN, START)
    cell.send(20, PERSON, walker, (THING[0] - 3, THING[1]), fight=False)
    gift = cell.when("the person is near", there(person, AXEMAN, cell.around(*THING, 5))(1))
    _ = gift.new_effect.change_ownership(source_player=0, target_player=person, selected_object_ids=[barracks])
    cell.must("the building is his", Window(20, ARRIVED), there(person, BARRACKS, cell.whole)(1))


def _entry(name: str, claim: str, parts: tuple[Part, ...], build: _Test) -> Entry:
    return Entry(f"nobody's {name}", claim, ROOM, parts, build)


GAIA = (
    *(
        _entry(
            f"{name}, person",
            f"The person gets a {name} of nobody by standing beside it",
            (PERSON,),
            _comes(PERSON, kind),
        )
        for name, kind in (("soldier", CLUBMAN), ("villager", VILLAGER), ("hero", ODYSSEUS), ("War Chest", WAR_CHEST))
    ),
    _entry(
        "building, person",
        "The person gets a building of nobody by standing beside it",
        (PERSON,),
        _comes(PERSON, BARRACKS, near=3),
    ),
    _entry("gazelle, person", "Nobody owns a gazelle", (PERSON,), _comes(PERSON, GAZELLE, joins=False)),
    _entry("soldier, 4 tiles", "The person gets it from 4 tiles away", (PERSON,), _comes(PERSON, CLUBMAN, near=4)),
    _entry(
        "soldier, 8 tiles",
        "The person does not get it from 8 tiles away",
        (PERSON,),
        _comes(PERSON, CLUBMAN, near=8, joins=False),
    ),
    _entry("soldier, no AI", "A player without an AI does not get it", (NO_AI,), _comes(NO_AI, CLUBMAN, joins=False)),
    _entry(
        "soldier, empty script",
        "A player whose script says nothing does not get it",
        (EMPTY,),
        _comes(EMPTY, CLUBMAN, joins=False),
    ),
    _entry(
        "soldier, guard script",
        "Our script keeps a computer player from getting it",
        (FOE,),
        _comes(FOE, CLUBMAN, joins=False),
    ),
    _entry("soldier, finder", "A script can let a computer player get it", (FINDER,), _comes(FINDER, CLUBMAN)),
    _entry(
        "chest, guard script",
        "Our script keeps a computer player from getting a War Chest",
        (FOE,),
        _comes(FOE, WAR_CHEST, joins=False),
    ),
    _entry(
        "soldier, two at once",
        "The person gets it when a computer player comes at the same time",
        (PERSON, FINDER),
        _two_at_once,
    ),
    _entry("soldier, again", "What the person has found stays his", (PERSON, FINDER), _again),
    _entry("soldier, once owned", "What a trigger gives to nobody can not be taken", (PERSON, FOE), _once_owned),
    _entry(
        "soldier, not converted",
        "A unit that cannot be converted can not be taken",
        (PERSON,),
        _comes(PERSON, SLINGER, joins=False, before=_not_converted),
    ),
    _entry("building, by trigger", "A trigger gives a building of nobody to the person", (PERSON,), _by_trigger),
)
