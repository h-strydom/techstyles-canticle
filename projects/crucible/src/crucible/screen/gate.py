"""The one way from a rolled battle to the game. What cannot be written yet is refused here, in a plain sentence."""

from crucible import battle
from crucible.maps.archetypes import ARCHETYPES
from crucible.maps.dials import filled
from crucible.melee import field_map
from crucible.melee.model import Rolled

YOURS = "Britons"  # the civilization that the battle gives you, until mixing chooses it
ENEMY = "Franks"
REFUSAL = f"Only {YOURS} against the {ENEMY} alone, on a plain Arabia without modifiers, can be played yet."


class CannotPlayError(Exception):
    """This battle cannot be written yet. The message says what can."""


def battle_for(found: Rolled, mark: int) -> battle.Battle:
    """Return the battle that the game gets for this roll.

    Raises:
        CannotPlayError: the game cannot be given this roll yet.
    """
    spec = field_map.spec(found)
    usual = spec.archetype == "arabia" and dict(spec.dials) == filled(ARCHETYPES["arabia"].dials, {})
    plain = not (found.ally or found.globals or found.boons or any(each.curses for each in found.enemies))
    if not (usual and plain and [each.civ for each in found.enemies] == [ENEMY]):
        raise CannotPlayError(REFUSAL)
    return battle.Battle(seed=found.seed, mark=mark)
