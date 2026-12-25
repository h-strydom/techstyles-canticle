"""The maps for the five tries of projects/ror-missions/tries.md. All of it is ours, and nothing comes from a mission.

All times are seconds of the game. The ids are those of Return of Rome, read from the game's own data by the owner's
older editor on build 101.103.57257.
"""

from collections.abc import Callable
from pathlib import Path

from ror_missions.board import SET, Area, Board, around, script
from scenarios.library import Scenario, new_number, new_trigger, saved
from scenarios.rome import Seat

SIZE = 72
ENDING = ".aoe2scenario"

BARRACKS, FORAGE_BUSH, GRANARY, HOUSE, MEDIUM_WALL = 12, 59, 68, 70, 117
SENTRY_TOWER, STORAGE_PIT, TOWN_CENTER, OAK = 234, 562, 109, 349
AXEMAN, CLUBMAN, PRIEST, STONE_THROWER, VILLAGER, WAR_CHEST, FLAG = 531, 281, 125, 280, 83, 44, 600
VILLAGERS = 4  # The class of all villagers. Their id changes with their work.

YOU = Seat("You", "HITTITE-CIV", human=True)


class TargetExistsError(Exception):
    """The file to write is there already."""


def orders_and_a_town() -> Scenario:
    """Try 1: do soldiers obey a trigger while a script of ours runs their town?"""
    town = Seat("Town", "ASSYRIAN-CIV", food=600, wood=500, script=script("town"))
    board = Board(SIZE, [YOU, town])
    _ = board.put(1, TOWN_CENTER, (66, 6))
    _ = board.put(2, TOWN_CENTER, (12, 12))
    _ = board.put(2, VILLAGER, (15, 12), (15, 13), (15, 14), (12, 16))
    _ = board.put(0, FORAGE_BUSH, *((x, y) for x in (18, 19, 20) for y in (11, 12, 13)))
    _ = board.put(0, OAK, *((x, y) for x in range(8, 16) for y in (19, 20, 21)))
    home = Area(0, 0, 32, 32)
    for number, (at, goal) in enumerate(((300, (60, 40)), (480, (30, 62))), start=1):
        there = around(*goal, 6)
        board.count(f"trained {number}", at - 5, 2, CLUBMAN, board.whole)
        board.count(f"sent {number}", at - 5, 2, CLUBMAN, home)
        board.send(at, 2, CLUBMAN, home, goal)
        board.count(f"arrived {number}", at + 120, 2, CLUBMAN, there)
        board.count(f"stayed {number}", at + 170, 2, CLUBMAN, there)
        board.line(f"Order {number}: trained <trained {number}>, at home <sent {number}>")
        board.line(f"Order {number}: arrived <arrived {number}>, stayed <stayed {number}>")
    board.count("houses", 700, 2, HOUSE, board.whole)
    board.count("barracks", 700, 2, BARRACKS, board.whole)
    board.line("Town: houses <houses>, barracks <barracks>, villagers <villagers>, defeated <defeated>")
    _own(board, "villagers", 2, group=VILLAGERS)
    _defeated(board, "defeated", 2)
    board.say(720, "The try is over. Take a picture of the lines.")
    return board.scenario


