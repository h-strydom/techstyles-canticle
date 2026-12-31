"""Whether a battle of a run can be put into the game: its map, its script and the places of its units.

A run shows all five battles before it starts, and a battle that could never be made would block it.
"""

from crucible.maps.make import NoMapError
from crucible.melee.battle_of import CannotPlayError, battle_of
from crucible.melee.model import Rolled
from crucible.melee.pool import Pool
from crucible.melee.yours import Yours
from crucible.places import NoRoomError
from crucible.scenario_gifts import given

_A_MARK = 1  # of no load: nothing is written


def build(found: Rolled, pool: Pool, mine: Yours) -> None:
    """Make all of a battle that can fail, and write nothing.

    Raises:
        CannotPlayError: a modifier cannot be given, or two cannot go together.
        NoMapError: no map of its seed passes the checks.
        NoRoomError: the units that a player starts with have no room.
    """
    battle = battle_of(found, pool, _A_MARK, mine)
    _ = given(battle, battle.field())


FAILURES = (CannotPlayError, NoMapError, NoRoomError)
