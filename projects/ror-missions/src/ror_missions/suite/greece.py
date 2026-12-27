"""Tests about the parts of the mission scripts that Glory of Greece needs and that nobody has seen in the game.

An opponent builds a Wonder when a trigger tells him, trains what a technology has
made better, and sends the soldiers of one camp before those of the next.
"""

from dataclasses import replace

from ror_missions.opponents import general
from ror_missions.settings import Attack, Settings
from ror_missions.signals import WONDER_FALLEN, signal
from ror_missions.suite.cell import Cell, Step, Window
from ror_missions.suite.entry import PERSON, Entry, Part, ours
from ror_missions.suite.seen import any_of, lacks, owns, there
from ror_missions.waves import Leader

CLUBMAN, AXEMAN, BOWMAN, VILLAGER, TRIREME = 281, 531, 4, 83, 442
HOUSE, TOWN_CENTER, BARRACKS, DOCK, STONE_MINE, WONDER = 70, 109, 12, 45, 102, 276
OAK, GOLD = 411, 3
WATER, IRON_AGE = 1, 3
BATTLE_AXE, WAR_SHIPS, TRIREMES = 63, 5, 7  # Technologies of the game's data.
LEVELS = ("standard", "moderate", "hard")

WONDERER = Part(replace(ours("Wonderer", food=1000, wood=1000).seat, gold=1000, stone=850, age=IRON_AGE))
DRILLER = Part(replace(ours("Driller", food=2000, wood=2000).seat, age=1))
ADMIRAL = Part(replace(ours("Admiral", food=2000, wood=2000).seat, age=IRON_AGE))
COLUMN = ours("Column")
EASTWARD, WESTWARD = ours("Eastward"), ours("Westward")


def _same_pace(wishes: Attack) -> Settings:
    """Make an attack that is the same on every level."""
    return Settings(attack=wishes, levels=dict.fromkeys(LEVELS, wishes))


def wonder_when_told(cell: Cell) -> None:
    """In Alexander the Great the next Wonder comes when the one before has fallen. 150 stone are missing.

    It also settles what the script counts. It gives up once it counts a Wonder. Should that count one that is only
    ordered and not yet placed, he stops saving too early, and the line that asks for a begun Wonder can fail.

    A trigger counts a building only when it is finished, and a Wonder takes longer than the test. But he pays for it
    when he begins, and nothing else here costs gold.
    """
    _ = cell.put(WONDERER, TOWN_CENTER, (6, 6))
    _ = cell.put(WONDERER, VILLAGER, *((x, 10) for x in range(3, 13)))
    _ = cell.put(None, OAK, *((x, y) for x in range(2, 14) for y in (1, 2)))  # Houses and farms take his wood.
    _ = cell.put(None, STONE_MINE, *((x, y) for x in (40, 41) for y in (22, 23, 24)))
    number = cell.number(WONDERER)
    plan = Settings(
        town={"villagers": 12, "gather": [50, 50, 0, 0], "wonder": {"after": 1, "wait": 0.5, "latest": 100}}
    )
    cell.runs(WONDERER, general(plan, Leader(number)))
    told = cell.at(60, "the Wonder before his has fallen")
    _ = told.new_effect.ai_script_goal(ai_script_goal=signal(WONDER_FALLEN, number))
    cell.never("he builds before he is told", Window(2, 60), lacks(number, GOLD, 1000))
    cell.must("his Wonder is begun", Window(60, 900), lacks(number, GOLD, 1000))


def trains_after_an_upgrade(cell: Cell) -> None:
    """A script asks by the first id. After Battle Axe the men are Axemen."""
    _ = cell.put(DRILLER, TOWN_CENTER, (5, 6))
    _ = cell.put(DRILLER, BARRACKS, (13, 6))
    number = cell.number(DRILLER)
    research = cell.at(1, "Battle Axe")
    _ = research.new_effect.research_technology(source_player=number, technology=BATTLE_AXE)
    cell.runs(DRILLER, general(Settings(trains={"Clubman": 3}), Leader(number)))
    cell.must("3 new soldiers come", Window(10, 300), any_of([owns(number, AXEMAN, 3), owns(number, CLUBMAN, 3)]))


