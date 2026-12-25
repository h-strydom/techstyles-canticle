"""Tests about soldiers: who obeys, who stays, who opens a wall, and who leaves a fire."""

from collections.abc import Callable

from ror_missions.suite.cell import Cell, Window
from ror_missions.suite.entry import FOE, FRIEND, PERSON, Entry, Part, ours
from ror_missions.suite.seen import (
    VILLAGERS,
    any_of,
    defeated,
    destroyed,
    group_there,
    has,
    hurt,
    nobody_there,
    owns,
    there,
)
from scenarios.rome import Seat

BARRACKS, TOWN_CENTER, HOUSE, FORAGE_BUSH, OAK, STORAGE_PIT, SENTRY_TOWER = 12, 109, 70, 59, 411, 562, 234
MEDIUM_WALL = 117
CLUBMAN, AXEMAN, BOWMAN, CHARIOT_ARCHER, STONE_THROWER, VILLAGER = 281, 531, 4, 5, 280, 83
WOOD, FULL_HEALTH = 1, 25  # What a player has, and the hit points of a villager.

TOWN = ours("Town", "town", food=600, wood=500)
NO_AI = Part(Seat("No AI", "ASSYRIAN-CIV", without_ai=True))
EMPTY = ours("Empty script", "empty")
GUARD = ours("Guard script")
BREAKER = ours("Breaker", "breaker")
UNDER_TOWER, UNDER_ARCHERS = ours("Under a tower", "workers"), ours("Under archers", "workers")
HARASSER = ours("Harasser", "harasser")


def orders_beside_a_town(cell: Cell) -> None:
    """Send half of the soldiers away and home, and then all, while a script of ours runs their town."""
    town = cell.number(TOWN)
    _ = cell.put(TOWN, TOWN_CENTER, (8, 8))
    _ = cell.put(TOWN, VILLAGER, (12, 8), (12, 9), (12, 10), (8, 12))
    _ = cell.put(None, FORAGE_BUSH, *((x, y) for x in (14, 15, 16) for y in (6, 7, 8)))
    _ = cell.put(None, OAK, *((x, y) for x in range(4, 12) for y in (15, 16, 17)))
    home, first, second = cell.area(0, 0, 24, 24), cell.around(42, 12, 6), cell.around(12, 40, 6)
    before, away, back = there(town, CLUBMAN, home), there(town, CLUBMAN, first), there(town, CLUBMAN, second)
    cell.needs("4 soldiers at 4:55", Window(290, 295), before(4))
    for seconds, start, goal, most in (
        (300, home, (42, 12), 2),
        (480, first, (14, 21), None),
        (720, home, (12, 40), None),
    ):
        order = cell.at(seconds, f"go to {goal}")
        x, y = cell.tile(*goal)
        _ = order.new_effect.attack_move(
            source_player=town,
            object_list_unit_id=CLUBMAN,
            location_x=x,
            location_y=y,
            max_units_affected=most,
            **start.fields(),
        )
    cell.spoils("more than 2 went", Window(420, 422), away(3))
    cell.must("half go and stay there", Window(420, 422), away(2))
    cell.must("the others stay at home", Window(420, 422), before(2))
    cell.exactly("they leave the goal", 600, 0, away)
    cell.must("they come home", Window(600, 602), before(4))
    cell.must("the town trains 5 or more", Window(700, 715), before(5))
    cell.must("5 go", Window(840, 842), back(5))
    cell.must("they stay there", Window(890, 892), back(5))


def _garrison(garrison: Part) -> Callable[[Cell], None]:
    def build(cell: Cell) -> None:
        number = cell.number(garrison)
        _ = cell.put(garrison, CLUBMAN, (16, 12), (16, 13))
        far = cell.put(garrison, CLUBMAN, (26, 4), (26, 5))
        _ = cell.put(garrison, BARRACKS, (30, 14))
        _ = cell.put(garrison, SENTRY_TOWER, (31, 21))
        (attacker,) = cell.put(PERSON, CLUBMAN, (3, 12))
        first, second = there(number, CLUBMAN, cell.around(16, 12, 3)), there(number, CLUBMAN, cell.around(26, 4, 3))
        for seconds in (120, 295):
            cell.exactly(f"post 1 stays until {seconds}", seconds, 2, first)
            cell.exactly(f"post 2 stays until {seconds}", seconds, 2, second)
        cell.send(300, PERSON, [attacker], (16, 12))
        cell.must("the attacker dies", Window(300, 420), destroyed(attacker))
        cell.exactly("post 2 does not run to help", 420, 2, second)
        cell.must("post 1 is back at its place", Window(440, 480), first(1))
        cell.send(500, garrison, far, (10, 20))
        cell.must(
            "post 2 goes where a trigger sends it", Window(500, 570), there(number, CLUBMAN, cell.around(10, 20, 3))(2)
        )
        cell.never("the player is defeated", Window(5, 600), defeated(number))

    return build


