"""Tests about players: what keeps one in the game, what a limit stops, and how a town begins."""

from collections.abc import Callable
from dataclasses import replace

from ror_missions.conversion import switched
from ror_missions.suite.cell import Cell, Step, Window
from ror_missions.suite.entry import FOE, PERSON, Entry, Part, ours
from ror_missions.suite.seen import any_of, defeated, owns, there

CLUBMAN, BOWMAN, PRIEST, VILLAGER = 281, 4, 125, 83
TOWN_CENTERS = switched(("Town Center",), "buildings")  # What villagers build, in the four ages.
FIRST_CENTER, STANDING_CENTER = 621, 109  # Villagers build the first, and the second stands from the start.
RANGES = (87, 10, 14)  # The Archery Range in the Tool Age, the Bronze Age and the Iron Age.
VILLAGE = {"Barracks": 12, "Granary": 68, "Storage Pit": 562, "Market": 84, "Stable": 101, "Temple": 104}
GOVERNMENT_CENTER, HOUSE = 209, 70
TOOL_AGE, BRONZE_AGE, IRON_AGE = 101, 102, 103

HOLY_MAN = ours("Holy Man")
QUITTER = ours("Quitter", "quitter")
FOUNDER = ours("Founder", "founder", food=1000, wood=1000)
LEVEL = ours("Level", "level")


def _limited(name: str, *, buildings: tuple[int, ...] = (), technologies: tuple[int, ...] = ()) -> Part:
    part = ours(name, "limited", food=20000, wood=20000)
    seat = replace(part.seat, gold=20000, stone=20000, without_buildings=buildings, without_technologies=technologies)
    return replace(part, seat=seat)


FREE = _limited("Free")
NO_RANGE = _limited("No range", buildings=RANGES)
RANGE_STANDS = _limited("Range stands", buildings=RANGES)
FIRST_FORM = _limited("First form off", buildings=RANGES[:1])
NO_IRON = _limited("No Iron Age", technologies=(IRON_AGE,))


def one_priest(cell: Cell) -> None:
    _ = cell.put(HOLY_MAN, PRIEST, (5, 5))
    number = cell.number(HOLY_MAN)
    cell.never("he is defeated", Window(5, 600), defeated(number))
    cell.must("his Priest is his", Window(600, 602), owns(number, PRIEST))


def one_who_resigns(cell: Cell) -> None:
    """See what becomes of the soldiers of a player who is out. The notes say who has them."""
    number, person = cell.number(QUITTER), cell.number(PERSON)
    _ = cell.put(QUITTER, CLUBMAN, (12, 6))
    walker = cell.put(PERSON, VILLAGER, (2, 6))
    spot = cell.around(12, 6, 1)
    cell.needs("he is out", Window(120, 160), defeated(number))
    cell.send(180, PERSON, walker, (11, 6), fight=False)
    cell.note("the soldier belongs to nobody", Window(165, 175), there(0, CLUBMAN, spot)(1))
    cell.note("the soldier is still his", Window(165, 175), there(number, CLUBMAN, spot)(1))
    cell.must("the person gets the soldier", Window(180, 240), there(person, CLUBMAN, cell.whole)(1))


def founded(player: int, cell: Cell) -> Step:
    kinds = (*TOWN_CENTERS, STANDING_CENTER)
    return any_of([there(player, kind, cell.whole)(1) for kind in kinds])


def founded_by_a_script(cell: Cell) -> None:
    _ = cell.put(FOUNDER, VILLAGER, (8, 8), (8, 9), (8, 10))
    cell.must("a Town Center comes", Window(5, 300), founded(cell.number(FOUNDER), cell))


def _founded_by_order(building: int) -> Callable[[Cell], None]:
    def build(cell: Cell) -> None:
        """Convert a villager of the foe, and order him to build. The person has wood enough."""
        person = cell.number(PERSON)
        priests = cell.put(PERSON, PRIEST, (4, 8), (4, 10))
        (villager,) = cell.put(FOE, VILLAGER, (10, 9))
        for seconds in (10, 60, 120):
            order = cell.at(seconds, "convert the villager")
            _ = order.new_effect.task_object(
                source_player=person, selected_object_ids=priests, location_object_reference=villager
            )
        cell.needs("the villager changes sides", Window(10, 200), there(person, VILLAGER, cell.whole)(1))
        x, y = cell.tile(16, 9)
        build_it = cell.at(210, "found a town")
        _ = build_it.new_effect.build_object(
            source_player=person, selected_object_ids=[villager], building_list=building, location_x=x, location_y=y
        )
        cell.must("a Town Center comes", Window(210, 420), founded(person, cell))

    return build


