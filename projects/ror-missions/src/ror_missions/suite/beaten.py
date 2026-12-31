"""A map that a person plays: a beaten opponent sends all who are left once, and gives up when they have fallen (#4338).

Not part of the whole suite, because it asks you to fight. `suite --test beaten` saves it.
"""

from ror_missions.gives_up import announce, rules_for, told_as
from ror_missions.opponents import general
from ror_missions.settings import Attack, Settings
from ror_missions.suite.cell import Cell, Window
from ror_missions.suite.entry import PERSON, Entry, ours
from ror_missions.suite.seen import defeated, there
from ror_missions.waves import Leader

CLUBMAN, AXEMAN, HOUSE, BARRACKS = 281, 46, 70, 12
BEATEN = ours("Beaten warband")


def last_attack(cell: Cell) -> None:
    """He has no Town Center and no villager, a Barracks and twelve Clubmen, and no wave of his is due for long."""
    number = cell.number(BEATEN)
    _ = cell.put(BEATEN, BARRACKS, (4, 4))
    _ = cell.put(BEATEN, CLUBMAN, *((x, y) for x in (8, 10) for y in range(6, 12)))
    _ = cell.put(PERSON, HOUSE, (40, 10))
    _ = cell.put(PERSON, AXEMAN, *((34, y) for y in range(4, 18)))
    pace = Attack(first=40, pause=40, size=[5, 5])
    wishes = Settings(
        trains={"Clubman": 12},
        attack={**pace, "at": ["buildings"]},
        levels={"standard": pace, "moderate": pace, "hard": pace},
    )
    quits = rules_for(wishes, number, fed=False, economy=True)
    cell.runs(BEATEN, f"{general(wishes, Leader(number, cell.tile(40, 10)))}\n{quits}\n")
    announce(cell.scenario, cell.number(PERSON), number, told_as(BEATEN.seat.name))
    text = "Wait. At minute 5 all twelve of his come at once. Fight them: he gives up when two or fewer are left."
    _ = cell.at(3, "say what to do").new_effect.display_instructions(source_player=1, display_time=60, message=text)
    cell.never("he gives up before minute 5", Window(5, 295), defeated(number))
    cell.must("his men come to you", Window(300, 420), there(number, CLUBMAN, cell.around(34, 10, 8))(8))
    cell.needs("he is out once they have fallen", Window(300, 1200), defeated(number))


ENTRY = Entry(
    "beaten: one last attack",
    "a beaten enemy sends all once and then gives up",
    (48, 22),
    (PERSON, BEATEN),
    last_attack,
    ((PERSON, BEATEN),),
)