def _closed_wall(cell: Cell, attackers: Part, kinds: tuple[tuple[int, int], ...]) -> tuple[list[list[int]], list[int]]:
    """Put a House in a closed ring of walls, and an army outside of it. Return the army by kind, and the ring."""
    ring = [(x, y) for x in range(16, 27) for y in range(6, 17) if x in (16, 26) or y in (6, 16)]
    wall = cell.put(PERSON, MEDIUM_WALL, *ring)
    _ = cell.put(PERSON, HOUSE, (22, 11))
    army = [
        cell.put(attackers, kind, *((4 + row, 9 + each) for each in range(many)))
        for row, (kind, many) in enumerate(kinds)
    ]
    return army, wall


SIEGE = ((STONE_THROWER, 2), (AXEMAN, 6))


def wall_by_trigger(cell: Cell) -> None:
    (throwers, axemen), wall = _closed_wall(cell, FOE, SIEGE)
    piece = wall[5]
    order = cell.at(30, "break the wall")
    _ = order.new_effect.task_object(
        source_player=cell.number(FOE), selected_object_ids=throwers, location_object_reference=piece
    )
    through = cell.when("the piece fell", destroyed(piece))
    x, y = cell.tile(20, 11)
    _ = through.new_effect.attack_move(
        source_player=cell.number(FOE), selected_object_ids=axemen, location_x=x, location_y=y
    )
    cell.must("the piece of the wall falls", Window(30, 180), destroyed(piece))
    cell.must("a soldier is inside", Window(30, 240), there(cell.number(FOE), AXEMAN, cell.area(17, 7, 25, 15))(1))


def wall_without_an_order(cell: Cell) -> None:
    """Demand what nobody does. The suite is only worth something when this comes out as failed."""
    _, wall = _closed_wall(cell, FOE, ((AXEMAN, 6),))  # They see 4 tiles far, so nothing tempts them.
    cell.must("the wall falls, though nobody was sent", Window(30, 240), destroyed(wall[5]))


def soldier_who_stands(cell: Cell) -> None:
    """Forbid what is true all the time. It shows that the game sees something at all."""
    _ = cell.put(PERSON, CLUBMAN, (4, 4))
    cell.never("a soldier stands there", Window(10, 30), there(cell.number(PERSON), CLUBMAN, cell.whole)(1))


def wall_by_script(cell: Cell) -> None:
    _ = _closed_wall(cell, BREAKER, SIEGE)
    _ = cell.put(BREAKER, BARRACKS, (3, 18))
    number = cell.number(BREAKER)
    inside = cell.area(17, 7, 25, 15)
    cell.must("a soldier is inside after 3 minutes", Window(60, 240), there(number, AXEMAN, inside)(1))


def _fire(workers_of: Part, shooter: int, many: int) -> Callable[[Cell], None]:
    def build(cell: Cell) -> None:
        workers = cell.number(workers_of)
        _ = cell.put(workers_of, TOWN_CENTER, (6, 14))
        _ = cell.put(workers_of, STORAGE_PIT, (18, 14))
        villagers = cell.put(workers_of, VILLAGER, *((17, y) for y in range(17, 23)))
        # Two woods: the near one gets under fire, and the other one lies behind the town.
        _ = cell.put(None, OAK, *((x, y) for x in (21, 22, 23) for y in range(11, 18)))
        _ = cell.put(None, OAK, *((x, y) for x in range(2, 9) for y in (20, 21)))
        near, group = cell.area(17, 8, 27, 23), VILLAGERS
        cell.needs("they cut wood", Window(20, 95), has(workers, WOOD, 10))
        cell.needs("4 are at the near wood", Window(90, 95), group_there(workers, group, near)(4))
        # From here a tower reaches the side of the wood where they stand, and not the town.
        x, y = (26, 14) if shooter == SENTRY_TOWER else (31, 14)
        for each in range(many):
            fire = cell.at(100, "the fire begins")
            place = cell.tile(x, y + each)
            _ = fire.new_effect.create_object(
                source_player=cell.number(PERSON), object_list_unit_id=shooter, location_x=place[0], location_y=place[1]
            )
        if shooter != SENTRY_TOWER:
            order = cell.at(102, "shoot at the villagers")
            goal = cell.tile(26, 14)
            _ = order.new_effect.attack_move(
                source_player=cell.number(PERSON),
                object_list_unit_id=shooter,
                location_x=goal[0],
                location_y=goal[1],
                **cell.around(x, y, 5).fields(),
            )
        cell.needs("somebody is hit", Window(100, 160), any_of([hurt(each, FULL_HEALTH) for each in villagers]))
        cell.must("they leave the wood", Window(105, 180), nobody_there(workers, group, near))
        cell.exactly("they stay away", 200, 0, group_there(workers, group, near))
        cell.must("4 are alive after 3 minutes", Window(280, 282), group_there(workers, group, cell.whole)(4))
        cell.must(
            "2 are at the other wood",
            Window(200, 282),
            group_there(workers, group, cell.area(0, 18, 11, 28))(2),
        )

    return build


