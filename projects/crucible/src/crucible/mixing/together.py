"""Two pieces that touch the same thing: they add up, or both set it and only the one put in last counts."""

from crucible.civs.model import Effect
from crucible.mixing.places import Place
from crucible.mixing.stock import Stock

# Verbs that say what a thing is, not by how much it changes.
_SETTING = ("villagers_to_units",)

type Setting = tuple[str, str, tuple[str, ...], tuple[str, ...]]


def sets(effect: Effect) -> Setting | None:
    """Name what an effect sets, or nothing for one that changes a number."""
    if effect.sets is None and effect.do not in _SETTING:
        return None
    return effect.do, effect.stat, effect.on, effect.technologies


def winners(ordered: tuple[Place, ...]) -> dict[Setting, str]:
    """Give the piece that counts for each thing that is set. `ordered` has the one filled last at the end."""
    return {
        found: place.piece.key
        for place in ordered
        for effect in place.piece.versions[place.version]
        if (found := sets(effect))
    }


def _settings(place: Place) -> set[Setting]:
    return {found for effect in place.piece.versions[place.version] if (found := sets(effect))}


def notes(stock: Stock, places: tuple[Place, ...], new: Place) -> tuple[str, ...]:
    """Say what a piece does together with those that stand already. The new one is put in last."""
    mine = stock.strengths(new.piece.versions[new.version])
    found: list[str] = []
    for place in places:
        if _settings(place) & _settings(new):
            found.append(f"Both set the same thing as {place.piece.key}. Only {new.piece.key} counts.")
        elif mine.keys() & stock.strengths(place.piece.versions[place.version]).keys():
            found.append(f"It adds up with {place.piece.key}.")
    return tuple(found)
