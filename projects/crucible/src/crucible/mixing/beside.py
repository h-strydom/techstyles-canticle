"""What the Crown upgrades add to a civilization: a piece beside its own, a bonus that counts twice, a Lost Art.

Each takes a save and gives the new one, and what stops it is said as for a swap.
"""

from dataclasses import replace

from crucible.civs.model import VERSIONS, Piece
from crucible.give.buttons import clash
from crucible.give.take import effects_of
from crucible.melee.save import Save
from crucible.mixing import limits, lost
from crucible.mixing.change import NOT_OPEN, UNSEEN, places
from crucible.mixing.double import can_double
from crucible.mixing.have import Have
from crucible.mixing.model import Mix, Mixing
from crucible.mixing.places import ADDABLE, Place, best, brought, standing
from crucible.mixing.stock import Stock
from crucible.mixing.use import useless
from crucible.mixing.versions import taking


def added(stock: Stock, mixing: Mixing, kind: str) -> Place | None:
    """Give the piece of this kind that stands beside the own ones of the chosen civilization."""
    return next((each for each in places(stock, mixing, mixing.civ) if each.added and each.own.slot == kind), None)


def is_open(have: Have, kind: str) -> bool:
    """Say whether the player can have a piece of this kind beside the own one."""
    levels = {"unit": have.levels.second_guard, "team": max(have.levels.team_bonus - 1, 0)}
    return levels.get(kind, 0) > 0


def _with(stock: Stock, mixing: Mixing, kind: str, key: str) -> Mix:
    """Give the chosen civilization with `key` beside its own pieces of this kind, or with nothing there."""
    mix = mixing.of(mixing.civ)
    others = tuple(each for each in mix.added if stock.catalogue.piece(each).slot != kind)
    mix = replace(mix, added=(*others, key) if key else others)
    return taking(mix, key, VERSIONS[0]) if key else mix  # What comes into a place comes in Normal.


def _had(stock: Stock, have: Have, mixing: Mixing, kind: str, key: str) -> str:
    """Say what stops a piece before the civilization it would stand in is looked at, or nothing."""
    if not is_open(have, kind):
        return NOT_OPEN
    piece = stock.catalogue.piece(key)
    if piece.civ not in have.civs:
        return f"Unlock the {piece.civ} first"
    if not best(stock, mixing, piece, VERSIONS[0]):
        return "Not looked through yet" if piece.proposed else UNSEEN
    return ""


def lock(stock: Stock, have: Have, mixing: Mixing, kind: str, key: str) -> str:
    """Say why a piece cannot stand beside the own ones of this kind now, or nothing."""
    if not key:
        return ""
    if said := _had(stock, have, mixing, kind, key):
        return said
    piece = stock.catalogue.piece(key)
    version = best(stock, mixing, piece, VERSIONS[0])
    before = places(stock, mixing, mixing.civ)
    others = tuple(each for each in before if not (each.added and each.own.slot == kind))
    if any(each.piece.key == key for each in others):
        return "In use"
    said = useless(stock, mixing.civ, others, piece, version)
    said = said or clash(stock.catalogue, [*brought(others), *effects_of(piece, version)])
    if said:
        return said[:1].upper() + said[1:]
    after = standing(stock, mixing, _with(stock, mixing, kind, key))
    return limits.not_open(have, after, kind) or limits.too_dear(stock, have, before, after)


def _kept(save: Save, mix: Mix) -> Save:
    return replace(save, mixing=replace(save.mixing, mixes=save.mixing.keeping(mix)))


def add(save: Save, stock: Stock, have: Have, kind: str, key: str) -> Save:
    """Put a piece of another civilization beside the own ones. With no `key` what stands there leaves.

    Raises:
        ValueError: it cannot be done. The message says why.
    """
    if kind not in ADDABLE:
        raise ValueError("Nothing of this kind stands beside the own one.")
    if key:
        piece: Piece = stock.catalogue.piece(key)
        if piece.civ == save.mixing.civ or piece.slot != kind:
            raise ValueError("That piece does not fit there.")
        if said := lock(stock, have, save.mixing, kind, key):
            raise ValueError(said)
    return _kept(save, _with(stock, save.mixing, kind, key))


def twice_lock(stock: Stock, have: Have, mixing: Mixing, base: str) -> str:
    """Say why the bonus in the place of `base` cannot be changed to count twice, or back, or nothing."""
    mix = mixing.of(mixing.civ)
    if mix.twice == base:
        return ""
    before = places(stock, mixing, mixing.civ)
    slot = next((each for each in before if each.own.key == base and not each.added), None)
    if slot is None or slot.own.slot != "bonus":
        return "Only a civ bonus can count twice"
    if not have.levels.twice_blessed:
        return NOT_OPEN
    if not can_double(slot.piece.versions[slot.version]):
        return "A second time gives nothing more"
    if (slot.piece.key, slot.version) not in stock.offered:
        return UNSEEN
    after = standing(stock, mixing, replace(mix, twice=base))
    return limits.not_open(have, after, "bonus") or limits.too_dear(stock, have, before, after)


def twice(save: Save, stock: Stock, have: Have, base: str) -> Save:
    """Let the bonus of a place count twice, which takes it from any other, or once again.

    Raises:
        ValueError: it cannot count twice. The message says why.
    """
    if said := twice_lock(stock, have, save.mixing, base):
        raise ValueError(said)
    mix = save.mixing.of(save.mixing.civ)
    return _kept(save, replace(mix, twice="" if mix.twice == base else base))


def lost_art(save: Save, stock: Stock, have: Have, name: str) -> Save:
    """Take a Lost Art, or with no name give it back.

    Raises:
        ValueError: it is not to be had.
    """
    if name and not have.lost_arts:
        raise ValueError(NOT_OPEN)
    if name and name not in lost.arts(stock.catalogue, save.mixing.civ):
        raise ValueError(f"The {save.mixing.civ} cannot be given {name}.")
    return _kept(save, replace(save.mixing.of(save.mixing.civ), lost=name))
