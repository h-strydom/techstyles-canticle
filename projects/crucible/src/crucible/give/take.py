"""Takes away from a civilization what it has by itself, so that another piece can stand in its place.

A unique unit and the button of a unique technology are switched off. A bonus is researched before any script runs,
so it is undone with the opposite change of each number. Nothing of this was seen in the game.
"""

from dataclasses import replace

from crucible.civs.model import AGES, Effect, Piece
from crucible.give.commands import UndeliverableError

REMOVED = "removed"  # What the bench and a proof call the taking away, beside the versions of a piece.
_ADDS = ("add", "give")
_MULTIPLIES = ("times", "faster", "player_times", "techs_cost", "techs_time")


def _opposite(effect: Effect, *, team_bonus: bool) -> Effect:
    if effect.do == "train":
        return replace(effect, do="forbid")
    if effect.team and not team_bonus:
        raise UndeliverableError("the allies have it too, and taking it from them is not built")
    if effect.do in _ADDS and effect.value is not None:
        return replace(effect, value=-effect.value)
    if effect.do in _MULTIPLIES:
        if not effect.value:
            raise UndeliverableError("what costs nothing gets its price back only with the price, which is not built")
        return replace(effect, value=1 / effect.value)
    raise UndeliverableError(f"nothing undoes {effect.do} yet")


def removal(piece: Piece) -> tuple[Effect, ...]:
    """Give the effects that take a piece from the civilization that has it by itself.

    Raises:
        UndeliverableError: nothing takes it away yet.
    """
    if piece.slot == "technology":
        return (Effect("forbid_research", technologies=(piece.technology,)),)
    team_bonus = piece.slot == "team"  # its allies lose it with its civilization (decision 0066)
    found = tuple(_opposite(each, team_bonus=team_bonus) for each in piece.versions["normal"])
    return tuple(replace(each, team=True) for each in found) if team_bonus else found


def _from_its_age(piece: Piece, effect: Effect) -> Effect:
    later = max(effect.from_age or AGES[0], piece.age or AGES[0], key=AGES.index)
    return replace(effect, from_age=later)


def effects_of(piece: Piece, version: str) -> tuple[Effect, ...]:
    """Give the effects of a version as another civilization gets them, or of taking the piece away.

    A unique technology has no button there. It comes by itself, in the age that its card names.

    Raises:
        UndeliverableError: nothing takes it away yet.
    """
    if version == REMOVED:
        return removal(piece)
    effects = piece.versions.get(version, ())
    if piece.slot != "technology":
        return effects
    return tuple(_from_its_age(piece, each) for each in effects)
