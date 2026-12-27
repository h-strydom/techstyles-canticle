"""Tests about parts of the mission scripts that no mission has shown yet: a scout, a Dock, a guard who stands."""

from dataclasses import replace

from ror_missions.conversion import switched
from ror_missions.opponents import general
from ror_missions.settings import Scouting, Settings
from ror_missions.stances import STAND_GROUND
from ror_missions.suite.cell import Cell, Window
from ror_missions.suite.entry import FOE, PERSON, Entry, Part, ours
from ror_missions.suite.seen import any_of, owns, there
from ror_missions.waves import Leader

CLUBMAN, BOWMAN, PRIEST, VILLAGER, SCOUT, STONE_THROWER, SCOUT_SHIP = 281, 4, 125, 83, 448, 280, 539
TOWN_CENTER, OAK = 109, 411
WATER, BEACH, TOOL_AGE = 1, 2, 1
NO_ATTACK = 3
LEVELS = ("standard", "moderate", "hard")
FINDER = ours("Pathfinder")
HARBOUR = Part(replace(ours("Harbour", food=2000, wood=2000).seat, age=TOOL_AGE))


def scout(cell: Cell) -> None:
    """In Discoveries he goes from one Discovery to the next. Here the places are bare."""
    stops = [(20, 4), (20, 18), (4, 18)]
    _ = cell.put(FINDER, SCOUT, (4, 4))
    number = cell.number(FINDER)
    paces = {level: Scouting(first=0.25, waits=0.5) for level in LEVELS}
    cell.runs(FINDER, general(Settings(scouts=paces), Leader(number), [cell.tile(*stop) for stop in stops]))
    first, second, last = (there(number, SCOUT, cell.around(*stop, 2))(1) for stop in stops)
    cell.must("he comes to the first place", Window(15, 60), first)
    cell.must("he waits there", Window(48, 50), first)
    cell.must("he comes to the second place", Window(50, 130), second)
    cell.must("he comes to the last place", Window(80, 220), last)


def dock(cell: Cell) -> None:
    """In Naval Warfare the opponent has two ships and no Dock.

    A computer player builds one only at a beach that he has seen. On a shore of grass none came, and none where nobody
    of his stood near enough to see it.
    """
    cell.ground(WATER, cell.area(18, 0, 37, 23))
    cell.ground(BEACH, cell.area(16, 0, 18, 23))
    _ = cell.put(HARBOUR, TOWN_CENTER, (9, 11))
    _ = cell.put(HARBOUR, VILLAGER, *((13, y) for y in range(8, 14)))
    _ = cell.put(HARBOUR, CLUBMAN, (16, 5), (16, 12), (16, 19))
    _ = cell.put(None, OAK, *((x, y) for x in range(1, 9) for y in (1, 2)))
    number = cell.number(HARBOUR)
    wishes = Settings(town={"villagers": 8, "gather": [0, 100, 0, 0], "builds": {"Dock": 1}}, trains={"Scout Ship": 2})
    cell.runs(HARBOUR, general(wishes, Leader(number)))
    docks = [owns(number, form) for form in switched(("Dock",), "buildings")]
    cell.must("a Dock stands", Window(10, 400), any_of(docks))
    cell.must("a Scout Ship swims", Window(10, 700), owns(number, SCOUT_SHIP))


def stands_still(cell: Cell) -> None:
    """In Skirmish the Raiders do not move. A second man without the order shows whether the order matters."""
    (guard,) = cell.put(FOE, CLUBMAN, (10, 10))
    _ = cell.put(FOE, CLUBMAN, (30, 10))
    walkers = cell.put(PERSON, CLUBMAN, (4, 8), (36, 8))
    order = cell.at(1, "stand still")
    _ = order.new_effect.change_object_stance(
        source_player=cell.number(FOE), selected_object_ids=[guard], attack_stance=STAND_GROUND
    )
    cell.send(20, PERSON, walkers[:1], (18, 8), fight=False)
    cell.send(20, PERSON, walkers[1:], (22, 8), fight=False)
    post = there(cell.number(FOE), CLUBMAN, cell.around(10, 10, 1))(1)
    other = cell.around(30, 10, 1)
    cell.needs(
        "the man without the order leaves his post",
        Window(20, 80),
        lambda trigger: trigger.new_condition.objects_in_area(
            quantity=1, object_list=CLUBMAN, source_player=cell.number(FOE), inverted=1, **other.fields()
        ),
    )
    cell.must("he stands there when a foe has passed", Window(80, 82), post)
    archer = cell.put(PERSON, BOWMAN, (10, 19))
    shot = cell.at(90, "an archer shoots")
    _ = shot.new_effect.task_object(
        source_player=cell.number(PERSON), selected_object_ids=archer, location_object_reference=guard
    )
    cell.note("he stands there under the arrows", Window(100, 102), post)


def converted_thrower(cell: Cell) -> None:
    """In Religion the person wins with the Stone Thrower of the Raiders, and only a Priest can bring it."""
    (thrower,) = cell.put(FOE, STONE_THROWER, (16, 6))
    priest = cell.put(PERSON, PRIEST, (5, 6))
    quiet = cell.at(1, "it does not shoot")
    _ = quiet.new_effect.change_object_stance(
        source_player=cell.number(FOE), selected_object_ids=[thrower], attack_stance=NO_ATTACK
    )
    order = cell.at(10, "convert it")
    _ = order.new_effect.task_object(
        source_player=cell.number(PERSON), selected_object_ids=priest, location_object_reference=thrower
    )
    cell.must(
        "it belongs to the person",
        Window(10, 240),
        lambda trigger: trigger.new_condition.capture_object(unit_object=thrower, source_player=cell.number(PERSON)),
    )


ORDERS = (
    Entry(
        "scout", "A scout of our script goes from one place to the next, and waits at each", (24, 22), (FINDER,), scout
    ),
    Entry("Dock by a script", "Our script builds a Dock and a warship", (38, 24), (HARBOUR,), dock),
    Entry(
        "stands still", "A soldier with the order to stand does not run at a foe", (40, 22), (FOE, PERSON), stands_still
    ),
    Entry("Stone Thrower converted", "A Priest converts a Stone Thrower", (22, 13), (PERSON, FOE), converted_thrower),
)
