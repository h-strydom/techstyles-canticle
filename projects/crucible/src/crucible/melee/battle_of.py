"""The one way from a rolled battle to the game. What cannot be written yet is refused here, in a plain sentence."""

from dataclasses import replace

from crucible import lore
from crucible.battle import Battle, Player
from crucible.civs.load import Catalogue, load
from crucible.civs.model import Effect
from crucible.field import NOBODY, YOU, Kind
from crucible.give.able import why_not
from crucible.give.commands import numbers_of
from crucible.give.later import concrete
from crucible.give.model import Change, Command
from crucible.goals import KING
from crucible.king import KingBonus
from crucible.melee import field_map
from crucible.melee.model import Chosen, Rolled, Side
from crucible.melee.pool import Pool
from crucible.melee.yours import Yours, castle_units


class CannotPlayError(Exception):
    """This battle cannot be written. The message says why."""


def _effects(catalogue: Catalogue, pool: Pool, chosen: tuple[Chosen, ...]) -> tuple[Effect, ...]:
    """Give the effects of modifiers, each as often as its level."""
    known = {each.id: each for each in pool.modifiers}
    found: list[Effect] = []
    for each in chosen:
        modifier = known.get(each.id)
        effects = modifier.effects if modifier else ()
        if why_not(catalogue, effects):
            raise CannotPlayError(f"{each.name} cannot be given to the game yet, so roll another battle.")
        if modifier and modifier.steps:
            found += (replace(effect, value=modifier.steps[each.level - 1]) for effect in effects)
        else:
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


# Of two that change one number, the factor comes first, then what is added, then what is set: "+3" stays +3. What is
# added to the price or the time of a research comes before all, as a discount on it is to reach all of it.
_ORDER = {"techs_add": -1, "techs_add_time": -1, "add": 1, "set": 2}


def _one_way(catalogue: Catalogue, effects: tuple[Effect, ...]) -> tuple[Effect, ...]:
    """Put effects in the order in which they are given, whatever the order in which their Boons were picked.

    Two would move a cost back and forth for ever: where all is gold, nothing moves out of it.
    """
    effects = tuple(sorted(effects, key=lambda each: _ORDER.get(each.do, 0)))
    gold = {n for each in effects if each.do == "gold_only" for n in numbers_of(catalogue, each)}
    if not gold:
        return effects
    return tuple(e for e in effects if e.do != "gold_into" or not gold & set(numbers_of(catalogue, e)))


def _commands(mine: Yours, ally: str) -> tuple[Command, ...]:
    """Give your commands. An ally of your own civilization keeps the team bonus that it has by itself."""
    if ally != mine.civ:
        return mine.commands
    return tuple(
        replace(each, shared=False) if isinstance(each, Change) and each in mine.team_taken else each
        for each in mine.commands
    )


def battle_of(found: Rolled, pool: Pool, mark: int, mine: Yours | None = None, ally_as: Yours | None = None) -> Battle:
    """Return the battle that the game gets for this roll: the players in the order of the card, you first.

    `ally_as` is your version of the civilization that the ally plays (Kindred Banners).

    Raises:
        CannotPlayError: a modifier cannot be given, or two cannot go together.
    """
    catalogue = load()
    spec = field_map.spec(found)
    everyone = _effects(catalogue, pool, found.globals)
    teams = iter(spec.teams[1:])
    mine = mine or Yours()
    borrowed = ally_as.commands if ally_as else ()
    gifts = (*everyone, *_effects(catalogue, pool, found.ally_gifts), *mine.for_allies)
    ally = (Player(found.ally, next(teams), gifts, borrowed),) if found.ally else ()
    enemies = tuple(
        Player(each.civ, next(teams), (*everyone, *_effects(catalogue, pool, each.curses))) for each in found.enemies
    )
    held = tuple(sorted(found.boons, key=lambda each: each.id))  # the same Boons give the same, however they came
    boons = concrete(catalogue, _effects(catalogue, pool, held), mine.civ, castle_units(mine), found.seed)
    commands = _commands(mine, found.ally)
    shared = lore.effects(catalogue, mine.effects, found.seed, mine.civ, found.ally)
    you = Player(mine.civ, 1, _one_way(catalogue, (*everyone, *boons, *mine.effects, *shared)), commands)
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
