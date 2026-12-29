"""The one way from a rolled battle to the game. What cannot be written yet is refused here, in a plain sentence."""

from crucible.battle import Battle, Player
from crucible.civs.load import Catalogue, load
from crucible.civs.model import Effect
from crucible.give.able import why_not
from crucible.melee import field_map
from crucible.melee.model import Chosen, Rolled
from crucible.melee.pool import Pool

YOURS = "Britons"  # the civilization that the battle gives you, until mixing chooses it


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


def _yours(for_everyone: tuple[Effect, ...], boons: tuple[Effect, ...]) -> Player:
    # Mixing goes in here: its gifts for your civilization are further effects or pieces of this player.
    return Player(YOURS, 1, (*for_everyone, *boons))


def battle_of(found: Rolled, pool: Pool, mark: int) -> Battle:
    """Return the battle that the game gets for this roll: the players in the order of the card, you first.

    Raises:
        CannotPlayError: a modifier cannot be given.
    """
    catalogue = load()
    spec = field_map.spec(found)
    everyone = _effects(catalogue, pool, found.globals)
    teams = iter(spec.teams[1:])
    ally = (Player(found.ally, next(teams), everyone),) if found.ally else ()
    enemies = tuple(
        Player(each.civ, next(teams), (*everyone, *_effects(catalogue, pool, each.curses))) for each in found.enemies
    )
    you = _yours(everyone, _effects(catalogue, pool, found.boons))
    return Battle(
        seed=found.seed,
        mark=mark,
        players=(you, *ally, *enemies),
        kind=spec.archetype,
        dials=tuple(sorted(spec.dials.items())),
        goal=found.goal,
    )
