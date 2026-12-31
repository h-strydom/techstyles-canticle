"""The one way from a rolled battle to the game. What cannot be written yet is refused here, in a plain sentence."""

from crucible.battle import Battle, Player
from crucible.civs.load import Catalogue, load
from crucible.civs.model import Effect
from crucible.field import NOBODY, YOU, Kind
from crucible.give.able import why_not
from crucible.goals import KING
from crucible.king import KingBonus
from crucible.melee import field_map
from crucible.melee.model import Chosen, Rolled, Side
from crucible.melee.pool import Pool
from crucible.melee.yours import Yours


class CannotPlayError(Exception):
    """This battle cannot be written. The message says why."""


def _effects(catalogue: Catalogue, pool: Pool, chosen: tuple[Chosen, ...]) -> tuple[Effect, ...]:
    """Give the effects of modifiers, each as often as its level."""
    known = {each.id: each.effects for each in pool.modifiers}
    found: list[Effect] = []
    for each in chosen:
        effects = known.get(each.id, ())
        if why_not(catalogue, effects):
            raise CannotPlayError(f"{each.name} cannot be given to the game yet, so roll another battle.")
        found += effects * each.level
    return tuple(found)


def _woods(everyone: tuple[Effect, ...]) -> bool:
    """Say whether the map has trees.

    Raises:
        CannotPlayError: there would be no way to more wood.
    """
    if all(each.do != "no_woods" for each in everyone):
        return True
    if any(each.do == "forbid" and "Market" in each.on for each in everyone):
        raise CannotPlayError("Without trees only the Market gives more wood, so it cannot be forbidden too.")
    return False


def battle_of(found: Rolled, pool: Pool, mark: int, mine: Yours | None = None) -> Battle:
    """Return the battle that the game gets for this roll: the players in the order of the card, you first.

    Raises:
        CannotPlayError: a modifier cannot be given, or two cannot go together.
    """
    catalogue = load()
    spec = field_map.spec(found)
    everyone = _effects(catalogue, pool, found.globals)
    teams = iter(spec.teams[1:])
    ally = (Player(found.ally, next(teams), everyone),) if found.ally else ()
    enemies = tuple(
        Player(each.civ, next(teams), (*everyone, *_effects(catalogue, pool, each.curses))) for each in found.enemies
    )
    mine = mine or Yours()
    you = Player(mine.civ, 1, (*everyone, *_effects(catalogue, pool, found.boons), *mine.effects), mine.commands)
    hunted = found.side is Side.APART and found.goal == KING.id
    return Battle(
        seed=found.seed,
        mark=mark,
        players=(you, *ally, *enemies),
        kind=spec.archetype,
        dials=tuple(sorted(spec.dials.items())),
        goal=found.goal,
        woods=_woods(everyone),
        stands=(
            *((Kind(name.lower()), YOU) for name in mine.builds),
            *((Kind(name.lower()), NOBODY) for name in mine.wild),
        ),
        king_bonus=(pool.king_bonus if hunted else None) or KingBonus(),
    )
