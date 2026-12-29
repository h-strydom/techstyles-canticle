"""Tests about players: what keeps one in the game, what a limit stops, and how a town begins."""

from collections.abc import Callable
from dataclasses import replace

from ror_missions.conversion import switched
from ror_missions.ending import ADD, COUNTED_IN, LARGER_OR_EQUAL, SET
from ror_missions.suite.cell import Cell, Step, Window
from ror_missions.suite.entry import ALLY, ENEMY, FOE, NEUTRAL, PERSON, Entry, Part, ours
from ror_missions.suite.seen import any_of, defeated, owns, there
from scenarios.library import Trigger, new_trigger
from scenarios.rome import set_stance

CLUBMAN, AXEMAN, BOWMAN, PRIEST, VILLAGER = 281, 531, 4, 125, 83
AXEMAN_HEALTH = 50
FINISHED = 2  # A building that still goes up has a lower state.
TOWN_CENTERS = switched(("Town Center",), "buildings")  # What villagers build, in the four ages.
FIRST_CENTER, STANDING_CENTER = 621, 109  # Villagers build the first, and the second stands from the start.
RANGES = (87, 10, 14)  # The Archery Range in the Tool Age, the Bronze Age and the Iron Age.
VILLAGE = {"Barracks": 12, "Granary": 68, "Storage Pit": 562, "Market": 84, "Stable": 101, "Temple": 104}
GOVERNMENT_CENTER, HOUSE = 209, 70
TOOL_AGE, BRONZE_AGE, IRON_AGE = 101, 102, 103
COUNTER = 0  # No other test uses a variable.

HOLY_MAN = ours("Holy Man")
QUITTER = ours("Quitter", "quitter")
FOUNDER = ours("Founder", "founder", food=1000, wood=1000)
LEVEL = ours("Level", "level")
LOSER = ours("Loser")
TURNCOAT = ours("Turncoat")
LEARNER = ours("Learner")
PEACE_AGAIN = 55  # Seconds. So late the first war of the test of an alliance is over.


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


def one_who_loses_all(cell: Cell) -> None:
    """Conquest counts whoever has nothing left. So a trigger must see it, and not before the last one is dead."""
    number = cell.number(LOSER)
    first, last = cell.put(LOSER, CLUBMAN, (3, 4), (6, 4))
    for seconds, man in ((30, first), (90, last)):
        death = cell.at(seconds, "a soldier dies")
        _ = death.new_effect.kill_object(source_player=number, selected_object_ids=[man])
    cell.never("he is defeated with one man left", Window(5, 88), defeated(number))
    cell.must("he is defeated when the last one is dead", Window(90, 150), defeated(number))


def end_of_an_alliance(cell: Cell) -> None:
    """With the Soga the person can end the alliance himself (tribute.py). Here a trigger changes his stance for him.

    First he makes an ally neutral. Then both are allies again, and he makes him an enemy. War must follow each, and
    none may come while they are allies. By hand in the window for diplomacy it is the same stance.
    """
    person, number = cell.number(PERSON), cell.number(TURNCOAT)
    _ = cell.put(TURNCOAT, HOUSE, (5, 5))
    both = ((number, person), (person, number))
    for one, other in both:
        set_stance(cell.scenario, one, other, ALLY)
    left = _war_when_left(cell, person, number)
    war = _at_war(number, person)
    peace = cell.at(PEACE_AGAIN, "you are allies again")
    for one, other in both:
        _ = peace.new_effect.change_diplomacy(diplomacy=ALLY, source_player=one, target_player=other)
    again = cell.at(PEACE_AGAIN + 2, "the war can begin again")
    _ = again.new_effect.activate_trigger(trigger_id=left.trigger_id)
    for name, stance, seconds, calm in (("neutral", NEUTRAL, 30, 1), ("enemy", ENEMY, 80, PEACE_AGAIN + 2)):
        change = cell.at(seconds, f"you make him {name}")
        _ = change.new_effect.change_diplomacy(diplomacy=stance, source_player=person, target_player=number)
        cell.never(f"war before you make him {name}", Window(calm, seconds - 1), war)
        cell.must(f"war when you make him {name}", Window(seconds, seconds + 20), war)


def _war_when_left(cell: Cell, person: int, number: int) -> Trigger:
    """Begin a war as soon as the person has a player no longer as an ally: Neutral or Enemy, either one."""
    left = cell.at(2, "you are no ally any more")  # So late the stances of the start are set for sure.
    _ = left.new_condition.diplomacy_state(quantity=ALLY, inverted=1, source_player=person, target_player=number)
    for one, other in ((number, person), (person, number)):
        _ = left.new_effect.change_diplomacy(diplomacy=ENEMY, source_player=one, target_player=other)
    return left


def _at_war(one: int, other: int) -> Step:
    """Both see each other as an enemy."""

    def seen(trigger: Trigger) -> None:
        for source, target in ((one, other), (other, one)):
            _ = trigger.new_condition.diplomacy_state(quantity=ENEMY, source_player=source, target_player=target)

    return seen