def trains_a_trireme(cell: Cell) -> None:
    """In The Siege of Athens the Spartans have every technology. A script gets a Trireme by asking for the Scout Ship.

    By its own id none came: the Dock stood idle for 5 minutes.
    """
    cell.ground(WATER, cell.area(10, 0, 21, 13))
    _ = cell.put(ADMIRAL, TOWN_CENTER, (4, 6))
    _ = cell.put(ADMIRAL, DOCK, (12, 6))
    number = cell.number(ADMIRAL)
    for technology in (WAR_SHIPS, TRIREMES):
        research = cell.at(1 + technology, f"technology {technology}")
        _ = research.new_effect.research_technology(source_player=number, technology=technology)
    cell.runs(ADMIRAL, general(Settings(trains={"Scout Ship": 1}), Leader(number)))
    cell.must("a Trireme swims", Window(15, 300), owns(number, TRIREME))


def nearest_first(cell: Cell) -> None:
    """In The Siege of Athens one Spartan camp marches after the other.

    The far men stand on the map first, and are more of one class than the wave takes. So a search that stops at the
    size of the wave misses the near ones.
    """
    _ = cell.put(COLUMN, CLUBMAN, *((x, y) for x in (4, 5, 6) for y in (6, 7)))
    _ = cell.put(COLUMN, CLUBMAN, (20, 6), (20, 7))
    _ = cell.put(COLUMN, BOWMAN, (21, 6), (21, 7))
    number = cell.number(COLUMN)
    wishes = Attack(first=0.25, pause=30, size=[4, 4], at=["houses"], nearest=True)
    cell.runs(COLUMN, general(_same_pace(wishes), Leader(number, cell.tile(40, 7))))
    goal = cell.area(30, 0, 43, 13)
    cell.must("the near Clubmen leave", Window(15, 200), there(number, CLUBMAN, goal)(2))
    cell.must("the near Bowmen leave", Window(15, 200), there(number, BOWMAN, goal)(2))
    cell.must("the far ones stay", Window(90, 92), there(number, CLUBMAN, cell.area(0, 0, 9, 13))(6))


def waves_meet(cell: Cell) -> None:
    """Two enemies of each other march for the person, as every opponent does, and their ways cross.

    Their scripts look for targets of the person only. So the line shows whether their men walk past each other.
    """
    for part, start, goal in ((EASTWARD, 4, 39), (WESTWARD, 39, 4)):
        _ = cell.put(part, CLUBMAN, *((x, y) for x in (start, start + 1) for y in (3, 4)))
        number = cell.number(part)
        wishes = Attack(first=0.25, pause=30, size=[4, 4], at=["farms"])
        cell.runs(part, general(_same_pace(wishes), Leader(number, cell.tile(goal, 3))))
        away = cell.area(8, 0, 44, 7) if start < goal else cell.area(0, 0, 36, 7)
        cell.needs(f"the men of {part.seat.name} set off", Window(15, 90), there(number, CLUBMAN, away)(1))
    fallen = any_of([_lost_one(cell.number(part)) for part in (EASTWARD, WESTWARD)])
    cell.note("one of them fell", Window(15, 120), fallen)
    cell.must("one of them falls", Window(15, 120), fallen)


def _lost_one(player: int) -> Step:
    """Fewer than the 4 Clubmen are left."""
    return lambda trigger: trigger.new_condition.own_fewer_objects(
        quantity=3, object_list=CLUBMAN, source_player=player
    )


GREECE = (
    Entry(
        "Wonder when told",
        "Our script builds a Wonder when a trigger tells it, and fetches the stone for it",
        (44, 28),
        (WONDERER,),
        wonder_when_told,
    ),
    Entry(
        "train after upgrade",
        "Our script trains by the first id after an upgrade",
        (20, 14),
        (DRILLER,),
        trains_after_an_upgrade,
    ),
    Entry(
        "train a Trireme",
        "Our script trains a Trireme where every technology is known",
        (22, 14),
        (ADMIRAL,),
        trains_a_trireme,
    ),
    Entry(
        "nearest first",
        "A wave takes the soldiers who are nearest to where it goes",
        (44, 14),
        (COLUMN,),
        nearest_first,
    ),
    Entry(
        "waves meet",
        "Waves of two enemies that run into each other fight",
        (45, 8),
        (PERSON, EASTWARD, WESTWARD),
        waves_meet,
        ((PERSON, EASTWARD), (PERSON, WESTWARD), (EASTWARD, WESTWARD)),
    ),
)
