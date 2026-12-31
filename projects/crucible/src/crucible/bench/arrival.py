"""Writes a battle of the Grand Melee with your changed civilization, and a script that looks whether it arrived.

The battle goes the way of the app to the scenario, without modifiers, against one player. Then you get a Castle
beside your start, and the script reads it as in a castle match: whether the borrowed unit can be trained and gets
its Elite form. It proves no piece, as there is nothing to compare with. The computer players stand still.
"""

from pathlib import Path

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.players import PlayerId  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.bench import castle, castle_script
from crucible.bench.castle import BORROWED, BY_ITSELF, CastlePlan, Holder
from crucible.civs.load import Catalogue
from crucible.field import YOU, Field
from crucible.give import elite
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Enemy, Rolled, Side
from crucible.melee.pool import Pool
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.yours import yours
from crucible.mixing.model import Mix, Mixing, Swap
from crucible.mixing.stock import unproven
from crucible.places import closed_to, free_square
from crucible.scenario_file import write as write_battle
from scenarios.library import Scenario
from scenarios.rome import Spot, place

_SEED = 1
_ROOM = 6  # tiles each way: a Castle and a tile around it
_YOURS = "Britons"


def _mixed(catalogue: Catalogue, key: str) -> Mixing:
    own = next(k for k, p in catalogue.pieces.items() if p.civ == _YOURS and p.slot == "unit")
    return Mixing(_YOURS, (Mix(_YOURS, swaps=(Swap(own, key),)),))


def write(catalogue: Catalogue, key: str, path: Path, mark: int) -> CastlePlan:
    """Save the battle and give the plan that reads its result.

    Raises:
        UndeliverableError: a castle match cannot try this unit.
    """
    unit = castle.unit_of(catalogue, key)
    role = BY_ITSELF if elite.WAY == elite.BY_ITSELF else BORROWED  # as the battle gives it
    holder = Holder(YOU, role, _YOURS.upper(), (key,))
    proven = castle.subject(catalogue, YOU, key, "normal", castle.way_of(role))
    found = CastlePlan(path.stem, mark, (unit,), (holder,), (proven,))
    rolled = Rolled(1, _SEED, DIFFICULTIES[0], 0, Side.APART, (Enemy("Franks"),))
    battle = battle_of(rolled, Pool(), mark, yours(_mixed(catalogue, key), unproven(catalogue)))

    def probe(scenario: Scenario, field: Field) -> None:
        start = next(thing for thing in field.things if thing.player == YOU)
        x, y = free_square(closed_to(field, start), field.size, start, _ROOM)
        height = field.heights[y * field.size + x] if field.heights else 0
        _ = place(scenario, YOU, BuildingInfo.CASTLE.ID, Spot(x + _ROOM // 2, y + _ROOM // 2, height))
        for number in battle.enemies():
            scenario.player_manager.players[PlayerId(number)].set_none_ai()
        scenario.xs_manager.add_script(xs_string=castle_script.script(found))

    write_battle(battle, path, probe)
    return found