def foundation(cell: Cell) -> None:
    """A goal such as "own a Dock" may not be met by a building that only just begins."""
    person = cell.number(PERSON)
    builder = cell.put(PERSON, VILLAGER, (3, 5))
    x, y = cell.tile(8, 5)
    order = cell.at(10, "build")
    _ = order.new_effect.build_object(
        source_player=person,
        selected_object_ids=builder,
        building_list=VILLAGE["Barracks"],
        location_x=x,
        location_y=y,
    )

    def seen(state: int) -> Step:
        return lambda trigger: trigger.new_condition.objects_in_area(
            quantity=1,
            object_list=VILLAGE["Barracks"],
            source_player=person,
            object_state=state,
            **cell.whole.fields(),
        )

    cell.needs("the building begins", Window(10, 40), seen(0))
    cell.never("it counts as finished at once", Window(10, 18), seen(FINISHED))
    cell.note("a goal such as Nineveh counts it at once", Window(10, 18), owns(person, VILLAGE["Barracks"]))
    cell.must("it counts when it is finished", Window(18, 150), seen(FINISHED))


TOWER, SENTRY_TOWER, SWORDSMAN, LEGION = 79, 234, 74, 473
SENTRY_TOWERS, LEGIONS = 12, 77  # The technologies.
TOWERS, FOOT = 52, 6  # The classes.


def better_by_technology(cell: Cell) -> None:
    """Goals such as "own 2 Sentry Towers" count the class once the technology is known, because ids may stay (F-0010).

    The notes say which id a trigger sees for one from before the technology, and for one that came after it.
    """
    number, fields = cell.number(LEARNER), cell.whole.fields()
    lines = ((TOWER, SENTRY_TOWER, SENTRY_TOWERS, TOWERS, 4), (SWORDSMAN, LEGION, LEGIONS, FOOT, 10))
    for old, new, technology, group, y in lines:
        _ = cell.put(LEARNER, old, (4, y))
        learn = cell.at(20, f"learn {technology}")
        _ = learn.new_effect.research_technology(
            source_player=number, technology=technology, force_research_technology=1
        )
        x, later = cell.tile(10, y)
        come = cell.at(40, "one more comes")
        _ = come.new_effect.create_object(source_player=number, object_list_unit_id=old, location_x=x, location_y=later)
        for name, area in (("before", cell.around(4, y, 1)), ("after", cell.around(10, y, 1))):
            for kind in (old, new):
                cell.note(f"one from {name} counts as {kind}", Window(50, 60), there(number, kind, area)(1))

        def goal(trigger: Trigger, group: int = group, technology: int = technology) -> None:
            _ = trigger.new_condition.research_technology(source_player=number, technology=technology)
            _ = trigger.new_condition.objects_in_area(
                quantity=2, object_group=group, source_player=number, object_state=FINISHED, **fields
            )

        cell.never(f"the goal for {new} is met too early", Window(5, 38), goal)
        cell.must(f"the goal for {new} is met", Window(40, 80), goal)


def time_begins_again(cell: Cell) -> None:
    """The 2000 years of a Wonder. A variable counts them, and is 0 again when the Wonder falls.

    A trigger that only waits went on from where it was, when it was switched off and on again. The one that counts
    does too, so up to 10 seconds may be there already. A counter that was not set to 0 would be full by second 55.
    """
    done = new_trigger(cell.scenario, "the 30 seconds are over")
    _ = done.new_condition.variable_value(quantity=30, variable=COUNTER, comparison=LARGER_OR_EQUAL)
    counts = new_trigger(cell.scenario, "10 seconds more")
    counts.enabled, counts.looping = False, True
    _ = counts.new_condition.timer(timer=COUNTED_IN)
    _ = counts.new_effect.change_variable(quantity=COUNTED_IN, operation=ADD, variable=COUNTER)
    x, y = cell.tile(5, 5)
    number = cell.number(PERSON)
    _ = done.new_effect.create_object(source_player=number, object_list_unit_id=CLUBMAN, location_x=x, location_y=y)
    for seconds, on in ((10, True), (30, False), (45, True)):
        turn = cell.at(seconds, "switch on" if on else "switch off")
        change = turn.new_effect.activate_trigger if on else turn.new_effect.deactivate_trigger
        _ = change(trigger_id=counts.trigger_id)
        if not on:
            _ = turn.new_effect.change_variable(quantity=0, operation=SET, variable=COUNTER)
    seen = there(number, CLUBMAN, cell.whole)(1)
    cell.never("the time goes on from where it was", Window(5, 60), seen)
    cell.must("the whole time runs again", Window(60, 90), seen)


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
    Entry(
        "one who loses all",
        "A trigger sees a defeat when the last man is dead, and not before",
        (10, 9),
        (LOSER,),
        one_who_loses_all,
    ),
    Entry(
        "end of an alliance",
        "War begins when you make an ally neutral or an enemy, and not before",
        (11, 11),
        (PERSON, TURNCOAT),
        end_of_an_alliance,
    ),
    Entry(
        "better by technology",
        "Towers and swordsmen count for a goal after their technology, whenever they were made",
        (15, 15),
        (LEARNER,),
        better_by_technology,
    ),
    Entry(
        "time begins again",
        "A variable counts the time that something is held, and begins again after a loss",
        (11, 11),
        (PERSON,),
        time_begins_again,
    ),
    Entry("foundation", "A building counts only when it is finished", (14, 11), (PERSON,), foundation),
    Entry("level of difficulty", "A trigger and a script both see the level of the game", (10, 10), (LEVEL,), level),
)
