"""The Lost Art: one technology that a civilization goes without, opened by the script.

Who has what is known only for what few have (`civs/data/rare.json`), so only those are to be had. None of it was yet
seen in the game.
"""

from crucible.civs.load import Catalogue
from crucible.civs.model import AGES
from crucible.give.model import Change, Command
from crucible.mixing.model import Mix

# Fewer civilizations have the upgrades of their own unit lines, which are no lost art of the game.
_HAD_BY_AT_LEAST = 5


def arts(catalogue: Catalogue, civ: str) -> tuple[str, ...]:
    """Name the technologies that a civilization can be given as its Lost Art."""
    unique = {each.technology for each in catalogue.pieces.values()}
    return tuple(
        sorted(
            name
            for name, civs in catalogue.rare.items()
            if name in catalogue.technologies
            and name not in unique
            and len(civs) >= _HAD_BY_AT_LEAST
            and civ not in civs
            and (not name.startswith("Elite ") or name == "Elite Cannon Galleon")
        )
    )


def commands_of(catalogue: Catalogue, mix: Mix) -> list[Command]:
    """Open the research of the Lost Art. In the Imperial Age only: a switched on one skips what it requires."""
    if mix.lost not in arts(catalogue, mix.civ):
        return []
    number = catalogue.technologies[mix.lost][0]
    return [Change(AGES.index("imperial"), "cModifyTech", number, "cAttrSetState", 1)]
