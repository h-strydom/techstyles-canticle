"""What the player does on Your Civs: choose a civilization, swap a piece, move a technology, improve a piece.

Each takes a save and gives the new one. What stops something is said in the words of the owner's old Crucible, and
where the game cannot be given a thing yet, that is said too.
"""

from dataclasses import replace

from crucible.civs.model import VERSIONS, Piece
from crucible.give.commands import UndeliverableError
from crucible.give.sent import sent
from crucible.give.take import effects_of
from crucible.melee.save import Save
from crucible.mixing.facts import Facts
from crucible.mixing.fits import refused
from crucible.mixing.have import Have, main_civ
from crucible.mixing.model import Mix, Mixing, Moved, Swap
from crucible.mixing.places import FIXED, Place, best, standing
from crucible.mixing.stock import Stock

SHARDS = "shards:"
UNSEEN = "Not seen working in the game yet"
NOT_OPEN = "Not open yet"
AGES = ("castle", "imperial")  # in which a unique technology can be


def places(stock: Stock, have: Have, mixing: Mixing, civ: str) -> tuple[Place, ...]:
    """Give the slots of the player's version of a civilization."""
    return standing(stock, mixing, mixing.of(civ), have.finest)


def _place(stock: Stock, have: Have, mixing: Mixing, base: str) -> Place:
    found = next((each for each in places(stock, have, mixing, mixing.civ) if each.own.key == base), None)
    if found is None:
        raise ValueError(f"The {mixing.civ} have no such place to change.")
    return found


def choose(save: Save, have: Have, civ: str) -> Save:
    """Take another civilization to change. The one that goes into battle stays.

    Raises:
        ValueError: it is not the player's.
    """
    if civ not in have.civs:
        raise ValueError(f"Unlock the {civ} first")
    return replace(save, mixing=replace(save.mixing, civ=civ, main=main_civ(save.mixing)))


def _age_lock(have: Have, slot: Place, piece: Piece) -> str:
    if piece.slot != "technology" or have.any_age or piece.age == slot.own.age:
        return ""
    return f"Only a {slot.own.age.capitalize()} Age tech: needs Out of Time"


def _unseen(stock: Stock, piece: Piece) -> str:
    """Say why a piece is not offered: the script cannot give it, or no match has shown it."""
    try:
        _ = sent(stock.catalogue, effects_of(piece, "normal"))
    except UndeliverableError as problem:
        return f"Cannot be given yet: {problem}"
    return UNSEEN


def _game_lock(stock: Stock, have: Have, mixing: Mixing, slot: Place, piece: Piece) -> str:
    """Say why the game cannot be given this piece here."""
    version = best(stock, mixing, piece, have.finest)
    if not version:
        return "Not looked through yet" if piece.proposed else _unseen(stock, piece)
    if slot.held:
        return f"{slot.own.civ} keep their own: {slot.held}"
    now = places(stock, have, mixing, mixing.civ)
    # That it stands elsewhere already is said as "In use", below.
    others = tuple(each for each in now if each.piece.key != piece.key or each.own.key == slot.own.key)
    said = refused(stock, others, slot, piece, version)
    return said[:1].upper() + said[1:]


def lock(stock: Stock, have: Have, mixing: Mixing, base: str, key: str) -> str:
    """Say why a piece cannot go into the place of `base` of the chosen civilization now, or nothing."""
    slot = _place(stock, have, mixing, base)
    if key == base:
        return ""
    if slot.own.slot not in have.places:
        return NOT_OPEN
    piece = stock.catalogue.piece(key)
    if piece.civ not in have.civs:
        return f"Unlock the {piece.civ} first"
    if said := _game_lock(stock, have, mixing, slot, piece) or _age_lock(have, slot, piece):
        return said
    if any(each.piece.key == key for each in places(stock, have, mixing, mixing.civ) if each.own.key != base):
        return "In use"
    swaps = {each.base for each in mixing.of(mixing.civ).swaps}
    return "No swaps left" if base not in swaps and len(swaps) >= have.swaps else ""


def _kept(save: Save, mix: Mix) -> Save:
    return replace(save, mixing=replace(save.mixing, mixes=save.mixing.keeping(mix)))