def harasser(cell: Cell) -> None:
    """Let three Clubmen run after two Chariot Archers, who should shoot and never stand still beside them."""
    _ = cell.put(HARASSER, CHARIOT_ARCHER, (22, 14), (22, 16))
    _ = cell.put(HARASSER, BARRACKS, (41, 26))
    chasers = cell.put(PERSON, CLUBMAN, (6, 14), (6, 15), (6, 16))
    cell.send(20, PERSON, chasers, (22, 15))
    for seconds in (40, 60, 80):
        cell.send(seconds, PERSON, chasers, (30, 15))
    number = cell.number(HARASSER)
    cell.must("a Clubman dies", Window(20, 180), any_of([destroyed(each) for each in chasers]))
    cell.must("both Chariot Archers live", Window(180, 182), there(number, CHARIOT_ARCHER, cell.whole)(2))


def neutral_players(cell: Cell) -> None:
    ours_, theirs = cell.put(FOE, CLUBMAN, (4, 5)), cell.put(FRIEND, CLUBMAN, (6, 5))
    cell.send(20, FOE, ours_, (5, 5), fight=False)
    for one in (*ours_, *theirs):
        cell.never("somebody dies", Window(5, 180), destroyed(one))
    cell.must("both keep their owner", Window(180, 182), owns(cell.number(FRIEND), CLUBMAN))


SAME = "A garrison without villagers stays, fights back, returns, obeys a trigger and stays in the game"

FIGHTS = (
    Entry(
        "orders beside a town",
        "Soldiers obey triggers while a script of ours runs their town",
        (50, 48),
        (TOWN,),
        orders_beside_a_town,
    ),
    *(
        Entry(f"garrison, {what}", f"{SAME}, {what}", (36, 26), (PERSON, part), _garrison(part), ((PERSON, part),))
        for part, what in ((NO_AI, "no AI"), (EMPTY, "empty script"), (GUARD, "guard script"))
    ),
    Entry(
        "wall, by trigger",
        "An army on orders of triggers opens a closed wall and goes in",
        (30, 22),
        (PERSON, FOE),
        wall_by_trigger,
    ),
    Entry(
        "wall, by our script",
        "An army of our script opens a closed wall and goes in",
        (30, 22),
        (PERSON, BREAKER),
        wall_by_script,
        ((PERSON, BREAKER),),
    ),
    Entry(
        "wall, no order (must FAIL)",
        "The suite finds a failure",
        (30, 22),
        (PERSON, FOE),
        wall_without_an_order,
        broken=True,
    ),
    Entry(
        "soldier who stands (must FAIL)",
        "The suite sees what is there",
        (9, 9),
        (PERSON,),
        soldier_who_stands,
        broken=True,
    ),
    Entry(
        "villagers under a tower",
        "Villagers leave the fire of a tower for another wood",
        (40, 30),
        (PERSON, UNDER_TOWER),
        _fire(UNDER_TOWER, SENTRY_TOWER, 1),
        ((PERSON, UNDER_TOWER),),
    ),
    Entry(
        "villagers under archers",
        "Villagers leave the fire of archers for another wood",
        (40, 30),
        (PERSON, UNDER_ARCHERS),
        _fire(UNDER_ARCHERS, BOWMAN, 3),
        ((PERSON, UNDER_ARCHERS),),
    ),
    Entry(
        "harasser",
        "Chariot Archers of our script shoot and keep their distance",
        (46, 30),
        (PERSON, HARASSER),
        harasser,
        ((PERSON, HARASSER),),
    ),
    Entry(
        "neutral players",
        "Soldiers of two neutral players leave each other alone",
        (12, 10),
        (FOE, FRIEND),
        neutral_players,
    ),
)