def garrison() -> Scenario:
    """Try 2: does a garrison sit still, fight back and count as a player?"""
    still = script("still")
    seats = [YOU, Seat("Garrison", "ASSYRIAN-CIV", script=still), Seat("Two Priests", "ASSYRIAN-CIV", script=still)]
    board = Board(SIZE, seats, friends=[(2, 3)])
    _ = board.put(1, TOWN_CENTER, (6, 6))
    (attacker,) = board.put(1, CLUBMAN, (24, 36))
    posts = {"a": (40, 36), "b": (50, 20), "c": (50, 52)}
    for x, y in posts.values():
        _ = board.put(2, CLUBMAN, (x, y), (x, y + 1))
    _ = board.put(2, BARRACKS, (62, 36))
    _ = board.put(2, SENTRY_TOWER, (64, 20), (64, 52))
    _ = board.put(2, MEDIUM_WALL, *((57, y) for y in range(30, 43)))
    _ = board.put(3, PRIEST, (12, 62), (13, 62))
    _ = board.put(3, GRANARY, (18, 66))
    _ = board.put(3, STORAGE_PIT, (18, 58))
    for name, post in posts.items():
        board.count(f"quiet {name}", 300, 2, CLUBMAN, around(*post, 2))
        board.count(f"after {name}", 420, 2, CLUBMAN, around(*post, 2))
    board.count("priests", 300, 3, PRIEST, around(12, 62, 3))
    board.send(310, 1, CLUBMAN, around(24, 36, 4), posts["a"])
    _lost(board, "attacker dead", attacker)
    _defeated(board, "garrison defeated", 2, until=470)
    _defeated(board, "priests defeated", 3, until=470)
    end = new_trigger(board.scenario, "At 480: nobody is left")
    _ = end.new_condition.timer(timer=480)
    for player in (2, 3):
        whole = board.whole
        _ = end.new_effect.kill_object(
            source_player=player, area_x1=whole.x1, area_y1=whole.y1, area_x2=whole.x2, area_y2=whole.y2
        )
    _defeated(board, "all defeated", 2, 3)
    board.line("At 5:00, posts: <quiet a>, <quiet b>, <quiet c>. Priests: <priests>")
    board.line("At 7:00, posts: <after a>, <after b>, <after c>. Attacker dead: <attacker dead>")
    board.line("Defeated before 7:50: garrison <garrison defeated>, priests <priests defeated>")
    board.line("Defeated after 8:00: <all defeated>")
    board.say(540, "The mission goes on after the last enemy. The try is over: take a picture of the lines.")
    return board.scenario


def stolen_villager() -> Scenario:
    """Try 3: can a stolen villager found a town in the Stone Age? A person plays it."""
    you = Seat("You", "HITTITE-CIV", human=True, food=1000, wood=1000)
    board = Board(SIZE, [you, Seat("Village", "ASSYRIAN-CIV", script=script("still"))])
    _ = board.put(1, PRIEST, (14, 30), (14, 32))
    _ = board.put(1, GRANARY, (8, 24))
    _ = board.put(1, STORAGE_PIT, (8, 38))
    _ = board.put(2, VILLAGER, (24, 30), (24, 32), (26, 30), (26, 32))
    _ = board.put(2, TOWN_CENTER, (56, 32))
    _own(board, "villagers", 1, group=VILLAGERS)
    for name, kind in (("town centers", TOWN_CENTER), ("houses", HOUSE), ("barracks", BARRACKS)):
        _own(board, name, 1, kind=kind)
    board.line("Yours, the most so far: villagers <villagers>, town centers <town centers>")
    board.line("Yours, the most so far: houses <houses>, barracks <barracks>")
    board.say(5, "Convert a villager. Then build a Town Center, a House and a Barracks, and train a villager.")
    return board.scenario


def war_chest() -> Scenario:
    """Try 4: how does a War Chest behave? A person plays it."""
    board = Board(SIZE, [YOU, Seat("Guards", "ASSYRIAN-CIV", script=script("still"))])
    _ = board.put(1, TOWN_CENTER, (6, 6))
    _ = board.put(1, CLUBMAN, (12, 20), (12, 21), (12, 22), (12, 23))
    (chest,) = board.put(2, WAR_CHEST, (36, 20))
    _ = board.put(2, CLUBMAN, (38, 20), (60, 60), (61, 60), (62, 60))
    _ = board.put(2, TOWN_CENTER, (64, 64))
    goal = around(10, 54, 4)
    _ = board.put(1, FLAG, (goal.x1, goal.y1), (goal.x1, goal.y2), (goal.x2, goal.y1), (goal.x2, goal.y2))
    _own(board, "ours", 1, kind=WAR_CHEST)
    _lost(board, "destroyed", chest)
    arrived = new_trigger(board.scenario, "The chest is in the area")
    _ = arrived.new_condition.bring_object_to_area(
        unit_object=chest, area_x1=goal.x1, area_y1=goal.y1, area_x2=goal.x2, area_y2=goal.y2
    )
    _ = arrived.new_effect.change_variable(quantity=1, operation=SET, variable=new_number(board.scenario, "in area"))
    board.send(480, 2, CLUBMAN, around(61, 60, 4), (10, 54))
    board.count("theirs again", 660, 2, WAR_CHEST, board.whole)
    board.line("Chest: ours <ours>, in the area <in area>, destroyed <destroyed>, theirs at 11:00 <theirs again>")
    board.say(5, "Kill the guard, take the chest and bring it between the flags before 8:00. Try to attack it too.")
    board.say(480, "Three guards come for the chest. Leave it alone at the flags.")
    return board.scenario