def _village(cell: Cell, part: Part) -> int:
    """Put a rich village there, with every building that the ages need."""
    _ = cell.put(part, STANDING_CENTER, (6, 6))
    for number, kind in enumerate((*VILLAGE.values(), GOVERNMENT_CENTER)):
        _ = cell.put(part, kind, (3 + 5 * (number % 4), 24 + 5 * (number // 4)))
    _ = cell.put(part, HOUSE, *((x, 34) for x in range(2, 20, 3)))
    _ = cell.put(part, VILLAGER, *((10 + each, 6) for each in range(6)))
    return cell.number(part)


def _ages(cell: Cell, number: int, *ages: int) -> None:
    for age, closes in zip(ages, (360, 660, 960), strict=False):
        cell.needs(f"he comes to age {age}", Window(60, closes), _knows(number, age))


END = 1100
RANGE_STANDS_AT = (16, 16)


def _some_range(cell: Cell, number: int) -> Step:
    return any_of([there(number, kind, cell.whole)(1) for kind in RANGES])


def without_limits(cell: Cell) -> None:
    number = _village(cell, FREE)
    _ages(cell, number, TOOL_AGE, BRONZE_AGE, IRON_AGE)
    cell.must("he builds an Archery Range", Window(60, 400), _some_range(cell, number))
    cell.must("he trains Bowmen", Window(60, 500), owns(number, BOWMAN))


def range_is_off(cell: Cell) -> None:
    number = _village(cell, NO_RANGE)
    _ages(cell, number, TOOL_AGE, BRONZE_AGE, IRON_AGE)
    cell.never("he has an Archery Range", Window(5, END), _some_range(cell, number))
    cell.never("he has a Bowman", Window(5, END), owns(number, BOWMAN))


def range_stands(cell: Cell) -> None:
    number = _village(cell, RANGE_STANDS)
    _ = cell.put(RANGE_STANDS, RANGES[0], RANGE_STANDS_AT)
    _ages(cell, number, TOOL_AGE, BRONZE_AGE, IRON_AGE)
    cell.must("it trains 6 Bowmen", Window(60, END), owns(number, BOWMAN, 6))
    # Everywhere but on its place. A building keeps its first id (F-0010), so to count one id would miss another.
    around = (cell.area(0, 0, 25, 13), cell.area(0, 14, 13, 18), cell.area(19, 14, 25, 18), cell.area(0, 19, 25, 37))
    second = any_of([there(number, kind, area)(1) for kind in RANGES for area in around])
    cell.never("he builds a second one", Window(5, END), second)


def first_form_is_off(cell: Cell) -> None:
    number = _village(cell, FIRST_FORM)
    _ages(cell, number, TOOL_AGE, BRONZE_AGE)
    cell.must("a later form comes", Window(60, END), _some_range(cell, number))


def iron_age_is_off(cell: Cell) -> None:
    number = _village(cell, NO_IRON)
    _ages(cell, number, TOOL_AGE, BRONZE_AGE)
    cell.never("he comes to the Iron Age", Window(5, END), _knows(number, IRON_AGE))


def _knows(number: int, technology: int) -> Step:
    return lambda trigger: trigger.new_condition.research_technology(source_player=number, technology=technology)


def level(cell: Cell) -> None:
    """Show which level the game gives a trigger and a script. The map runs once for each level."""
    _ = cell.put(LEVEL, HOUSE, (5, 5))
    _ = cell.put(LEVEL, VILLAGER, (3, 3))
    signals = [_signal(number) for number in range(9, 15)]
    levels = [_level(number) for number in range(6)]
    for number, step in enumerate(signals, start=-1):
        cell.note(f"a script sees level {number}", Window(10, 30), step)
    for number, step in enumerate(levels):
        cell.note(f"a trigger sees level {number}", Window(10, 30), step)
    cell.must("a script sees one", Window(10, 30), any_of(signals))
    cell.must("a trigger sees one", Window(10, 30), any_of(levels))


def _signal(number: int) -> Step:
    return lambda trigger: trigger.new_condition.ai_signal(ai_signal=number)


def _level(number: int) -> Step:
    return lambda trigger: trigger.new_condition.difficulty_level(quantity=number)


ROOM, RICH = (24, 20), (26, 38)
PLAYERS = (
    Entry("one Priest", "One Priest alone keeps a player in the game", (11, 11), (HOLY_MAN,), one_priest),
    Entry(
        "one who resigns",
        "The person gets the soldiers of a player who is out",
        (18, 12),
        (PERSON, QUITTER),
        one_who_resigns,
    ),
    Entry(
        "town by a script",
        "Villagers without a town found one in the Stone Age, by a script",
        ROOM,
        (FOUNDER,),
        founded_by_a_script,
    ),
    *(
        Entry(
            f"town by order, {name}",
            f"A converted villager founds a Town Center ({kind}) in the Stone Age",
            ROOM,
            (PERSON, FOE),
            _founded_by_order(kind),
        )
        for name, kind in (("first id", FIRST_CENTER), ("standing id", STANDING_CENTER))
    ),
    Entry("no limit", "A player without limits gets an Archery Range and all ages", RICH, (FREE,), without_limits),
    Entry(
        "range off",
        "With all its forms off, nobody ever gets an Archery Range or a Bowman",
        RICH,
        (NO_RANGE,),
        range_is_off,
    ),
    Entry(
        "range off, one stands",
        "An Archery Range that stands goes on training, and no second one comes",
        RICH,
        (RANGE_STANDS,),
        range_stands,
    ),
    Entry(
        "only first form off",
        "With only its first form off, a later form still comes (F-0031)",
        RICH,
        (FIRST_FORM,),
        first_form_is_off,
    ),
    Entry("Iron Age off", "A forbidden Iron Age never comes", RICH, (NO_IRON,), iron_age_is_off),
    Entry("level of difficulty", "A trigger and a script both see the level of the game", (10, 10), (LEVEL,), level),
)