def swap(save: Save, stock: Stock, have: Have, base: str, key: str) -> Save:
    """Put a piece into the place of `base` of the chosen civilization. With `key` as `base` its own goes back.

    Raises:
        ValueError: the swap cannot be made. The message says why.
    """
    slot = _place(stock, have, save.mixing, base)
    mix = save.mixing.of(save.mixing.civ)
    swaps = tuple(each for each in mix.swaps if each.base != base)
    moved = tuple(each for each in mix.moved if each.base != base)
    if key != base:
        piece = stock.catalogue.piece(key)
        if slot.own.slot in FIXED or piece.civ == mix.civ or piece.slot != slot.own.slot:
            raise ValueError("That piece does not fit there.")
        if said := lock(stock, have, save.mixing, base, key):
            raise ValueError(said)
        swaps = (*swaps, Swap(base, key))
    return _kept(save, replace(mix, swaps=swaps, moved=moved))


def set_age(save: Save, stock: Stock, have: Have, base: str, age: str) -> Save:
    """Set the age in which the technology of a place is researched.

    Raises:
        ValueError: it has no age, or the player cannot move it.
    """
    slot = _place(stock, have, save.mixing, base)
    if slot.own.slot != "technology" or age not in AGES or slot.held:
        raise ValueError("Only a unique tech has an age.")
    if slot.own.slot not in have.places:
        raise ValueError(NOT_OPEN)
    if not have.any_age:
        raise ValueError("Either age: needs Out of Time")
    mix = save.mixing.of(save.mixing.civ)
    moved = tuple(each for each in mix.moved if each.base != base)
    if age != slot.piece.age:
        before = next((each for each in mix.moved if each.base == base), Moved(base, age))
        moved = (*moved, replace(before, age=age))  # what a later build keeps of it stays
    return _kept(save, replace(mix, moved=moved))


def shards(save: Save) -> int:
    """Count every shard: any of them pays for improving."""
    return sum(amount for name, amount in save.purse.items() if name.startswith(SHARDS))


def next_version(mixing: Mixing, piece: Piece) -> str:
    """Give the version above the one that the player raised a piece to, or nothing."""
    higher = VERSIONS[VERSIONS.index(mixing.raised.get(piece.key, "normal")) + 1 :]
    return next((each for each in higher if each in piece.versions), "")


def improve_lock(save: Save, stock: Stock, have: Have, facts: Facts, base: str) -> str:
    """Say why the piece in a place cannot be improved now, or nothing."""
    slot = _place(stock, have, save.mixing, base)
    piece, mixing = slot.piece, save.mixing
    version = next_version(mixing, piece)
    own = piece.key == slot.own.key
    if piece.civ not in have.civs:
        said = f"Own the {piece.civ} to raise their parts"
    elif not version:
        said = "You have it at its best already"
    elif not own and VERSIONS.index(version) > VERSIONS.index(have.finest):
        said = f"A borrowed piece stops at {have.finest.capitalize()}: needs Finer Pieces"
    elif (piece.key, version) not in stock.offered:
        said = UNSEEN
    elif own and slot.held:
        said = f"{piece.civ} keep it at Normal: {slot.held}"
    elif VERSIONS.index(mixing.beaten.get(piece.key, "normal")) < VERSIONS.index(version):
        said = f"Beat an enemy who has it at {version.capitalize()} first"
    elif shards(save) < facts.shards(piece.key, version):
        said = f"Not enough shards: you have {shards(save)}"
    else:
        said = ""
    return said


def _paid(save: Save, civ: str, amount: int) -> dict[str, int]:
    """Take shards: those of the civilization first, then the biggest piles of the rest."""
    purse = dict(save.purse)
    piles = sorted((name for name in purse if name.startswith(SHARDS)), key=lambda name: -purse[name])
    for name in sorted(piles, key=lambda name: name != f"{SHARDS}{civ}"):
        part = min(amount, purse[name])
        purse[name] -= part
        amount -= part
    return purse


def improve(save: Save, stock: Stock, have: Have, facts: Facts, base: str) -> Save:
    """Pay shards and raise the piece in a place by one version.

    Raises:
        ValueError: it cannot be improved now. The message says why.
    """
    if said := improve_lock(save, stock, have, facts, base):
        raise ValueError(said)
    piece = _place(stock, have, save.mixing, base).piece
    version = next_version(save.mixing, piece)
    mixing = replace(save.mixing, raised={**save.mixing.raised, piece.key: version})
    return replace(save, purse=_paid(save, piece.civ, facts.shards(piece.key, version)), mixing=mixing)