def closed_wall() -> Scenario:
    """Try 5: can an army on trigger orders open a closed wall?"""
    board = Board(SIZE, [YOU, Seat("Siege", "ASSYRIAN-CIV", script=script("still"))])
    line = 30
    wall = board.put(1, MEDIUM_WALL, *((x, line) for x in range(SIZE)))
    middle = SIZE // 2
    goal = (middle, 52)
    _ = board.put(1, TOWN_CENTER, (6, 66))
    _ = board.put(1, HOUSE, goal)
    _ = board.put(2, TOWN_CENTER, (middle, 6))
    throwers = board.put(2, STONE_THROWER, (middle - 1, 16), (middle + 1, 16))
    axemen = board.put(2, AXEMAN, *((x, 14) for x in range(middle - 3, middle + 3)))
    scenario = board.scenario
    siege = new_trigger(scenario, "At 30: break the wall")
    _ = siege.new_condition.timer(timer=30)
    _ = siege.new_effect.task_object(
        source_player=2, selected_object_ids=throwers, location_object_reference=wall[middle]
    )
    through = new_trigger(scenario, "The piece fell: go through")
    _ = through.new_condition.destroy_object(unit_object=wall[middle])
    _ = through.new_effect.attack_move(
        source_player=2, selected_object_ids=axemen, location_x=goal[0], location_y=goal[1]
    )
    _lost(board, "wall open", wall[middle])
    board.count("axemen inside", 240, 2, AXEMAN, Area(0, line + 1, SIZE - 1, SIZE - 1))
    board.line("Wall open: <wall open>. Axemen inside at 4:00: <axemen inside> of 6")
    board.say(250, "The try is over. Take a picture of the line.")
    return scenario


def _own(board: Board, name: str, player: int, *, kind: int | None = None, group: int | None = None) -> None:
    """Note the most that a player ever had of a kind, up to 10."""
    variable = new_number(board.scenario, name)
    for amount in range(1, 11):
        step = new_trigger(board.scenario, f"{name}: {amount}")
        _ = step.new_condition.own_objects(quantity=amount, object_list=kind, object_group=group, source_player=player)
        _ = step.new_effect.change_variable(quantity=amount, operation=SET, variable=variable)


def _lost(board: Board, name: str, thing: int) -> None:
    note = new_trigger(board.scenario, name)
    _ = note.new_condition.destroy_object(unit_object=thing)
    _ = note.new_effect.change_variable(quantity=1, operation=SET, variable=new_number(board.scenario, name))


def _defeated(board: Board, name: str, *players: int, until: int | None = None) -> None:
    """Note when all these players are defeated, and stop looking at a time."""
    note = new_trigger(board.scenario, name)
    for player in players:
        _ = note.new_condition.player_defeated(source_player=player)
    _ = note.new_effect.change_variable(quantity=1, operation=SET, variable=new_number(board.scenario, name))
    if until is not None:
        stop = new_trigger(board.scenario, f"{name}: stop looking")
        _ = stop.new_condition.timer(timer=until)
        _ = stop.new_effect.deactivate_trigger(trigger_id=note.trigger_id)


TRIES: dict[int, Callable[[], Scenario]] = {
    1: orders_and_a_town,
    2: garrison,
    3: stolen_villager,
    4: war_chest,
    5: closed_wall,
}


def make(number: int, folder: Path) -> Path:
    """Save the map of a try in a folder. It never writes over a file."""
    target = folder / f"canticle-try-{number}{ENDING}"
    if target.exists():
        raise TargetExistsError(f"{target} exists already. Remove it, or name another folder.")
    folder.mkdir(parents=True, exist_ok=True)
    saved(TRIES[number](), target)
    return target
